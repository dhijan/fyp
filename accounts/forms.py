from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from core.models import Area
from .models import User


class DocumentsForm(forms.Form):
    citizenship = forms.ImageField(label='Citizenship photo')
    selfie = forms.ImageField(label='Photograph of yourself')


class RegisterForm(DocumentsForm):
    full_name = forms.CharField(max_length=100, label='Full name')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=20, label='Phone number')
    area = forms.ModelChoiceField(queryset=Area.objects.filter(is_active=True), label='Area')
    password = forms.CharField(label='Password')
    password2 = forms.CharField(label='Confirm password')
    agree_terms = forms.BooleanField(label='Terms and Conditions')
    agree_documents = forms.BooleanField(label='Document consent')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def clean_password(self):
        password = self.cleaned_data['password']
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') and cleaned.get('password2'):
            if cleaned['password'] != cleaned['password2']:
                raise ValidationError('The two passwords do not match.')
        return cleaned
