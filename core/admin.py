from django.contrib import admin
from .models import Area, Category, Notification

admin.site.site_header = 'Sajha Share administration'
admin.site.site_title = 'Sajha Share admin'
admin.site.index_title = 'Members, listings, borrowing and reports'


class AreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'is_active')
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}



class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'text', 'is_read', 'created_at')
    list_filter = ('is_read',)


admin.site.register(Notification, NotificationAdmin)
admin.site.register(Area, AreaAdmin)
admin.site.register(Category, CategoryAdmin)
