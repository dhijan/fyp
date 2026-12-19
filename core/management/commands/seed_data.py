from django.core.management.base import BaseCommand
from core.models import Area, Category

AREAS = ['Kathmandu', 'Lalitpur', 'Bhaktapur']

CATEGORIES = [
    ('Tools & Repairs', 'tools-repairs', 'bi-tools'),
    ('Household Items', 'household-items', 'bi-house-door'),
    ('Cleaning & Maintenance', 'cleaning-maintenance', 'bi-droplet'),
    ('Gardening', 'gardening', 'bi-tree'),
    ('Outdoor & Utility', 'outdoor-utility', 'bi-compass'),
    ('Other Everyday Items', 'other-everyday-items', 'bi-box-seam'),
]


class Command(BaseCommand):
    help = 'Adds the starting areas and categories'

    def handle(self, *args, **options):
        for name in AREAS:
            Area.objects.get_or_create(name=name)
        for name, slug, icon in CATEGORIES:
            Category.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon})
        self.stdout.write(self.style.SUCCESS('Areas and categories are ready.'))
