from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from dating.views import home  # Import home view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', home, name='home'),  # Main home page
    path('dating/', include('dating.urls')),  # Dating app
    path('chat/', include('chat.urls')),  # Chat app
    path('profiles/', include('profiles.urls')),  # Service profiles
    path('groups/', include('groups.urls')),  # Groups app
    path('services/', include('services.urls')),  # Services marketplace
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)