from django.core.management.base import BaseCommand
from services.models import Category

class Command(BaseCommand):
    help = 'Seed initial service categories'

    def handle(self, *args, **kwargs):
        categories = [
            {'name': 'Photography', 'description': 'Professional photography services'},
            {'name': 'Videography', 'description': 'Video shooting and editing'},
            {'name': 'Graphic Design', 'description': 'Logo, branding, and design services'},
            {'name': 'Web Development', 'description': 'Website and web app development'},
            {'name': 'Mobile App Development', 'description': 'Android and iOS app development'},
            {'name': 'Content Writing', 'description': 'Blog posts, articles, and copywriting'},
            {'name': 'Social Media Management', 'description': 'Social media marketing and management'},
            {'name': 'Digital Marketing', 'description': 'SEO, SEM, and online advertising'},
            {'name': 'Event Planning', 'description': 'Event organization and coordination'},
            {'name': 'Catering', 'description': 'Food and beverage services'},
            {'name': 'Cleaning Services', 'description': 'Home and office cleaning'},
            {'name': 'Plumbing', 'description': 'Plumbing repair and installation'},
            {'name': 'Electrical', 'description': 'Electrical repair and installation'},
            {'name': 'Tutoring', 'description': 'Academic and skill tutoring'},
            {'name': 'Fitness Training', 'description': 'Personal training and fitness coaching'},
            {'name': 'Beauty Services', 'description': 'Hair, makeup, and beauty treatments'},
            {'name': 'Transportation', 'description': 'Ride and delivery services'},
            {'name': 'Handyman', 'description': 'General repair and maintenance'},
        ]
        
        for cat in categories:
            Category.objects.get_or_create(
                name=cat['name'],
                defaults={'description': cat['description']}
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded categories'))