from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, FileResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from .models import Event, Speaker, Schedule, Registration, TicketType, Sponsor, EventFAQ
from .forms import RegistrationForm, ContactForm


def home(request):
    """Home page with featured events"""
    # Get published events ordered by date
    upcoming_events = Event.objects.filter(
        status='published',
        event_date__gte=timezone.now().date()
    ).order_by('event_date')[:6]
    
    # Get featured speakers
    featured_speakers = Speaker.objects.filter(is_featured=True)[:8]
    
    # Get active sponsors
    sponsors = Sponsor.objects.filter(is_active=True).order_by('sponsor_level', 'order')
    
    context = {
        'upcoming_events': upcoming_events,
        'featured_speakers': featured_speakers,
        'sponsors': sponsors,
        'page_title': 'EventHub - Event Registration Platform',
    }
    return render(request, 'my_application/home.html', context)


def event_list(request):
    """List all published events"""
    # Get filter parameters
    search_query = request.GET.get('search', '')
    city = request.GET.get('city', '')
    
    # Base queryset
    events = Event.objects.filter(status='published')
    
    # Apply filters
    if search_query:
        events = events.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(venue_city__icontains=search_query)
        )
    
    if city:
        events = events.filter(venue_city__icontains=city)
    
    # Order by date
    events = events.order_by('event_date')
    
    # Pagination
    paginator = Paginator(events, 9)  # 9 events per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get unique cities for filter
    cities = Event.objects.filter(status='published').values_list('venue_city', flat=True).distinct()
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_city': city,
        'cities': cities,
        'page_title': 'Events - EventHub',
    }
    return render(request, 'my_application/event_list.html', context)


def event_detail(request, slug):
    """Event detail page"""
    event = get_object_or_404(Event, slug=slug, status='published')
    
    # Get related data
    speakers = event.speakers.all()
    schedules = event.schedules.all()
    ticket_types = event.ticket_types.filter(is_active=True)
    faqs = event.faqs.all()
    images = event.images.all()
    
    # Check if registration is open
    registration_open = event.is_registration_open()
    
    # Get available spots
    available_spots = event.get_available_spots()
    
    context = {
        'event': event,
        'speakers': speakers,
        'schedules': schedules,
        'ticket_types': ticket_types,
        'faqs': faqs,
        'images': images,
        'registration_open': registration_open,
        'available_spots': available_spots,
        'page_title': event.title,
    }
    return render(request, 'my_application/event_detail.html', context)


def register_event(request, slug):
    """Register for an event"""
    event = get_object_or_404(Event, slug=slug, status='published')
    
    # Check if registration is open
    if not event.is_registration_open():
        messages.error(request, 'Registration for this event is closed.')
        return redirect('event_detail', slug=event.slug)
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST, event=event)
        if form.is_valid():
            # Create registration
            registration = form.save(commit=False)
            registration.event = event
            registration.status = 'pending'  # Will be confirmed after payment
            registration.payment_amount = form.cleaned_data['ticket_type'].price
            registration.save()
            
            # Generate QR code
            registration.generate_qr_code()
            
            # Send confirmation email
            try:
                registration.send_confirmation_email()
            except Exception as e:
                # Log error but don't fail registration
                print(f"Error sending email: {e}")
            
            messages.success(request, 'Registration successful! Please check your email for confirmation.')
            return redirect('registration_success', registration_id=registration.registration_id)
    else:
        form = RegistrationForm(event=event)
    
    context = {
        'event': event,
        'form': form,
        'page_title': f'Register - {event.title}',
    }
    return render(request, 'my_application/register.html', context)


def registration_success(request, registration_id):
    """Success page after registration"""
    registration = get_object_or_404(Registration, registration_id=registration_id)
    
    context = {
        'registration': registration,
        'event': registration.event,
        'page_title': 'Registration Successful',
    }
    return render(request, 'my_application/registration_success.html', context)


def download_qr_code(request, registration_id):
    """Download QR code as image"""
    registration = get_object_or_404(Registration, registration_id=registration_id)
    
    if registration.qr_code:
        response = FileResponse(open(registration.qr_code.path, 'rb'), content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="qr_ticket_{registration.registration_id}.png"'
        return response
    
    messages.error(request, 'QR code not available.')
    return redirect('registration_success', registration_id=registration_id)


def contact_view(request):
    """Contact form page"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # Here you would typically send an email or save to database
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('contact')
    else:
        form = ContactForm()
    
    context = {
        'form': form,
        'page_title': 'Contact Us',
    }
    return render(request, 'my_application/contact.html', context)


# AJAX Views
@require_http_methods(["GET"])
def check_availability(request, slug):
    """Check event availability (AJAX)"""
    event = get_object_or_404(Event, slug=slug)
    
    data = {
        'is_open': event.is_registration_open(),
        'available_spots': event.get_available_spots(),
        'registration_deadline': event.registration_deadline.strftime('%B %d, %Y'),
    }
    
    return JsonResponse(data)


@require_http_methods(["POST"])
def validate_email(request):
    """Validate email availability (AJAX)"""
    email = request.POST.get('email', '')
    event_slug = request.POST.get('event_slug', '')
    
    if not email or not event_slug:
        return JsonResponse({'valid': False, 'message': 'Email and event are required'})
    
    event = get_object_or_404(Event, slug=event_slug)
    
    # Check if email is already registered
    exists = Registration.objects.filter(event=event, email=email).exists()
    
    if exists:
        return JsonResponse({
            'valid': False, 
            'message': 'This email is already registered for this event'
        })
    
    return JsonResponse({'valid': True, 'message': 'Email is available'})


# Admin Dashboard Views
def admin_dashboard(request):
    """Admin dashboard with statistics"""
    if not request.user.is_authenticated or not request.user.is_staff:
        messages.error(request, 'You must be logged in as staff to access this page.')
        return redirect('home')
    
    from django.db.models import Sum
    
    # Basic statistics
    total_events = Event.objects.count()
    active_events = Event.objects.filter(status='published', event_date__gte=timezone.now().date()).count()
    total_registrations = Registration.objects.count()
    confirmed_registrations = Registration.objects.filter(status='confirmed').count()
    
    revenue_query = Registration.objects.filter(status='confirmed').aggregate(total=Sum('payment_amount'))
    total_revenue = revenue_query['total'] or 0.00
    
    # Recent registrations
    recent_registrations = Registration.objects.select_related('event', 'ticket_type').all().order_by('-registered_at')[:5]
    
    # Events Summary
    events_summary = Event.objects.all().order_by('-event_date')
    
    context = {
        'total_events': total_events,
        'active_events': active_events,
        'total_registrations': total_registrations,
        'confirmed_registrations': confirmed_registrations,
        'total_revenue': total_revenue,
        'recent_registrations': recent_registrations,
        'events_summary': events_summary,
        'page_title': 'Admin Dashboard',
    }
    return render(request, 'my_application/admin/dashboard.html', context)