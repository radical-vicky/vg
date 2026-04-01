from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Profile
from services.models import ServiceListing, Review
from accounts.models import User
import json

@login_required
def view_profile(request, user_id):
    """View another user's profile"""
    profile_user = get_object_or_404(User, id=user_id)
    profile, created = Profile.objects.get_or_create(user=profile_user)
    
    # Get user's service listings
    listings = ServiceListing.objects.filter(provider=profile_user, is_available=True)
    
    # Get user's reviews
    reviews = Review.objects.filter(provider=profile_user).order_by('-created_at')[:10]
    
    context = {
        'profile_user': profile_user,
        'profile': profile,
        'listings': listings,
        'reviews': reviews,
    }
    return render(request, 'profiles/view_profile.html', context)

@login_required
def edit_profile_settings(request):
    """Edit profile settings"""
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Update service details
        profile.service_description = request.POST.get('service_description', '')
        
        service_rates = request.POST.get('service_rates')
        if service_rates:
            profile.service_rates = service_rates
        
        profile.rate_unit = request.POST.get('rate_unit', '')
        profile.allow_calls = request.POST.get('allow_calls') == 'on'
        profile.allow_messages = request.POST.get('allow_messages') == 'on'
        profile.is_available = request.POST.get('is_available') == 'on'
        
        # Update social links
        profile.instagram = request.POST.get('instagram', '')
        profile.twitter = request.POST.get('twitter', '')
        profile.facebook = request.POST.get('facebook', '')
        
        profile.save()
        
        from django.contrib import messages
        messages.success(request, 'Profile settings updated successfully')
        return redirect('profiles:view_profile', user_id=request.user.id)
    
    return render(request, 'profiles/edit_settings.html', {'profile': profile})

@require_http_methods(["GET"])
def search_profiles(request):
    """Search for profiles"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    location = request.GET.get('location', '')
    
    users = User.objects.filter(is_service_provider=True)
    
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(bio__icontains=query) |
            Q(profile__service_description__icontains=query)
        )
    
    if location:
        users = users.filter(
            Q(city__icontains=location) |
            Q(neighborhood__icontains=location)
        )
    
    # Order by rating and featured status
    users = users.order_by('-provider_rating')
    
    # Get profiles
    results = []
    for user in users[:50]:  # Limit to 50 results
        results.append({
            'id': user.id,
            'username': user.username,
            'avatar': user.avatar.url if user.avatar else None,
            'rating': user.provider_rating,
            'city': user.city,
            'bio': user.bio[:100] if user.bio else '',
        })
    
    return JsonResponse({'profiles': results})