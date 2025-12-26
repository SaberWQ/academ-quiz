from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Room, RoomParticipant, ChatMessage
from tests.models import Test, UserTestResult
from django.utils import timezone

def room_list(request):
    """List of available rooms"""
    rooms = Room.objects.filter(
        is_public=True,
        status__in=['waiting', 'in_progress']
    ).order_by('-created_at')
    
    context = {
        'rooms': rooms,
    }
    return render(request, 'rooms/room_list.html', context)

@login_required
def room_create(request):
    """Create new room"""
    if request.method == 'POST':
        test_id = request.POST.get('test_id')
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        max_participants = int(request.POST.get('max_participants', 50))
        is_public = request.POST.get('is_public', 'true') == 'true'
        password = request.POST.get('password', '')
        
        try:
            test = Test.objects.get(id=test_id)
        except Test.DoesNotExist:
            messages.error(request, 'Тест не знайдено.')
            return redirect('rooms:room_create')
        
        room = Room.objects.create(
            host=request.user,
            test=test,
            name=name,
            description=description,
            max_participants=max_participants,
            is_public=is_public,
            password=password
        )
        
        # Host automatically joins the room
        RoomParticipant.objects.create(
            room=room,
            user=request.user,
            is_ready=True
        )
        
        messages.success(request, f'Кімнату "{name}" створено!')
        return redirect('rooms:room_detail', room_code=room.room_code)
    
    tests = Test.objects.filter(is_active=True).order_by('-created_at')
    context = {
        'tests': tests,
    }
    return render(request, 'rooms/room_create.html', context)

def room_detail(request, room_code):
    """Room waiting/lobby area"""
    room = get_object_or_404(Room, room_code=room_code)
    
    # Check if user is participant
    is_participant = False
    participant = None
    if request.user.is_authenticated:
        participant = RoomParticipant.objects.filter(
            room=room,
            user=request.user,
            is_active=True
        ).first()
        is_participant = participant is not None
    
    participants = room.participants.filter(is_active=True).select_related('user')
    messages_list = room.chat_messages.all().order_by('timestamp')[:50]
    
    context = {
        'room': room,
        'is_participant': is_participant,
        'participant': participant,
        'participants': participants,
        'messages': messages_list,
    }
    return render(request, 'rooms/room_detail.html', context)

@login_required
def room_join(request, room_code):
    """Join room"""
    room = get_object_or_404(Room, room_code=room_code)
    
    # Check if room is full
    if room.is_full():
        messages.error(request, 'Кімната заповнена.')
        return redirect('rooms:room_list')
    
    # Check if already joined
    existing_participant = RoomParticipant.objects.filter(
        room=room,
        user=request.user,
        is_active=True
    ).first()
    
    if existing_participant:
        messages.info(request, 'Ви вже в цій кімнаті.')
        return redirect('rooms:room_detail', room_code=room_code)
    
    # Check password if room is private
    if not room.is_public:
        entered_password = request.POST.get('password', '')
        if entered_password != room.password:
            messages.error(request, 'Невірний пароль.')
            return redirect('rooms:room_list')
    
    # Join room
    RoomParticipant.objects.create(
        room=room,
        user=request.user
    )
    
    messages.success(request, f'Ви приєдналися до кімнати "{room.name}".')
    return redirect('rooms:room_detail', room_code=room_code)

@login_required
def room_leave(request, room_code):
    """Leave room"""
    room = get_object_or_404(Room, room_code=room_code)
    
    participant = RoomParticipant.objects.filter(
        room=room,
        user=request.user,
        is_active=True
    ).first()
    
    if participant:
        participant.leave_room()
        messages.success(request, 'Ви покинули кімнату.')
    
    return redirect('rooms:room_list')

@login_required
def room_start(request, room_code):
    """Start test in room (host only)"""
    room = get_object_or_404(Room, room_code=room_code)
    
    if room.host != request.user:
        messages.error(request, 'Тільки ведучий може почати тест.')
        return redirect('rooms:room_detail', room_code=room_code)
    
    if room.start_test():
        messages.success(request, 'Тест розпочато!')
        return redirect('rooms:room_quiz', room_code=room_code)
    else:
        messages.error(request, 'Неможливо почати тест.')
        return redirect('rooms:room_detail', room_code=room_code)

@login_required
def room_end(request, room_code):
    """End test in room (host only)"""
    room = get_object_or_404(Room, room_code=room_code)
    
    if room.host != request.user:
        messages.error(request, 'Тільки ведучий може завершити тест.')
        return redirect('rooms:room_detail', room_code=room_code)
    
    room.end_test()
    messages.success(request, 'Тест завершено!')
    return redirect('rooms:room_results', room_code=room_code)

@login_required
def room_quiz(request, room_code):
    """Quiz interface for room"""
    room = get_object_or_404(Room, room_code=room_code)
    
    # Check if user is participant
    participant = get_object_or_404(
        RoomParticipant,
        room=room,
        user=request.user,
        is_active=True
    )
    
    # Get or create result
    result = UserTestResult.objects.filter(
        user=request.user,
        test=room.test,
        room=room,
        completed=False
    ).first()
    
    if not result:
        result = UserTestResult.objects.create(
            user=request.user,
            test=room.test,
            room=room,
            max_score=room.test.get_total_questions()
        )
    
    # Get current question
    questions = room.test.get_questions_by_round(room.current_round)
    
    context = {
        'room': room,
        'result': result,
        'questions': questions,
    }
    return render(request, 'rooms/room_quiz.html', context)

@login_required
def room_quiz_question(request, room_code, question_id):
    """Answer question in room quiz"""
    room = get_object_or_404(Room, room_code=room_code)
    
    # Similar to test_question but for rooms
    return render(request, 'rooms/room_quiz_question.html', {'room': room})

@login_required
def room_results(request, room_code):
    """Room results"""
    room = get_object_or_404(Room, room_code=room_code)
    
    results = UserTestResult.objects.filter(
        room=room,
        completed=True
    ).select_related('user').order_by('-score_percentage')
    
    context = {
        'room': room,
        'results': results,
    }
    return render(request, 'rooms/room_results.html', context)
