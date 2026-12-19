import io
from datetime import date, timedelta
from django.core.files.base import ContentFile
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont
from accounts.models import User
from borrowing.models import BorrowRequest, Message
from core.models import Area, Category
from feedback.models import Review
from items.models import Alert, Item, ItemPhoto
from needs.models import NeedRequest

DEMO_EMAIL = 'demo.lender@example.com'
DEMO_PASSWORD = 'DemoPass123!'
NEIGHBOUR_EMAIL = 'demo.neighbour@example.com'

DEMO_ITEMS = [
    ('Claw hammer', 'tools-repairs', 'Good', 'Kathmandu', 'Baneshwor'),
    ('Screwdriver set', 'tools-repairs', 'Like new', 'Kathmandu', 'Koteshwor'),
    ('Aluminium ladder', 'outdoor-utility', 'Good', 'Lalitpur', 'Jawalakhel'),
    ('Mop and bucket', 'cleaning-maintenance', 'Good', 'Kathmandu', 'Chabahil'),
    ('Watering can', 'gardening', 'Like new', 'Lalitpur', 'Kupondole'),
    ('Garden spade', 'gardening', 'Fair', 'Bhaktapur', 'Thimi'),
    ('Pressure cooker', 'household-items', 'Good', 'Lalitpur', 'Patan'),
    ('Bicycle pump', 'outdoor-utility', 'Good', 'Kathmandu', 'Thamel'),
]

DEMO_NEEDS = [
    ('Need a ladder for two days', 'I want to clean the high windows at home. A ladder of about 6 feet is enough.', 'Kathmandu', 'Koteshwor', 3, 5),
    ('Looking for a drill to hang shelves', 'I only need a drill for one afternoon to hang two shelves.', 'Lalitpur', 'Pulchowk', 5, 6),
    ('Folding chairs for a family puja', 'We need around 10 folding chairs for one day.', 'Bhaktapur', 'Thimi', 10, 10),
]


def get_picture(name):
    path = settings.BASE_DIR / 'static' / 'images' / 'items' / (slugify(name) + '.jpg')
    if path.exists():
        return ContentFile(path.read_bytes())
    return make_picture(name)


def make_picture(text):
    image = Image.new('RGB', (1000, 800), '#E6EFE7')
    draw = ImageDraw.Draw(image)
    try:
        big_font = ImageFont.load_default(size=72)
        small_font = ImageFont.load_default(size=36)
    except TypeError:
        big_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    draw.text((60, 330), text, fill='#245C45', font=big_font)
    draw.text((60, 440), 'Sample photo', fill='#55645a', font=small_font)
    buffer = io.BytesIO()
    image.save(buffer, 'JPEG', quality=85)
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = 'Adds two demo members, demo items with sample photos, and demo I Need requests'

    def handle(self, *args, **options):
        if not Area.objects.exists() or not Category.objects.exists():
            raise CommandError('Run "python manage.py seed_data" first.')

        owner = User.objects.filter(email=DEMO_EMAIL).first()
        if owner is None:
            owner = User.objects.create_user(
                email=DEMO_EMAIL,
                password=DEMO_PASSWORD,
                full_name='Demo Lender',
                phone='9800000000',
                area=Area.objects.get(name='Kathmandu'),
                id_status='approved',
            )

        for name, slug, condition, area_name, locality in DEMO_ITEMS:
            if Item.objects.filter(owner=owner, name=name).exists():
                continue
            item = Item.objects.create(
                owner=owner,
                category=Category.objects.get(slug=slug),
                area=Area.objects.get(name=area_name),
                name=name,
                description='A ' + condition.lower() + ' ' + name.lower() + ' that you can borrow for free. Please return it clean and on time.',
                condition=condition,
                locality=locality,
            )
            photo = ItemPhoto(item=item)
            photo.image.save(slug + '-' + str(item.id) + '.jpg', get_picture(name))

        neighbour = User.objects.filter(email=NEIGHBOUR_EMAIL).first()
        if neighbour is None:
            neighbour = User.objects.create_user(
                email=NEIGHBOUR_EMAIL,
                password=DEMO_PASSWORD,
                full_name='Demo Neighbour',
                phone='9800000001',
                area=Area.objects.get(name='Lalitpur'),
                id_status='approved',
            )

        for title, description, area_name, locality, start_in, end_in in DEMO_NEEDS:
            if NeedRequest.objects.filter(requester=neighbour, title=title).exists():
                continue
            NeedRequest.objects.create(
                requester=neighbour,
                title=title,
                description=description,
                area=Area.objects.get(name=area_name),
                locality=locality,
                from_date=date.today() + timedelta(days=start_in),
                to_date=date.today() + timedelta(days=end_in),
            )

        self.add_finished_loan(owner, neighbour)
        self.add_pending_request(owner, neighbour)
        if not Alert.objects.filter(user=neighbour, keyword='ladder').exists():
            Alert.objects.create(user=neighbour, keyword='ladder')

        self.stdout.write(self.style.SUCCESS('Demo data is ready.'))
        self.stdout.write('Demo lender:    ' + DEMO_EMAIL + '  password: ' + DEMO_PASSWORD)
        self.stdout.write('Demo neighbour: ' + NEIGHBOUR_EMAIL + '  password: ' + DEMO_PASSWORD)

    def add_finished_loan(self, owner, neighbour):
        item = Item.objects.get(owner=owner, name='Claw hammer')
        if BorrowRequest.objects.filter(item=item, borrower=neighbour, status='Returned').exists():
            return
        now = timezone.now()
        borrow = BorrowRequest.objects.create(
            item=item,
            borrower=neighbour,
            from_date=date.today() - timedelta(days=12),
            to_date=date.today() - timedelta(days=9),
            message='I need it to put up some picture frames.',
            status='Returned',
            owner_signed_at=now - timedelta(days=13),
            borrower_signed_at=now - timedelta(days=13),
            handover_condition='Good',
            handover_note='Small scratch on the handle.',
            handed_over_at=now - timedelta(days=12),
            return_condition='Good',
            return_note='Returned clean and on time.',
            returned_at=now - timedelta(days=9),
        )
        BorrowRequest.objects.filter(id=borrow.id).update(created_at=now - timedelta(days=14))
        chat = [
            (neighbour, 'Hello! Can I collect the hammer tomorrow morning?', 13),
            (owner, 'Yes, 9 AM at Baneshwor chowk works for me.', 13),
            (neighbour, 'Thank you, see you there.', 13),
        ]
        for sender, text, days_ago in chat:
            message = Message.objects.create(borrow=borrow, sender=sender, text=text)
            Message.objects.filter(id=message.id).update(created_at=now - timedelta(days=days_ago))

        reviews = [
            (neighbour, owner, 'The hammer was exactly as described and the pickup was easy.'),
            (owner, neighbour, 'Returned on time and in the same condition. Thank you!'),
        ]
        for reviewer, reviewed, comment in reviews:
            review = Review.objects.create(borrow=borrow, reviewer=reviewer, reviewed=reviewed, rating=5, comment=comment)
            Review.objects.filter(id=review.id).update(created_at=now - timedelta(days=8))

    def add_pending_request(self, owner, neighbour):
        item = Item.objects.get(owner=owner, name='Screwdriver set')
        if BorrowRequest.objects.filter(item=item, borrower=neighbour).exists():
            return
        borrow = BorrowRequest.objects.create(
            item=item,
            borrower=neighbour,
            from_date=date.today() + timedelta(days=2),
            to_date=date.today() + timedelta(days=4),
            message='I want to fix a loose cupboard door.',
        )
        Message.objects.create(borrow=borrow, sender=neighbour, text='Hi, I sent a request for the screwdriver set. I can pick it up any evening.')
