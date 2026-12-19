from django.contrib import admin
from .models import Alert, Item, ItemPhoto


class ItemPhotoInline(admin.TabularInline):
    model = ItemPhoto
    extra = 1


class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'category', 'area', 'status', 'created_at')
    list_filter = ('status', 'category', 'area')
    search_fields = ('name', 'owner__email')
    inlines = [ItemPhotoInline]


admin.site.register(Item, ItemAdmin)


class AlertAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'user', 'area', 'created_at')


admin.site.register(Alert, AlertAdmin)
