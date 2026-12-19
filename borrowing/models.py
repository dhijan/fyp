from django.conf import settings
from django.db import models


class BorrowRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Handed over', 'Handed over'),
        ('Returned', 'Returned'),
        ('Rejected', 'Rejected'),
        ('Cancelled', 'Cancelled'),
    ]

    item = models.ForeignKey('items.Item', on_delete=models.PROTECT, related_name='requests')
    borrower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrow_requests')
    from_date = models.DateField()
    to_date = models.DateField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='Pending')

    owner_signed_at = models.DateTimeField(null=True, blank=True)
    borrower_signed_at = models.DateTimeField(null=True, blank=True)

    handover_condition = models.CharField(max_length=10, blank=True)
    handover_note = models.CharField(max_length=200, blank=True)
    handed_over_at = models.DateTimeField(null=True, blank=True)

    return_condition = models.CharField(max_length=10, blank=True)
    return_note = models.CharField(max_length=200, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.item.name + ' for ' + self.borrower.full_name

    @property
    def owner(self):
        return self.item.owner

    @property
    def dates(self):
        start = self.from_date.strftime('%d %b')
        end = self.to_date.strftime('%d %b')
        if start == end:
            return start
        return start + ' to ' + end

    @property
    def step(self):
        steps = {'Pending': 1, 'Approved': 2, 'Handed over': 3, 'Returned': 4}
        return steps.get(self.status, 0)

    @property
    def chat_open(self):
        return self.status in ['Pending', 'Approved', 'Handed over']


class Message(models.Model):
    borrow = models.ForeignKey(BorrowRequest, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.sender.full_name + ': ' + self.text[:40]
