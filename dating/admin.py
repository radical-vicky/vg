from django.contrib import admin
from django.utils.html import format_html
from .models import DatingProfile, ProfileMedia, Match, Swipe


# Option 1: Remove the inline from DatingProfileAdmin (simpler)
@admin.register(DatingProfile)
class DatingProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'looking_for', 'interested_in', 'is_complete', 'is_boosted', 'created_at')
    list_filter = ('gender', 'looking_for', 'interested_in', 'is_complete', 'is_boosted')
    search_fields = ('user__username', 'user__email', 'occupation')
    readonly_fields = ('created_at', 'updated_at')
    # Remove the inline line below
    # inlines = [ProfileMediaInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'age', 'gender', 'looking_for', 'interested_in')
        }),
        ('Preferences', {
            'fields': ('age_min', 'age_max', 'distance_max')
        }),
        ('Additional Info', {
            'fields': ('occupation', 'education', 'hobbies')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Premium Features', {
            'fields': ('is_boosted', 'boosted_until'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_complete', 'created_at', 'updated_at')
        }),
    )


@admin.register(ProfileMedia)
class ProfileMediaAdmin(admin.ModelAdmin):
    list_display = ('user', 'media_type', 'preview_thumbnail', 'is_primary', 'order', 'uploaded_at')
    list_filter = ('media_type', 'is_primary')
    search_fields = ('user__username', 'caption')
    readonly_fields = ('preview_full', 'uploaded_at')
    
    def preview_thumbnail(self, obj):
        if obj.file:
            if obj.media_type == 'image':
                return format_html('<img src="{}" style="height: 50px; width: 50px; object-fit: cover;" />', obj.file.url)
            else:
                return format_html('<span>Video</span>')
        return "No file"
    preview_thumbnail.short_description = 'Preview'
    
    def preview_full(self, obj):
        if obj.file:
            if obj.media_type == 'image':
                return format_html('<img src="{}" style="max-height: 300px;" />', obj.file.url)
            else:
                return format_html('<video controls style="max-height: 300px;"><source src="{}"></video>', obj.file.url)
        return "No file"
    preview_full.short_description = 'Preview'


# Option 2: Create a custom inline that links through User (if you want inline in DatingProfile admin)
class ProfileMediaInline(admin.TabularInline):
    model = ProfileMedia
    extra = 1
    fields = ('file', 'media_type', 'caption', 'is_primary', 'order', 'preview')
    readonly_fields = ('preview', 'media_type')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs
    
    def preview(self, obj):
        if obj.file:
            if obj.media_type == 'image':
                return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.file.url)
            else:
                return format_html('<video style="max-height: 100px; max-width: 100px;"><source src="{}"></video>', obj.file.url)
        return "No file"
    preview.short_description = 'Preview'


# Alternative: Custom UserAdmin to show ProfileMedia inline with User
from django.contrib.auth.admin import UserAdmin
from accounts.models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_verified', 'is_service_provider', 'date_joined')
    list_filter = ('is_verified', 'is_service_provider', 'is_active')
    search_fields = ('username', 'email')
    
    def get_inline_instances(self, request, obj=None):
        if not obj:
            return []
        return super().get_inline_instances(request, obj)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('user1', 'user2', 'matched_at', 'is_mutual')
    list_filter = ('is_mutual', 'matched_at')
    search_fields = ('user1__username', 'user2__username')


@admin.register(Swipe)
class SwipeAdmin(admin.ModelAdmin):
    list_display = ('swiper', 'swiped', 'swipe_type', 'created_at')
    list_filter = ('swipe_type', 'created_at')
    search_fields = ('swiper__username', 'swiped__username')