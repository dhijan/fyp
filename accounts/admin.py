from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.urls import reverse
from django.utils.html import format_html
from .models import User


class NewUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'full_name')


class EditUserForm(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'


class MyUserAdmin(UserAdmin):
    add_form = NewUserForm
    form = EditUserForm
    model = User

    list_display = ('email', 'full_name', 'area', 'id_status', 'is_staff')
    list_filter = ('id_status', 'is_staff', 'area')
    search_fields = ('email', 'full_name')
    ordering = ('email',)
    readonly_fields = ('citizenship_link', 'selfie_link')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal information', {'fields': ('full_name', 'phone', 'area')}),
        ('ID review', {'fields': ('id_status', 'id_review_note', 'citizenship_link', 'selfie_link')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email', 'full_name', 'password1', 'password2')}),
    )

    def citizenship_link(self, user):
        if user.pk and user.citizenship_photo:
            link = reverse('view_document', args=[user.pk, 'citizenship'])
            return format_html('<a href="{}" target="_blank">Open citizenship photo</a>', link)
        return 'No photo stored'

    def selfie_link(self, user):
        if user.pk and user.selfie_photo:
            link = reverse('view_document', args=[user.pk, 'selfie'])
            return format_html('<a href="{}" target="_blank">Open photograph</a>', link)
        return 'No photo stored'

    def save_model(self, request, user, form, change):
        decided = user.id_status in ['approved', 'rejected']
        if change and 'id_status' in form.changed_data and decided:
            user.citizenship_photo.delete(save=False)
            user.selfie_photo.delete(save=False)
        super().save_model(request, user, form, change)


admin.site.register(User, MyUserAdmin)
