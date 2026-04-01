from django.db import models
from django.conf import settings

class Profile(models.Model):
    """
    Extended profile for users with service offerings
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='profile'
    )
    
    # Service details
    service_description = models.TextField(max_length=1000, blank=True)
    service_rates = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    rate_unit = models.CharField(max_length=50, blank=True, help_text="e.g., per hour, per day, per job")
    
    # Featured profile (premium)
    is_featured = models.BooleanField(default=False)
    featured_until = models.DateTimeField(null=True, blank=True)
    
    # Contact preferences
    allow_calls = models.BooleanField(default=True)
    allow_messages = models.BooleanField(default=True)
    
    # Availability
    is_available = models.BooleanField(default=True)
    available_from = models.TimeField(null=True, blank=True)
    available_to = models.TimeField(null=True, blank=True)
    
    # Social links
    instagram = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'profiles'
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
    
    def __str__(self):
        return f"Profile for {self.user.username}"
    
    def get_average_rating(self):
        """Calculate average rating from reviews"""
        from services.models import Review
        reviews = Review.objects.filter(provider=self.user)
        if reviews:
            return sum(r.rating for r in reviews) / reviews.count()
        return 0.0
    
    def is_featured_active(self):
        """Check if featured status is still active"""
        if self.is_featured and self.featured_until:
            from django.utils import timezone
            return self.featured_until > timezone.now()
        return self.is_featured