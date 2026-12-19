from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils import timezone


def get_private_storage():
    return FileSystemStorage(location=settings.PRIVATE_UPLOAD_ROOT)


class UserManager(BaseUserManager):
    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('id_status', 'approved')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ID_STATUS_CHOICES = [
        ('pending', 'Pending review'),
        ('approved', 'Approved'),
        ('rejected', 'Not approved'),
    ]

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    area = models.ForeignKey('core.Area', on_delete=models.SET_NULL, null=True, blank=True)
    photo = models.ImageField(upload_to='profiles/', blank=True)
    bio = models.CharField(max_length=300, blank=True)
    id_status = models.CharField(max_length=10, choices=ID_STATUS_CHOICES, default='pending')
    id_review_note = models.CharField(max_length=200, blank=True)
    citizenship_photo = models.ImageField(upload_to='citizenship/', storage=get_private_storage, blank=True)
    selfie_photo = models.ImageField(upload_to='selfie/', storage=get_private_storage, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email
