from django.urls import path
from . import views

app_name = 'dating'

urlpatterns = [
    path('discover/', views.discover, name='discover'),
    path('matches/', views.matches, name='matches'),
    path('swipe/', views.swipe, name='swipe'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('preferences/', views.preferences, name='preferences'),
    path('profile/<int:user_id>/', views.profile_view, name='profile'),
    path('passed/', views.passed_users, name='passed_users'),
    path('liked/', views.liked_users, name='liked_users'),
    path('reset-passes/', views.reset_passes, name='reset_passes'),
]