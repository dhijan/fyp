from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.templatetags.static import static


class Item(models.Model):
    CONDITION_CHOICES = [
        ('Like new', 'Like new'),
        ('Good', 'Good'),
        ('Fair', 'Fair'),
    ]
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Borrowed', 'Currently lent out'),
        ('Paused', 'Hidden from the public'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey('core.Category', on_delete=models.PROTECT)
    area = models.ForeignKey('core.Area', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    description = models.TextField()
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='Good')
    locality = models.CharField(max_length=80)
    max_days = models.PositiveIntegerField(default=7, validators=[MinValueValidator(1), MaxValueValidator(30)])
    pickup_notes = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Available')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def category_slug(self):
        return self.category.slug

    @property
    def city(self):
        return self.area.name

    @property
    def owner_name(self):
        return self.owner.full_name

    @property
    def pickup(self):
        if self.pickup_notes:
            return self.pickup_notes
        return 'Pickup from ' + self.locality + '. The exact time is agreed in messages.'

    @property
    def images(self):
        urls = []
        for photo in self.photos.all():
            urls.append(photo.image.url)
        if not urls:
            urls.append(static('images/no-photo.svg'))
        return urls

    @property
    def image(self):
        return self.images[0]


class ItemPhoto(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='items/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return 'Photo of ' + self.item.name


class Alert(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alerts')
    keyword = models.CharField(max_length=60)
    area = models.ForeignKey('core.Area', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.keyword
