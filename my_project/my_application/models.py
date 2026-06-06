from django.db import models
from django.utils import timezone
from django.core.validators import EmailValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import uuid
from datetime import datetime, timedelta


class Event(models.Model):
    """Model for events"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=200)
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True)
    
    # Event details
    event_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue_name = models.CharField(max_length=200)
    venue_address = models.TextField()
    venue_city = models.CharField(max_length=100)
    venue_image = models.ImageField(upload_to='venues/', blank=True, null=True)
    
    # Registration
    registration_deadline = models.DateField()
    max_attendees = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-event_date']
        verbose_name_plural = "Events"
    
    def __str__(self):
        return self.title
    
    def clean(self):
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({'end_time': 'End time must be after start time'})
        if self.registration_deadline and self.event_date and self.registration_deadline > self.event_date:
            raise ValidationError({'registration_deadline': 'Registration deadline must be before event date'})
    
    def is_registration_open(self):
        """Check if registration is still open"""
        now = timezone.now().date()
        return (
            self.status == 'published' and
            now <= self.registration_deadline and
            self.registrations.filter(status='confirmed').count() < self.max_attendees
        )
    
    def get_registration_count(self):
        """Get number of confirmed registrations"""
        return self.registrations.filter(status='confirmed').count()
    
    def get_available_spots(self):
        """Get number of available spots"""
        return self.max_attendees - self.get_registration_count()


class TicketType(models.Model):
    """Model for different ticket types"""
    TICKET_TYPES = [
        ('regular', 'Regular'),
        ('vip', 'VIP'),
        ('student', 'Student'),
        ('early_bird', 'Early Bird'),
    ]
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='ticket_types')
    name = models.CharField(max_length=100)
    ticket_type = models.CharField(max_length=20, choices=TICKET_TYPES, default='regular')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    quantity_available = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    sale_start = models.DateTimeField(blank=True, null=True)
    sale_end = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['price']
        unique_together = ['event', 'ticket_type']
    
    def __str__(self):
        return f"{self.event.title} - {self.name}"
    
    def is_available(self):
        """Check if ticket type is available for purchase"""
        now = timezone.now()
        if not self.is_active:
            return False
        if self.sale_start and now < self.sale_start:
            return False
        if self.sale_end and now > self.sale_end:
            return False
        if self.quantity_available <= 0:
            return False
        return True


class Speaker(models.Model):
    """Model for event speakers"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='speakers')
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200)  # e.g., "CEO", "Professor"
    company = models.CharField(max_length=200, blank=True)
    bio = models.TextField()
    photo = models.ImageField(upload_to='speakers/', blank=True, null=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name


class Schedule(models.Model):
    """Model for event schedule items"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='schedules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    speaker = models.ForeignKey(Speaker, on_delete=models.SET_NULL, null=True, blank=True, related_name='schedules')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=200, blank=True)  # Room or area
    session_type = models.CharField(max_length=50, choices=[
        ('keynote', 'Keynote'),
        ('workshop', 'Workshop'),
        ('panel', 'Panel Discussion'),
        ('break', 'Break'),
        ('lunch', 'Lunch'),
        ('networking', 'Networking'),
        ('other', 'Other'),
    ], default='other')
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['date', 'start_time', 'order']
    
    def __str__(self):
        return f"{self.date} {self.start_time} - {self.title}"
    
    def clean(self):
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({'end_time': 'End time must be after start time'})


class Registration(models.Model):
    """Model for event registrations"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('attended', 'Attended'),
        ('no_show', 'No Show'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded'),
        ('failed', 'Failed'),
    ]
    
    # Unique identifier
    registration_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True, editable=False)
    
    # Event and ticket
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    ticket_type = models.ForeignKey(TicketType, on_delete=models.SET_NULL, null=True)
    
    # Attendee information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(validators=[EmailValidator()])
    phone = models.CharField(max_length=20)
    organization = models.CharField(max_length=200, blank=True)
    job_title = models.CharField(max_length=200, blank=True)
    
    # Special requirements
    dietary_requirements = models.TextField(blank=True, help_text="Any dietary restrictions or allergies")
    accessibility_requirements = models.TextField(blank=True, help_text="Any accessibility needs")
    special_requests = models.TextField(blank=True)
    
    # Emergency contact
    emergency_contact_name = models.CharField(max_length=200, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relationship = models.CharField(max_length=100, blank=True)
    
    # Status and payment
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_date = models.DateTimeField(blank=True, null=True)
    payment_method = models.CharField(max_length=50, blank=True)
    transaction_id = models.CharField(max_length=200, blank=True)
    
    # Timestamps
    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmation_email_sent = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-registered_at']
        verbose_name_plural = "Registrations"
        unique_together = ['event', 'email']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.event.title}"
    
    def clean(self):
        if self.phone:
            # Basic phone validation
            if not any(c.isdigit() for c in self.phone):
                raise ValidationError({'phone': 'Phone number must contain at least one digit'})
    
    def generate_qr_code(self):
        """Generate QR code for this registration"""
        import qrcode
        from io import BytesIO
        from django.core.files.base import ContentFile
        
        # Create QR code data
        qr_data = f"EVENT:{self.event.id};REG:{self.registration_id};EMAIL:{self.email}"
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save to BytesIO
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Save to file
        filename = f"qr_{self.registration_id}.png"
        self.qr_code.save(filename, ContentFile(buffer.getvalue()), save=True)
    
    def get_full_name(self):
        """Get full name of attendee"""
        return f"{self.first_name} {self.last_name}"
    
    def send_confirmation_email(self):
        """Send confirmation email to attendee"""
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        from django.conf import settings
        
        if self.confirmation_email_sent:
            return False
        
        subject = f"Registration Confirmed: {self.event.title}"
        
        context = {
            'registration': self,
            'event': self.event,
            'attendee_name': self.get_full_name(),
        }
        
        html_message = render_to_string('emails/confirmation.html', context)
        plain_message = render_to_string('emails/confirmation.txt', context)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        self.confirmation_email_sent = True
        self.save()
        return True


class EventImage(models.Model):
    """Model for additional event images"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='event_images/')
    caption = models.CharField(max_length=200, blank=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'id']
    
    def __str__(self):
        return f"Image for {self.event.title}"


class EventFAQ(models.Model):
    """Model for event FAQs"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=500)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'id']
    
    def __str__(self):
        return self.question


class Sponsor(models.Model):
    """Model for event sponsors"""
    SPONSOR_LEVELS = [
        ('platinum', 'Platinum'),
        ('gold', 'Gold'),
        ('silver', 'Silver'),
        ('bronze', 'Bronze'),
        ('community', 'Community'),
    ]
    
    name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='sponsors/')
    website = models.URLField()
    description = models.TextField(blank=True)
    sponsor_level = models.CharField(max_length=20, choices=SPONSOR_LEVELS, default='bronze')
    events = models.ManyToManyField(Event, related_name='sponsors', blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name