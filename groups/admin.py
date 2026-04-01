from django.contrib import admin
from .models import Group, GroupMessage

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'group_type', 'member_count', 'is_premium', 'created_at')
    list_filter = ('group_type', 'is_premium', 'city')
    search_fields = ('name', 'description')
    filter_horizontal = ('members', 'moderators')
    readonly_fields = ('member_count', 'post_count', 'created_at', 'updated_at')

@admin.register(GroupMessage)
class GroupMessageAdmin(admin.ModelAdmin):
    list_display = ('group', 'sender', 'content_preview', 'is_pinned', 'is_announcement', 'created_at')
    list_filter = ('is_pinned', 'is_announcement')
    search_fields = ('content', 'sender__username')
    
    def content_preview(self, obj):
        return obj.content[:50]
    content_preview.short_description = 'Content'