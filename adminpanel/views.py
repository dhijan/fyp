from django.shortcuts import render, redirect
from django.contrib import messages
from core import sample_data
from core.helpers import is_admin, admin_login_needed, get_area_names
from core.models import Category
from accounts.models import User
from items.models import Item
from needs.models import NeedRequest


def admin_login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        if email == '' or password == '':
            messages.error(request, 'Please enter your admin email and password.')
            return render(request, 'admin_panel/admin_login.html')
        request.session['demo_role'] = 'admin'
        request.session['demo_name'] = 'Demo Admin'
        return redirect('admin_dashboard')
    return render(request, 'admin_panel/admin_login.html')


def admin_dashboard(request):
    if not is_admin(request):
        return admin_login_needed(request)
    open_reports = []
    for report in sample_data.REPORTS:
        if report['status'] == 'Open':
            open_reports.append(report)
    context = {
        'user_count': User.objects.count(),
        'item_count': Item.objects.count(),
        'need_count': NeedRequest.objects.filter(status='Open').count(),
        'open_report_count': len(open_reports),
        'pending_verifications': User.objects.filter(id_status='pending', is_staff=False),
        'open_reports': open_reports,
        'recent_users': User.objects.order_by('-date_joined')[:3],
    }
    return render(request, 'admin_panel/dashboard.html', context)


def admin_users(request):
    if not is_admin(request):
        return admin_login_needed(request)
    rows = []
    for user in User.objects.order_by('-date_joined'):
        rows.append({
            'name': user.full_name,
            'email': user.email,
            'area': user.area.name if user.area else '',
            'joined': user.date_joined.strftime('%B %Y'),
            'id_status': user.get_id_status_display(),
            'listing_count': Item.objects.filter(owner=user).count(),
            'status': 'Active' if user.is_active else 'Suspended',
        })
    return render(request, 'admin_panel/users.html', {'users': rows})


def admin_listings(request):
    if not is_admin(request):
        return admin_login_needed(request)
    items = Item.objects.select_related('owner', 'category', 'area').order_by('-id')
    return render(request, 'admin_panel/listings.html', {'items': items})


def admin_needs(request):
    if not is_admin(request):
        return admin_login_needed(request)
    return render(request, 'admin_panel/needs.html', {'needs': NeedRequest.objects.select_related('area', 'requester')})


def admin_categories(request):
    if not is_admin(request):
        return admin_login_needed(request)
    rows = []
    for category in Category.objects.all():
        rows.append({
            'name': category.name,
            'icon': category.icon,
            'is_active': category.is_active,
            'item_count': Item.objects.filter(category=category).count(),
        })
    return render(request, 'admin_panel/categories.html', {'categories': rows, 'areas': get_area_names()})


def admin_reports(request):
    if not is_admin(request):
        return admin_login_needed(request)
    return render(request, 'admin_panel/reports.html', {'reports': sample_data.REPORTS})


def admin_report_detail(request, report_id):
    if not is_admin(request):
        return admin_login_needed(request)
    report = sample_data.find_by_id(sample_data.REPORTS, report_id)
    if report is None:
        return redirect('admin_reports')
    return render(request, 'admin_panel/report_detail.html', {'report': report})


def admin_verifications(request):
    if not is_admin(request):
        return admin_login_needed(request)
    return render(request, 'admin_panel/verifications.html', {'verifications': sample_data.VERIFICATIONS})


def admin_verification_detail(request, verification_id):
    if not is_admin(request):
        return admin_login_needed(request)
    verification = sample_data.find_by_id(sample_data.VERIFICATIONS, verification_id)
    if verification is None:
        return redirect('admin_verifications')
    return render(request, 'admin_panel/verification_detail.html', {'verification': verification})
