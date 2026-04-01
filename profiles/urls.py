from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    path('<int:user_id>/', views.view_profile, name='view_profile'),
    path('edit/settings/', views.edit_profile_settings, name='edit_settings'),
    path('search/', views.search_profiles, name='search_profiles'),
]