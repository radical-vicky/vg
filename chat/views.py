from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import ChatRoom, Message
from accounts.models import User
import json

@login_required
def chat_list(request):
    """List all chats for the current user"""
    chat_rooms = request.user.chat_rooms.all().order_by('-updated_at')
    
    chats_data = []
    for room in chat_rooms:
        if room.room_type == 'direct':
            other_user = room.participants.exclude(id=request.user.id).first()
            if other_user:
                last_message = room.messages.first()
                unread_count = room.get_unread_count(request.user)
                
                chats_data.append({
                    'room': room,
                    'last_message': last_message,
                    'unread_count': unread_count,
                    'other_user': other_user,
                })
    
    # Get suggested users count (people you haven't chatted with yet)
    existing_chat_users = []
    for room in chat_rooms:
        if room.room_type == 'direct':
            other = room.participants.exclude(id=request.user.id).first()
            if other:
                existing_chat_users.append(other.id)
    
    suggested_users_count = User.objects.filter(
        is_active=True,
        dating_profile__is_complete=True
    ).exclude(
        id=request.user.id
    ).exclude(
        id__in=existing_chat_users
    ).count()
    
    return render(request, 'chat/chat_list.html', {
        'chats': chats_data,
        'suggested_users_count': suggested_users_count,
    })

@login_required
def chat_room(request, room_id):
    """View a specific chat room"""
    chat_room = get_object_or_404(ChatRoom, id=room_id, participants=request.user)
    other_user = chat_room.participants.exclude(id=request.user.id).first()
    
    if not other_user:
        return redirect('chat:chat_list')
    
    # Mark messages as read
    unread_messages = chat_room.messages.filter(is_read=False).exclude(sender=request.user)
    for message in unread_messages:
        message.is_read = True
        message.save()
    
    # Get all messages
    messages_list = chat_room.messages.all().order_by('created_at')
    
    return render(request, 'chat/chat_room.html', {
        'chat_room': chat_room,
        'messages': messages_list,
        'other_user': other_user,
    })

@login_required
@require_http_methods(["POST"])
def start_chat(request):
    """Start a new chat with a user"""
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        
        if int(user_id) == request.user.id:
            return JsonResponse({'error': 'You cannot chat with yourself'}, status=400)
        
        other_user = get_object_or_404(User, id=user_id)
        
        # Check if chat already exists
        existing_room = ChatRoom.objects.filter(
            room_type='direct',
            participants=request.user
        ).filter(participants=other_user).first()
        
        if existing_room:
            return JsonResponse({'room_id': existing_room.id})
        
        # Create new chat room
        chat_room = ChatRoom.objects.create(room_type='direct')
        chat_room.participants.add(request.user, other_user)
        
        return JsonResponse({'room_id': chat_room.id})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)