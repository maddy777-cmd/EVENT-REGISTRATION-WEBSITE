from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator, RegexValidator
from .models import Registration, Event
import re


class RegistrationForm(forms.ModelForm):
    """Form for event registration"""
    
    # Custom validation for phone number
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number',
            'required': True
        }),
        help_text='Enter a valid phone number'
    )
    
    # Additional fields not in model
    accept_terms = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        error_messages={
            'required': 'You must accept the terms and conditions to register.'
        }
    )
    
    class Meta:
        model = Registration
        fields = [
            'first_name', 'last_name', 'email', 'phone', 'organization', 'job_title',
            'ticket_type', 'dietary_requirements', 'accessibility_requirements', 
            'special_requests', 'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name',
                'required': True
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email address',
                'required': True
            }),
            'organization': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Organization (optional)'
            }),
            'job_title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Job title (optional)'
            }),
            'ticket_type': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'dietary_requirements': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Please specify any dietary restrictions or allergies'
            }),
            'accessibility_requirements': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Please specify any accessibility needs'
            }),
            'special_requests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any other special requests or comments'
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Emergency contact name'
            }),
            'emergency_contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Emergency contact phone'
            }),
            'emergency_contact_relationship': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Relationship to you'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.event = kwargs.pop('event', None)
        super().__init__(*args, **kwargs)
        
        # Filter ticket types for the specific event
        if self.event:
            self.fields['ticket_type'].queryset = self.event.ticket_types.filter(is_active=True)
            self.fields['ticket_type'].empty_label = "Select ticket type"
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        if len(first_name) < 2:
            raise ValidationError('First name must be at least 2 characters long.')
        if not first_name.isalpha():
            raise ValidationError('First name can only contain letters.')
        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        if len(last_name) < 2:
            raise ValidationError('Last name must be at least 2 characters long.')
        if not last_name.isalpha():
            raise ValidationError('Last name can only contain letters.')
        return last_name
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not self.event:
            return email
        
        # Check if email is already registered for this event
        existing = Registration.objects.filter(event=self.event, email=email)
        if existing.exists():
            raise ValidationError('This email is already registered for this event.')
        
        return email
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        
        # Remove common separators
        cleaned_phone = re.sub(r'[\s\-\(\)\.]', '', phone)
        
        # Check if it contains at least 10 digits
        digits = re.findall(r'\d', cleaned_phone)
        if len(digits) < 10:
            raise ValidationError('Phone number must contain at least 10 digits.')
        
        # Check if it starts with + (international format) or just digits
        if not cleaned_phone.startswith('+') and not cleaned_phone.isdigit():
            raise ValidationError('Phone number can only contain digits, spaces, hyphens, and parentheses.')
        
        return phone
    
    def clean(self):
        cleaned_data = super().clean()
        ticket_type = cleaned_data.get('ticket_type')
        
        if ticket_type and self.event:
            # Check if ticket type is available
            if not ticket_type.is_available():
                raise ValidationError({
                    'ticket_type': 'This ticket type is no longer available.'
                })
            
            # Check if event registration is open
            if not self.event.is_registration_open():
                raise ValidationError('Registration for this event is closed.')
        
        return cleaned_data
    
    def clean_emergency_contact_phone(self):
        phone = self.cleaned_data.get('emergency_contact_phone')
        if phone:  # Only validate if provided
            cleaned_phone = re.sub(r'[\s\-\(\)\.]', '', phone)
            digits = re.findall(r'\d', cleaned_phone)
            if len(digits) < 10:
                raise ValidationError('Emergency contact phone must contain at least 10 digits.')
        return phone


class ContactForm(forms.Form):
    """Form for general inquiries"""
    name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your name',
            'required': True
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your email',
            'required': True
        })
    )
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Subject',
            'required': True
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Your message',
            'required': True
        })
    )