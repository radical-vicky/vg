from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import DatingProfile, ProfileMedia, Match, Swipe
from accounts.models import User
import json

# ========== HOME VIEW ==========
def home(request):
    """Home page with recent users from database"""
    # Get users with completed dating profiles
    if request.user.is_authenticated:
        recent_users = User.objects.filter(
            is_active=True,
            dating_profile__is_complete=True
        ).exclude(
            id=request.user.id
        ).order_by('-date_joined')[:6]
    else:
        recent_users = User.objects.filter(
            is_active=True,
            dating_profile__is_complete=True
        ).order_by('-date_joined')[:6]
    
    # Get total count of users with complete profiles
    total_users = User.objects.filter(
        is_active=True,
        dating_profile__is_complete=True
    ).count()
    
    return render(request, 'home.html', {
        'recent_users': recent_users,
        'total_users': total_users,
    })

@login_required
def discover(request):
    profile, created = DatingProfile.objects.get_or_create(user=request.user)
    
    if not profile.is_complete:
        messages.warning(request, 'Please complete your dating profile first!')
        return redirect('dating:edit_profile')
    
    # Get swiped users
    swiped_users = Swipe.objects.filter(swiper=request.user).values_list('swiped_id', flat=True)
    
    # Get counts
    liked_count = Swipe.objects.filter(swiper=request.user, swipe_type='like').count()
    passed_count = Swipe.objects.filter(swiper=request.user, swipe_type='nope').count()
    matches_count = Match.objects.filter(
        Q(user1=request.user) | Q(user2=request.user),
        is_mutual=True
    ).count()
    
    # Get potential matches
    potential_matches = User.objects.filter(
        is_active=True,
        dating_profile__is_complete=True,
    ).exclude(
        id=request.user.id
    ).exclude(
        id__in=swiped_users
    )
    
    # Apply filters
    if profile.interested_in == 'men':
        potential_matches = potential_matches.filter(dating_profile__gender='male')
    elif profile.interested_in == 'women':
        potential_matches = potential_matches.filter(dating_profile__gender='female')
    
    potential_matches = potential_matches.filter(
        dating_profile__age__gte=profile.age_min,
        dating_profile__age__lte=profile.age_max
    )
    
    potential_matches = potential_matches.order_by('-dating_profile__is_boosted', '-date_joined')
    
    return render(request, 'dating/discover.html', {
        'profiles': potential_matches,
        'current_profile': profile,
        'liked_count': liked_count,
        'passed_count': passed_count,
        'matches_count': matches_count,
    })

# ========== PASSED USERS VIEW ==========
@login_required
def passed_users(request):
    """View users you've passed on"""
    passed_swipes = Swipe.objects.filter(
        swiper=request.user, 
        swipe_type='nope'
    ).select_related('swiped').order_by('-created_at')
    
    passed_users = [swipe.swiped for swipe in passed_swipes]
    
    return render(request, 'dating/passed_users.html', {
        'passed_users': passed_users,
    })

# ========== RESET PASSES VIEW ==========
@login_required
@require_http_methods(["POST"])
def reset_passes(request):
    """Reset all passed users (remove nope swipes)"""
    deleted = Swipe.objects.filter(swiper=request.user, swipe_type='nope').delete()
    if deleted[0] > 0:
        messages.success(request, f'Reset {deleted[0]} passed users. They will now appear in your discovery again!')
    else:
        messages.info(request, 'No passed users to reset.')
    return redirect('dating:discover')

# ========== MATCHES VIEW ==========
@login_required
def matches(request):
    """View all matches from database"""
    matches = Match.objects.filter(
        Q(user1=request.user) | Q(user2=request.user),
        is_mutual=True
    ).order_by('-matched_at')
    
    # Add other_user attribute to each match
    matches_list = []
    for match in matches:
        other_user = match.user2 if match.user1 == request.user else match.user1
        matches_list.append({
            'match': match,
            'other_user': other_user,
        })
    
    # Get suggested users count
    swiped_users = Swipe.objects.filter(swiper=request.user).values_list('swiped_id', flat=True)
    suggested_users_count = User.objects.filter(
        is_active=True,
        dating_profile__is_complete=True
    ).exclude(
        id=request.user.id
    ).exclude(
        id__in=swiped_users
    ).count()
    
    return render(request, 'dating/matches.html', {
        'matches_data': matches_list,
        'suggested_users_count': suggested_users_count,
    })

# ========== SWIPE VIEW ==========
@login_required
@require_http_methods(["POST"])
def swipe(request):
    """Handle swipe action - saves to database"""
    data = json.loads(request.body)
    swiped_id = data.get('user_id')
    swipe_type = data.get('type', 'like')
    
    swiped = get_object_or_404(User, id=swiped_id)
    
    # Prevent self-swipe
    if swiped_id == request.user.id:
        return JsonResponse({'error': 'You cannot swipe on yourself'}, status=400)
    
    # Record swipe in database
    swipe, created = Swipe.objects.get_or_create(
        swiper=request.user,
        swiped=swiped,
        defaults={'swipe_type': swipe_type}
    )
    
    if not created:
        swipe.swipe_type = swipe_type
        swipe.save()
    
    # Check for match (if both users liked each other)
    is_match = False
    if swipe_type == 'like' or swipe_type == 'super_like':
        # Check if the other person liked you back
        reverse_swipe = Swipe.objects.filter(
            swiper=swiped,
            swiped=request.user,
            swipe_type__in=['like', 'super_like']
        ).exists()
        
        if reverse_swipe:
            # Create match in database
            match, created = Match.objects.get_or_create(
                user1=min(request.user.id, swiped.id),
                user2=max(request.user.id, swiped.id),
                defaults={'is_mutual': True}
            )
            if not created:
                match.is_mutual = True
                match.save()
            is_match = True
            print(f"MATCH CREATED: {request.user.username} and {swiped.username}")
    
    return JsonResponse({
        'success': True,
        'is_match': is_match,
        'matched_user': swiped.username if is_match else None,
    })
# ========== EDIT PROFILE VIEW ==========
@login_required
def edit_profile(request):
    """Edit dating profile"""
    profile, created = DatingProfile.objects.get_or_create(user=request.user)
    media_items = ProfileMedia.objects.filter(user=request.user)
    primary_media = media_items.filter(is_primary=True).first()
    
    if request.method == 'POST':
        # Update user fields
        user = request.user
        user.bio = request.POST.get('bio', '')
        user.city = request.POST.get('city', '')
        user.neighborhood = request.POST.get('neighborhood', '')
        
        # Handle avatar upload
        if request.FILES.get('avatar'):
            avatar_file = request.FILES['avatar']
            ProfileMedia.objects.filter(user=user).update(is_primary=False)
            ProfileMedia.objects.create(
                user=user,
                file=avatar_file,
                is_primary=True,
                caption='Profile photo'
            )
            user.avatar = avatar_file
        
        user.save()
        
        # Update dating profile fields
        profile.age = request.POST.get('age') or None
        profile.gender = request.POST.get('gender') or None
        profile.looking_for = request.POST.get('looking_for') or None
        profile.interested_in = request.POST.get('interested_in') or 'everyone'
        profile.occupation = request.POST.get('occupation') or ''
        profile.education = request.POST.get('education') or ''
        profile.hobbies = request.POST.get('hobbies') or ''
        profile.is_complete = True
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('dating:profile', user_id=request.user.id)
    
    return render(request, 'dating/edit_profile.html', {
        'profile': profile,
        'media_items': media_items,
        'primary_media': primary_media,
    })

# ========== PROFILE VIEW ==========
@login_required
def profile_view(request, user_id):
    """View another user's profile"""
    profile_user = get_object_or_404(User, id=user_id)
    dating_profile = get_object_or_404(DatingProfile, user=profile_user)
    gallery_media = ProfileMedia.objects.filter(user=profile_user)
    primary_media = gallery_media.filter(is_primary=True).first()
    
    # Check if they are matched
    is_matched = Match.objects.filter(
        Q(user1=request.user, user2=profile_user) | Q(user1=profile_user, user2=request.user),
        is_mutual=True
    ).exists()
    
    # Check if user has already liked this profile
    has_liked = Swipe.objects.filter(
        swiper=request.user,
        swiped=profile_user,
        swipe_type__in=['like', 'super_like']
    ).exists()
    
    # Get suggested users (random users who are not the current user and not already matched)
    swiped_users = Swipe.objects.filter(swiper=request.user).values_list('swiped_id', flat=True)
    matched_users = Match.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).values_list('user1', 'user2')
    
    # Flatten matched users
    matched_ids = set()
    for match in matched_users:
        if match[0] == request.user.id:
            matched_ids.add(match[1])
        else:
            matched_ids.add(match[0])
    
    excluded_users = [request.user.id, profile_user.id] + list(swiped_users) + list(matched_ids)
    
    suggested_users = User.objects.filter(
        is_active=True,
        dating_profile__is_complete=True
    ).exclude(
        id__in=excluded_users
    ).order_by('?')[:6]
    
    return render(request, 'dating/profile_view.html', {
        'profile_user': profile_user,
        'dating_profile': dating_profile,
        'gallery_media': gallery_media,
        'primary_media': primary_media,
        'is_matched': is_matched,
        'has_liked': has_liked,
        'suggested_users': suggested_users,
    })

# ========== PREFERENCES VIEW ==========
@login_required
def preferences(request):
    """Edit dating preferences"""
    profile, created = DatingProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile.age_min = request.POST.get('age_min', 18)
        profile.age_max = request.POST.get('age_max', 50)
        profile.distance_max = request.POST.get('distance_max', 50)
        profile.interested_in = request.POST.get('interested_in')
        profile.looking_for = request.POST.get('looking_for')
        profile.save()
        
        messages.success(request, 'Preferences updated successfully!')
        return redirect('dating:discover')
    
    return render(request, 'dating/preferences.html', {'profile': profile})


# Add this function after the passed_users view
@login_required
def liked_users(request):
    """View users you've liked"""
    liked_swipes = Swipe.objects.filter(
        swiper=request.user, 
        swipe_type='like'
    ).select_related('swiped').order_by('-created_at')
    
    liked_users = [swipe.swiped for swipe in liked_swipes]
    
    return render(request, 'dating/liked_users.html', {
        'liked_users': liked_users,
    })