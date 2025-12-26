from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django import forms

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    """Custom registration form"""
    email = forms.EmailField(required=True, label='Email')
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        initial='student',
        label='Роль'
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'role', 'first_name', 'last_name')


def register(request):
    """User registration"""
    if request.user.is_authenticated:
        return redirect('tests:home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Вітаємо! Ви успішно зареєструвалися.')
            return redirect('tests:home')
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'users/register.html', context)

@login_required
def profile(request):
    """User profile"""
    return redirect('users:profile_detail', username=request.user.username)

@login_required
def profile_detail(request, username):
    """View user profile"""
    user = get_object_or_404(User, username=username)
    
    # Get user statistics
    total_tests = user.test_results.filter(completed=True).count()
    recent_results = user.test_results.filter(completed=True).order_by('-completed_at')[:5]
    
    context = {
        'profile_user': user,
        'total_tests': total_tests,
        'recent_results': recent_results,
    }
    return render(request, 'users/profile_detail.html', context)

@login_required
def profile_edit(request):
    """Edit user profile"""
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.bio = request.POST.get('bio', '')
        
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']
        
        user.save()
        messages.success(request, 'Профіль успішно оновлено.')
        return redirect('users:profile')
    
    context = {
        'user': request.user,
    }
    return render(request, 'users/profile_edit.html', context)
