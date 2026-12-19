from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from core.notify import notify
from .models import Review, Report


class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewed', 'reviewer', 'rating', 'comment', 'created_at')
    list_filter = ('rating',)
    search_fields = ('comment', 'reviewer__full_name', 'reviewed__full_name')


class ReportAdmin(admin.ModelAdmin):
    list_display = ('target_name', 'kind', 'reason', 'reporter', 'status', 'created_at')
    list_filter = ('status', 'kind')
    search_fields = ('target_name', 'details', 'reporter__full_name')
    readonly_fields = ('reporter', 'kind', 'target_id', 'target_name', 'target_link', 'reason', 'details', 'created_at')
    fields = ('reporter', 'kind', 'target_name', 'target_link', 'reason', 'details', 'created_at', 'status', 'admin_note')

    def target_link(self, report):
        if report.kind == 'item':
            link = reverse('admin:items_item_change', args=[report.target_id])
        elif report.kind == 'user':
            link = reverse('admin:accounts_user_change', args=[report.target_id])
        elif report.kind == 'need':
            link = reverse('admin:needs_needrequest_change', args=[report.target_id])
        else:
            link = reverse('admin:borrowing_borrowrequest_change', args=[report.target_id])
        return format_html('<a href="{}">Open in admin</a>', link)

    def save_model(self, request, report, form, change):
        super().save_model(request, report, form, change)
        if change and 'status' in form.changed_data and report.status != 'Open':
            text = 'Your report about ' + report.target_name + ' was marked ' + report.status.lower() + '.'
            if report.admin_note:
                text = text + ' Note: ' + report.admin_note
            notify(report.reporter, text, reverse('my_reports'))


admin.site.register(Review, ReviewAdmin)
admin.site.register(Report, ReportAdmin)
