from django.conf import settings
from django.db import models


class Review(models.Model):
    borrow = models.ForeignKey('borrowing.BorrowRequest', on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_written')
    reviewed = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']
        constraints = [
            models.UniqueConstraint(fields=['borrow', 'reviewer'], name='one_review_per_member_per_borrow'),
        ]

    def __str__(self):
        return self.reviewer.full_name + ' about ' + self.reviewed.full_name + ' (' + str(self.rating) + ')'

    @property
    def stars(self):
        return '★' * self.rating + '☆' * (5 - self.rating)


class Report(models.Model):
    KIND_CHOICES = [
        ('item', 'Listing'),
        ('user', 'Member'),
        ('need', 'I Need request'),
        ('borrow', 'Borrowing / damage dispute'),
    ]
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Reviewed', 'Reviewed'),
        ('Dismissed', 'Dismissed'),
    ]

    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports_sent')
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    target_id = models.PositiveIntegerField()
    target_name = models.CharField(max_length=200)
    reason = models.CharField(max_length=100)
    details = models.TextField(max_length=1000)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Open')
    admin_note = models.TextField(blank=True, help_text='Shown to the member who sent the report.')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.get_kind_display() + ': ' + self.target_name
