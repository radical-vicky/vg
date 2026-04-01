from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Category, ServiceListing, ServiceImage, Review
from profiles.models import Profile
import json

def listing_list(request):
    """List all service listings"""
    listings = ServiceListing.objects.filter(is_available=True)
    
    # Filter by category
    category_id = request.GET.get('category')
    if category_id:
        listings = listings.filter(category_id=category_id)
    
    # Filter by location
    city = request.GET.get('city')
    if city:
        listings = listings.filter(city__icontains=city)
    
    # Filter by price range
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        listings = listings.filter(price__gte=min_price)
    if max_price:
        listings = listings.filter(price__lte=max_price)
    
    # Search
    search = request.GET.get('search')
    if search:
        listings = listings.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(provider__username__icontains=search)
        )
    
    # Order by
    order_by = request.GET.get('order_by', '-created_at')
    listings = listings.order_by(order_by)
    
    # Pagination
    paginator = Paginator(listings, 12)
    page = request.GET.get('page')
    listings_page = paginator.get_page(page)
    
    # Get all categories for filter
    categories = Category.objects.all()
    
    return render(request, 'services/listing_list.html', {
        'listings': listings_page,
        'categories': categories,
        'current_category': category_id,
    })

def listing_detail(request, listing_id):
    """View service listing details"""
    listing = get_object_or_404(ServiceListing, id=listing_id, is_available=True)
    listing.increment_views()
    
    # Get reviews for this listing
    reviews = Review.objects.filter(listing=listing)[:10]
    
    # Check if user can review
    can_review = False
    if request.user.is_authenticated:
        # Check if user has purchased this service (you can implement this logic)
        can_review = True
    
    return render(request, 'services/listing_detail.html', {
        'listing': listing,
        'reviews': reviews,
        'can_review': can_review,
    })

@login_required
def create_listing(request):
    """Create a new service listing"""
    if not request.user.is_service_provider:
        messages.error(request, 'You must be a service provider to create listings')
        return redirect('accounts:become_provider')
    
    if request.method == 'POST':
        # Create listing
        listing = ServiceListing.objects.create(
            provider=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            category_id=request.POST.get('category'),
            price=request.POST.get('price'),
            price_unit=request.POST.get('price_unit', 'per hour'),
            location=request.POST.get('location'),
            city=request.POST.get('city'),
            neighborhood=request.POST.get('neighborhood'),
            cover_image=request.FILES.get('cover_image'),
        )
        
        # Handle gallery images
        images = request.FILES.getlist('gallery')
        for i, image in enumerate(images):
            ServiceImage.objects.create(
                listing=listing,
                image=image,
                order=i
            )
        
        messages.success(request, 'Listing created successfully!')
        return redirect('services:listing_detail', listing_id=listing.id)
    
    categories = Category.objects.all()
    return render(request, 'services/create_listing.html', {
        'categories': categories,
    })

@login_required
@require_http_methods(["POST"])
def add_review(request, listing_id):
    """Add a review for a service"""
    listing = get_object_or_404(ServiceListing, id=listing_id)
    
    # Check if user can review
    # You should add logic to check if user actually purchased/used the service
    
    rating = int(request.POST.get('rating'))
    comment = request.POST.get('comment')
    
    review, created = Review.objects.get_or_create(
        reviewer=request.user,
        provider=listing.provider,
        listing=listing,
        defaults={
            'rating': rating,
            'comment': comment,
            'is_verified': True,  # Set to True if service was actually used
        }
    )
    
    if not created:
        # Update existing review
        review.rating = rating
        review.comment = comment
        review.save()
        messages.success(request, 'Review updated successfully!')
    else:
        messages.success(request, 'Review added successfully!')
    
    return redirect('services:listing_detail', listing_id=listing.id)

def search_listings(request):
    """API endpoint to search listings"""
    query = request.GET.get('q', '')
    listings = ServiceListing.objects.filter(
        Q(title__icontains=query) |
        Q(description__icontains=query),
        is_available=True
    )[:20]
    
    results = []
    for listing in listings:
        results.append({
            'id': listing.id,
            'title': listing.title,
            'price': str(listing.price),
            'price_unit': listing.price_unit,
            'cover_image': listing.cover_image.url if listing.cover_image else None,
            'rating': listing.rating,
            'city': listing.city,
        })
    
    return JsonResponse({'listings': results})