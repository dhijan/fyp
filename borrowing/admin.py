from django.contrib import admin
from .models import BorrowRequest, Message


class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ('item', 'borrower', 'from_date', 'to_date', 'status')
    list_filter = ('status',)


class MessageAdmin(admin.ModelAdmin):
    list_display = ('borrow', 'sender', 'text', 'created_at')
    search_fields = ('text',)


admin.site.register(BorrowRequest, BorrowRequestAdmin)
admin.site.register(Message, MessageAdmin)
