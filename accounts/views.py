from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import User
import json

@login_required
def profile_view(request):
    """View user profile"""
    return render(request, 'accounts/profile.html', {'user': request.user})

@login_required
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        user = request.user
        
        # Update nickname
        new_nickname = request.POST.get('nickname')
        if new_nickname and new_nickname != user.username:
            if user.can_change_nickname():
                user.username = new_nickname
                user.last_nickname_change = timezone.now()
                messages.success(request, 'Nickname updated successfully')
            else:
                messages.error(request, 'You can only change nickname once per 7 days')
        
        # Update bio
        bio = request.POST.get('bio')
        if bio:
            user.bio = bio
        
        # Update city
        city = request.POST.get('city')
        if city:
            user.city = city
        
        # Update neighborhood
        neighborhood = request.POST.get('neighborhood')
        if neighborhood:
            user.neighborhood = neighborhood
        
        user.save()
        messages.success(request, 'Profile updated successfully')
        return redirect('profile_view')
    
    return render(request, 'accounts/edit_profile.html', {'user': request.user})

@login_required
def update_avatar(request):
    """Update user avatar"""
    if request.method == 'POST' and request.FILES.get('avatar'):
        user = request.user
        
        if user.can_change_avatar():
            user.avatar = request.FILES['avatar']
            user.last_avatar_change = timezone.now()
            user.save()
            messages.success(request, 'Avatar updated successfully')
        else:
            messages.error(request, 'You can only change avatar once per 7 days')
    
    return redirect('profile_view')

@login_required
def become_service_provider(request):
    """Upgrade user to service provider"""
    if request.method == 'POST':
        user = request.user
        user.is_service_provider = True
        user.save()
        messages.success(request, 'You are now a service provider!')
        return redirect('profile_view')
    
    return render(request, 'accounts/become_provider.html')