from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Test, Question, Answer, UserTestResult, UserAnswer
from django.db.models import Q

def home(request):
    """Landing page"""
    recent_tests = Test.objects.filter(is_active=True).order_by('-created_at')[:6]
    context = {
        'recent_tests': recent_tests,
    }
    return render(request, 'tests/home.html', context)

def test_list(request):
    """List of all tests"""
    tests = Test.objects.filter(is_active=True).order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        tests = tests.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(test_code__icontains=search_query)
        )
    
    # Filter by difficulty
    difficulty = request.GET.get('difficulty', '')
    if difficulty:
        tests = tests.filter(difficulty=difficulty)
    
    context = {
        'tests': tests,
        'search_query': search_query,
        'difficulty': difficulty,
    }
    return render(request, 'tests/test_list.html', context)

def test_detail(request, test_id):
    """Test details"""
    test = get_object_or_404(Test, id=test_id)
    questions_count = test.get_total_questions()
    
    context = {
        'test': test,
        'questions_count': questions_count,
    }
    return render(request, 'tests/test_detail.html', context)

@login_required
def test_create(request):
    """Create new test (teachers only)"""
    if not request.user.is_teacher() and not request.user.is_admin():
        messages.error(request, 'Тільки викладачі можуть створювати тести.')
        return redirect('tests:test_list')
    
    return render(request, 'tests/test_create.html')

@login_required
def test_edit(request, test_id):
    """Edit test (author only)"""
    test = get_object_or_404(Test, id=test_id)
    
    if test.author != request.user and not request.user.is_admin():
        messages.error(request, 'Ви не можете редагувати цей тест.')
        return redirect('tests:test_detail', test_id=test_id)
    
    context = {
        'test': test,
    }
    return render(request, 'tests/test_edit.html', context)

@login_required
def test_delete(request, test_id):
    """Delete test (author only)"""
    test = get_object_or_404(Test, id=test_id)
    
    if test.author != request.user and not request.user.is_admin():
        messages.error(request, 'Ви не можете видалити цей тест.')
        return redirect('tests:test_detail', test_id=test_id)
    
    if request.method == 'POST':
        test.delete()
        messages.success(request, 'Тест успішно видалено.')
        return redirect('tests:test_list')
    
    context = {
        'test': test,
    }
    return render(request, 'tests/test_delete_confirm.html', context)

@login_required
def test_generate_ai(request):
    """Generate test with AI (teachers only)"""
    if not request.user.is_teacher() and not request.user.is_admin():
        messages.error(request, 'Тільки викладачі можуть генерувати тести з ШІ.')
        return redirect('tests:test_list')
    
    return render(request, 'tests/test_generate_ai.html')

@login_required
def test_start(request, test_id):
    """Start test"""
    test = get_object_or_404(Test, id=test_id)
    
    # Create new test result
    result = UserTestResult.objects.create(
        user=request.user,
        test=test,
        max_score=test.get_total_questions()
    )
    
    # Redirect to first question
    first_question = test.questions.first()
    if first_question:
        return redirect('tests:test_question', test_id=test_id, question_id=first_question.id)
    
    messages.error(request, 'У цьому тесті немає питань.')
    return redirect('tests:test_detail', test_id=test_id)

@login_required
def test_question(request, test_id, question_id):
    """Display question and handle answer"""
    test = get_object_or_404(Test, id=test_id)
    question = get_object_or_404(Question, id=question_id, test=test)
    
    # Get or create current result
    result = UserTestResult.objects.filter(
        user=request.user,
        test=test,
        completed=False
    ).first()
    
    if not result:
        result = UserTestResult.objects.create(
            user=request.user,
            test=test,
            max_score=test.get_total_questions()
        )
    
    if request.method == 'POST':
        # Process answer
        answer_ids = request.POST.getlist('answers')
        
        # Create user answer
        user_answer = UserAnswer.objects.create(
            result=result,
            question=question
        )
        
        # Add selected answers
        for answer_id in answer_ids:
            try:
                answer = Answer.objects.get(id=answer_id, question=question)
                user_answer.selected_answers.add(answer)
            except Answer.DoesNotExist:
                pass
        
        # Check correctness
        is_correct = user_answer.check_correctness()
        if is_correct:
            result.score += question.points
            result.save()
        
        # Get next question
        next_question = test.questions.filter(
            round_number__gte=question.round_number,
            order_in_round__gt=question.order_in_round
        ).first()
        
        if not next_question and question.round_number < 4:
            next_question = test.questions.filter(
                round_number=question.round_number + 1
            ).first()
        
        if next_question:
            return redirect('tests:test_question', test_id=test_id, question_id=next_question.id)
        else:
            return redirect('tests:test_submit', test_id=test_id)
    
    context = {
        'test': test,
        'question': question,
        'result': result,
    }
    return render(request, 'tests/test_question.html', context)

@login_required
def test_submit(request, test_id):
    """Submit test and show results"""
    test = get_object_or_404(Test, id=test_id)
    result = get_object_or_404(
        UserTestResult,
        user=request.user,
        test=test,
        completed=False
    )
    
    # Mark as completed
    result.mark_completed()
    
    messages.success(request, 'Тест успішно завершено!')
    return redirect('tests:result_detail', result_id=result.id)

@login_required
def results_list(request):
    """List of user's results"""
    results = UserTestResult.objects.filter(
        user=request.user,
        completed=True
    ).order_by('-completed_at')
    
    context = {
        'results': results,
    }
    return render(request, 'tests/results_list.html', context)

@login_required
def result_detail(request, result_id):
    """Detailed result view"""
    result = get_object_or_404(UserTestResult, id=result_id)
    
    # Check access
    if result.user != request.user and not request.user.is_admin():
        messages.error(request, 'Ви не маєте доступу до цього результату.')
        return redirect('tests:results_list')
    
    # Get user answers
    user_answers = result.user_answers.all().select_related('question')
    
    context = {
        'result': result,
        'user_answers': user_answers,
    }
    return render(request, 'tests/result_detail.html', context)
