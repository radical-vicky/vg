from django.db import models
from django.conf import settings

class Category(models.Model):
    """
    Service categories
    """
    name = models.CharField(max_length=100)
    icon = models.ImageField(upload_to='category_icons/', null=True, blank=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def get_subcategories(self):
        return self.category_set.all()

class ServiceListing(models.Model):
    """
    Premium service listings (like movie cards)
    """
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='listings'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='listings')
    
    # Media
    cover_image = models.ImageField(upload_to='listing_covers/')
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_unit = models.CharField(max_length=50, default='per hour')
    
    # Location
    location = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    neighborhood = models.CharField(max_length=100)
    
    # Premium features
    is_featured = models.BooleanField(default=False)
    featured_until = models.DateTimeField(null=True, blank=True)
    views = models.IntegerField(default=0)
    
    # Availability
    is_available = models.BooleanField(default=True)
    
    # Ratings
    rating = models.FloatField(default=0.0)
    review_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'service_listings'
        ordering = ['-is_featured', '-created_at']
    
    def __str__(self):
        return self.title
    
    def increment_views(self):
        self.views += 1
        self.save()

class ServiceImage(models.Model):
    """
    Gallery images for service listings
    """
    listing = models.ForeignKey(ServiceListing, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='service_gallery/')
    order = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'service_images'
        ordering = ['order']
    
    def __str__(self):
        return f"Image for {self.listing.title}"

class Review(models.Model):
    """
    Reviews and ratings for service providers
    """
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='reviews_given'
    )
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='reviews_received'
    )
    listing = models.ForeignKey(ServiceListing, on_delete=models.CASCADE, null=True, blank=True)
    rating = models.IntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    comment = models.TextField()
    is_verified = models.BooleanField(default=False)  # Verified purchase/service
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'reviews'
        unique_together = ('reviewer', 'provider', 'listing')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review by {self.reviewer.username}: {self.rating} stars"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update provider's rating
        reviews = Review.objects.filter(provider=self.provider)
        avg_rating = sum(r.rating for r in reviews) / reviews.count()
        self.provider.provider_rating = avg_rating
        self.provider.total_reviews = reviews.count()
        self.provider.save()