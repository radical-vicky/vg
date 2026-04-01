from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from phonenumber_field.modelfields import PhoneNumberField

class User(AbstractUser):
    """
    Custom User model for VGConnect
    """
    phone = PhoneNumberField(unique=True, null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # Verification fields
    is_verified = models.BooleanField(default=False)
    verification_document = models.FileField(upload_to='verifications/', null=True, blank=True)
    
    # Profile change tracking
    last_avatar_change = models.DateTimeField(null=True, blank=True)
    last_nickname_change = models.DateTimeField(null=True, blank=True)
    
    # Service provider fields
    is_service_provider = models.BooleanField(default=False)
    provider_rating = models.FloatField(default=0.0)
    total_reviews = models.IntegerField(default=0)
    
    # Location
    city = models.CharField(max_length=100, blank=True)
    neighborhood = models.CharField(max_length=100, blank=True)
    
    # Security
    login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.email})"
    
    def can_change_avatar(self):
        """Check if user can change avatar (max once per 7 days)"""
        if not self.last_avatar_change:
            return True
        days_since_change = (timezone.now() - self.last_avatar_change).days
        return days_since_change >= 7
    
    def can_change_nickname(self):
        """Check if user can change nickname (max once per 7 days)"""
        if not self.last_nickname_change:
            return True
        days_since_change = (timezone.now() - self.last_nickname_change).days
        return days_since_change >= 7
    
    def is_account_locked(self):
        """Check if account is temporarily locked"""
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False
    
    def increment_login_attempts(self):
        """Increment login attempts and lock if exceeds limit"""
        self.login_attempts += 1
        if self.login_attempts >= 5:
            self.locked_until = timezone.now() + timezone.timedelta(minutes=30)
        self.save()
    
    def reset_login_attempts(self):
        """Reset login attempts on successful login"""
        self.login_attempts = 0
        self.locked_until = None
        self.save()