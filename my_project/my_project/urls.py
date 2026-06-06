from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from my_application import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Main pages
    path('', views.home, name='home'),
    path('events/', views.event_list, name='event_list'),
    path('event/<slug:slug>/', views.event_detail, name='event_detail'),
    path('event/<slug:slug>/register/', views.register_event, name='register_event'),
    path('registration/success/<uuid:registration_id>/', views.registration_success, name='registration_success'),
    path('registration/qr/<uuid:registration_id>/', views.download_qr_code, name='download_qr_code'),
    path('contact/', views.contact_view, name='contact'),
    
    # AJAX endpoints
    path('api/check-availability/<slug:slug>/', views.check_availability, name='check_availability'),
    path('api/validate-email/', views.validate_email, name='validate_email'),
    
    # Admin dashboard
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)