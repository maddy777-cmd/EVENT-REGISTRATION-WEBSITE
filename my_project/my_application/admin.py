from django.contrib import admin
from .models import Event, TicketType, Speaker, Schedule, Registration, EventImage, EventFAQ, Sponsor


class TicketTypeInline(admin.TabularInline):
    model = TicketType
    extra = 1


class ScheduleInline(admin.TabularInline):
    model = Schedule
    extra = 1


class EventFAQInline(admin.TabularInline):
    model = EventFAQ
    extra = 1


class EventImageInline(admin.TabularInline):
    model = EventImage
    extra = 1


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'event_date', 'venue_city', 'status', 
        'registration_deadline', 'max_attendees', 
        'get_registration_count', 'registration_fee'
    )
    list_filter = ('status', 'event_date', 'venue_city')
    search_fields = ('title', 'description', 'venue_name', 'venue_city')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [TicketTypeInline, ScheduleInline, EventFAQInline, EventImageInline]
    date_hierarchy = 'event_date'
    ordering = ('-event_date',)

    def get_registration_count(self, obj):
        return obj.get_registration_count()
    get_registration_count.short_description = 'Registrations'


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'registration_id', 'first_name', 'last_name', 'email', 
        'event', 'ticket_type', 'status', 'payment_status', 
        'payment_amount', 'registered_at'
    )
    list_filter = ('status', 'payment_status', 'event', 'registered_at')
    search_fields = ('first_name', 'last_name', 'email', 'phone', 'registration_id')
    readonly_fields = ('registration_id', 'qr_code', 'registered_at', 'updated_at')
    date_hierarchy = 'registered_at'
    ordering = ('-registered_at',)


@admin.register(Speaker)
class SpeakerAdmin(admin.ModelAdmin):
    list_display = ('name', 'event', 'title', 'company', 'is_featured', 'order')
    list_filter = ('event', 'is_featured', 'company')
    search_fields = ('name', 'title', 'company', 'bio')
    ordering = ('event', 'order', 'name')


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'event', 'ticket_type', 'price', 'quantity_available', 'is_active')
    list_filter = ('event', 'ticket_type', 'is_active')
    search_fields = ('name', 'description')


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('title', 'event', 'speaker', 'date', 'start_time', 'end_time', 'location', 'session_type')
    list_filter = ('event', 'date', 'session_type')
    search_fields = ('title', 'description', 'location')
    ordering = ('date', 'start_time')


@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    list_display = ('name', 'sponsor_level', 'is_active', 'order')
    list_filter = ('sponsor_level', 'is_active')
    search_fields = ('name', 'description')
    ordering = ('order', 'name')


@admin.register(EventImage)
class EventImageAdmin(admin.ModelAdmin):
    list_display = ('event', 'caption', 'is_featured', 'order')
    list_filter = ('event', 'is_featured')
    search_fields = ('caption',)


@admin.register(EventFAQ)
class EventFAQAdmin(admin.ModelAdmin):
    list_display = ('event', 'question', 'order')
    list_filter = ('event',)
    search_fields = ('question', 'answer')
