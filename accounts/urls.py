from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('profile/', views.profile_view, name='profile_view'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/update-avatar/', views.update_avatar, name='update_avatar'),
    path('become-provider/', views.become_service_provider, name='become_provider'),
]