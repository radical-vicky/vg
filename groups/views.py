from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Group, GroupMessage
import json

@login_required
def group_list(request):
    """List all groups"""
    # Get user's groups
    my_groups = request.user.joined_groups.all()
    
    # Get recommended groups
    recommended = Group.objects.filter(group_type='public').exclude(id__in=my_groups)[:10]
    
    return render(request, 'groups/group_list.html', {
        'my_groups': my_groups,
        'recommended': recommended,
    })

@login_required
def group_detail(request, group_id):
    """View group details"""
    group = get_object_or_404(Group, id=group_id)
    
    # Check if user can view (private/hidden groups)
    if group.group_type != 'public' and not group.is_member(request.user):
        messages.error(request, 'You do not have access to this group')
        return redirect('groups:group_list')
    
    # Get messages
    messages_list = group.messages.all()[:50]
    
    return render(request, 'groups/group_detail.html', {
        'group': group,
        'messages': messages_list,
        'is_member': group.is_member(request.user),
        'is_moderator': group.is_moderator(request.user),
    })

@login_required
@require_http_methods(["POST"])
def join_group(request, group_id):
    """Join a group"""
    group = get_object_or_404(Group, id=group_id)
    
    if group.group_type == 'private':
        messages.error(request, 'This group is private. Request to join instead.')
        return redirect('groups:group_detail', group_id=group.id)
    
    group.members.add(request.user)
    group.update_member_count()
    messages.success(request, f'You joined {group.name}')
    
    return redirect('groups:group_detail', group_id=group.id)

@login_required
@require_http_methods(["POST"])
def leave_group(request, group_id):
    """Leave a group"""
    group = get_object_or_404(Group, id=group_id)
    group.members.remove(request.user)
    group.update_member_count()
    messages.success(request, f'You left {group.name}')
    
    return redirect('groups:group_list')

@login_required
@require_http_methods(["POST"])
def post_message(request, group_id):
    """Post a message in the group"""
    group = get_object_or_404(Group, id=group_id)
    
    if not group.is_member(request.user):
        return JsonResponse({'error': 'You must be a member to post'}, status=403)
    
    content = request.POST.get('content')
    is_announcement = request.POST.get('is_announcement') == 'on'
    
    if is_announcement and not group.is_moderator(request.user):
        return JsonResponse({'error': 'Only moderators can post announcements'}, status=403)
    
    message = GroupMessage.objects.create(
        group=group,
        sender=request.user,
        content=content,
        is_announcement=is_announcement
    )
    
    group.post_count += 1
    group.save()
    
    return JsonResponse({
        'message_id': message.id,
        'sender': message.sender.username,
        'content': message.content,
        'created_at': message.created_at.strftime('%Y-%m-%d %H:%M'),
    })