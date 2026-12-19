from .models import Notification


def notify(user, text, link=''):
    Notification.objects.create(user=user, text=text[:255], link=link)
