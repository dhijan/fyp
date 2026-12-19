from datetime import date
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from .models import Area, Category


def is_user(request):
    return request.user.is_authenticated


def is_admin(request):
    return request.session.get('demo_role') == 'admin'


def is_verified(request):
    return request.user.is_authenticated and request.user.id_status == 'approved'


def login_needed(request):
    messages.warning(request, 'Please log in to continue.')
    return redirect(reverse('login') + '?next=' + request.path)


def verification_needed(request):
    messages.warning(request, 'Your account must be approved by an administrator before you can do this.')
    return redirect('verification')


def admin_login_needed(request):
    messages.warning(request, 'Please log in to the admin panel.')
    return redirect('admin_login')


def check_dates(from_text, to_text, max_days=None):
    try:
        start = date.fromisoformat(from_text)
        end = date.fromisoformat(to_text)
    except ValueError:
        return 'Please choose both dates.'
    if start < date.today():
        return 'The start date cannot be in the past.'
    if end < start:
        return 'The end date cannot be before the start date.'
    if max_days and (end - start).days + 1 > max_days:
        return 'This item can be borrowed for up to ' + str(max_days) + ' days.'
    return ''


def get_area_names():
    names = []
    for area in Area.objects.filter(is_active=True):
        names.append(area.name)
    return names


def get_categories():
    return Category.objects.filter(is_active=True)


def get_areas():
    return Area.objects.filter(is_active=True)


def show_form_errors(request, form):
    for field_name in form.errors:
        for error in form.errors[field_name]:
            if field_name == '__all__':
                messages.error(request, error)
            else:
                messages.error(request, form[field_name].label + ': ' + error)
