from django.contrib import admin
from .models import Category, ServiceListing, ServiceImage, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'order', 'created_at')
    list_filter = ('parent',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'name': ('name',)}

class ServiceImageInline(admin.TabularInline):
    model = ServiceImage
    extra = 1

@admin.register(ServiceListing)
class ServiceListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'provider', 'category', 'price', 'is_featured', 'is_available', 'views', 'rating')
    list_filter = ('is_featured', 'is_available', 'category', 'city')
    search_fields = ('title', 'description', 'provider__username')
    readonly_fields = ('views', 'rating', 'review_count', 'created_at', 'updated_at')
    inlines = [ServiceImageInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewer', 'provider', 'rating', 'is_verified', 'created_at')
    list_filter = ('rating', 'is_verified')
    search_fields = ('reviewer__username', 'provider__username', 'comment')