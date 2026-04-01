from django.db import models
from django.conf import settings
from django.utils import timezone

class DatingProfile(models.Model):
    """
    Extended dating profile with preferences and matching
    """
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dating_profile')
    
    # Basic Info
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('non_binary', 'Non-binary'),
        ('other', 'Other'),
    ], blank=True, null=True)
    
    # Preferences
    looking_for = models.CharField(max_length=20, choices=[
        ('friendship', 'Friendship'),
        ('casual', 'Casual Dating'),
        ('relationship', 'Serious Relationship'),
        ('marriage', 'Marriage'),
    ], blank=True, null=True)
    
    interested_in = models.CharField(
        max_length=50, 
        choices=[
            ('men', 'Men'),
            ('women', 'Women'),
            ('everyone', 'Everyone'),
        ],
        default='everyone',
        blank=True,
        null=True
    )
    
    # Dating preferences
    age_min = models.IntegerField(default=18)
    age_max = models.IntegerField(default=50)
    distance_max = models.IntegerField(default=50)
    
    # Additional info
    occupation = models.CharField(max_length=100, blank=True, null=True)
    education = models.CharField(max_length=100, blank=True, null=True)
    hobbies = models.TextField(blank=True, null=True, help_text="Separate with commas")
    
    # Location
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Profile completeness
    is_complete = models.BooleanField(default=False)
    
    # Premium features
    is_boosted = models.BooleanField(default=False)
    boosted_until = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'dating_profiles'
    
    def __str__(self):
        return f"Dating profile for {self.user.username}"
    
    def get_hobbies_list(self):
        if self.hobbies:
            return [h.strip() for h in self.hobbies.split(',') if h.strip()]
        return []
    
    def is_premium_active(self):
        if self.is_boosted and self.boosted_until:
            return self.boosted_until > timezone.now()
        return self.is_boosted


class ProfileMedia(models.Model):
    """
    Gallery images and videos for user profiles
    """
    MEDIA_TYPES = (
        ('image', 'Image'),
        ('video', 'Video'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='gallery_media')
    file = models.FileField(upload_to='profile_media/%Y/%m/%d/')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES, default='image')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'profile_media'
        ordering = ['order', '-uploaded_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.media_type} ({self.order})"
    
    def save(self, *args, **kwargs):
        # Auto-detect media type from file extension
        if self.file:
            ext = self.file.name.lower()
            if ext.endswith(('.mp4', '.mov', '.webm', '.avi', '.mkv', '.flv')):
                self.media_type = 'video'
            else:
                self.media_type = 'image'
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Delete the file from storage when the record is deleted
        if self.file:
            try:
                self.file.delete(save=False)
            except:
                pass
        super().delete(*args, **kwargs)


class Match(models.Model):
    """
    Matches between users
    """
    user1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_user1')
    user2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_user2')
    matched_at = models.DateTimeField(auto_now_add=True)
    is_mutual = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'matches'
        unique_together = ('user1', 'user2')
    
    def __str__(self):
        return f"Match between {self.user1.username} and {self.user2.username}"
    
    def get_other_user(self, user):
        if user == self.user1:
            return self.user2
        return self.user1


class Swipe(models.Model):
    """
    Swipe actions (like/nope)
    """
    SWIPE_TYPES = (
        ('like', 'Like'),
        ('nope', 'Nope'),
        ('super_like', 'Super Like'),
    )
    
    swiper = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='swipes_given')
    swiped = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='swipes_received')
    swipe_type = models.CharField(max_length=20, choices=SWIPE_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'swipes'
        unique_together = ('swiper', 'swiped')
    
    def __str__(self):
        return f"{self.swiper.username} {self.swipe_type} {self.swiped.username}"