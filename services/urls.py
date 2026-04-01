from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.listing_list, name='listing_list'),
    path('<int:listing_id>/', views.listing_detail, name='listing_detail'),
    path('create/', views.create_listing, name='create_listing'),
    path('<int:listing_id>/review/', views.add_review, name='add_review'),
    path('search/', views.search_listings, name='search_listings'),
]