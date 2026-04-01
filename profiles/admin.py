from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_featured', 'is_available', 'allow_calls', 'created_at')
    list_filter = ('is_featured', 'is_available', 'allow_calls')
    search_fields = ('user__username', 'user__email', 'service_description')
    readonly_fields = ('created_at', 'updated_at')