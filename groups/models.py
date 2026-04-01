from django.db import models
from django.conf import settings

class Group(models.Model):
    """
    Community groups based on interests or locations
    """
    name = models.CharField(max_length=255)
    description = models.TextField(max_length=1000)
    photo = models.ImageField(upload_to='group_photos/', null=True, blank=True)
    
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='joined_groups')
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='admin_groups'
    )
    moderators = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='moderated_groups', blank=True)
    
    # Group type
    GROUP_TYPES = (
        ('public', 'Public'),
        ('private', 'Private'),
        ('hidden', 'Hidden'),
    )
    group_type = models.CharField(max_length=10, choices=GROUP_TYPES, default='public')
    
    # Location-based
    city = models.CharField(max_length=100, blank=True)
    neighborhood = models.CharField(max_length=100, blank=True)
    
    # Statistics
    member_count = models.IntegerField(default=0)
    post_count = models.IntegerField(default=0)
    
    # Premium groups
    is_premium = models.BooleanField(default=False)
    premium_until = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'groups'
        ordering = ['-member_count']
    
    def __str__(self):
        return self.name
    
    def update_member_count(self):
        """Update member count"""
        self.member_count = self.members.count()
        self.save()
    
    def is_member(self, user):
        """Check if user is a member"""
        return self.members.filter(id=user.id).exists()
    
    def is_moderator(self, user):
        """Check if user is a moderator"""
        return self.moderators.filter(id=user.id).exists() or self.admin == user

class GroupMessage(models.Model):
    """
    Messages within groups
    """
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    is_pinned = models.BooleanField(default=False)
    is_announcement = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'group_messages'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}"