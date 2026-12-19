from datetime import date
from django.conf import settings
from django.db import models
from django.utils.timesince import timesince


class NeedRequest(models.Model):
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Fulfilled', 'Fulfilled'),
        ('Closed', 'Closed'),
    ]

    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='needs')
    title = models.CharField(max_length=120)
    description = models.TextField()
    area = models.ForeignKey('core.Area', on_delete=models.PROTECT)
    locality = models.CharField(max_length=80)
    from_date = models.DateField()
    to_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Open')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        return self.status == 'Open' and self.to_date >= date.today()

    @property
    def period(self):
        start = self.from_date.strftime('%d %b')
        end = self.to_date.strftime('%d %b')
        if start == end:
            return start
        return start + ' to ' + end

    @property
    def posted(self):
        text = timesince(self.created_at).split(',')[0]
        if text.startswith('0 '):
            return 'Just now'
        return text + ' ago'

    @property
    def posted_by(self):
        return self.requester.full_name

    @property
    def posted_by_id(self):
        return self.requester_id
