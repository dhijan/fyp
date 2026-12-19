from django.contrib import admin
from .models import NeedRequest


class NeedRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'requester', 'area', 'status', 'to_date')
    list_filter = ('status', 'area')
    search_fields = ('title', 'requester__email')


admin.site.register(NeedRequest, NeedRequestAdmin)
