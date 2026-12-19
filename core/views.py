from django.shortcuts import render, redirect
from django.contrib import messages
from . import sample_data
from .helpers import get_area_names, get_categories
from items.models import Item
from needs.models import NeedRequest
from datetime import date


def home(request):
    context = {
        'categories': get_categories(),
        'areas': get_area_names(),
        'recent_items': Item.objects.exclude(status='Paused').order_by('-id').prefetch_related('photos')[:8],
        'recent_requests': NeedRequest.objects.filter(status='Open', to_date__gte=date.today()).select_related('area')[:3],
    }
    return render(request, 'pages/home.html', context)


def about(request):
    return render(request, 'pages/about.html')


def safety(request):
    return render(request, 'pages/safety.html')


def terms(request):
    return render(request, 'pages/terms.html')


def damage_policy(request):
    return render(request, 'pages/damage_policy.html')


def not_found(request, exception=None):
    return render(request, '404.html', status=404)


def demo_action(request):
    if request.method == 'POST':
        text = request.POST.get('message', 'Done.')
        messages.success(request, text + ' (Demo only. Nothing was saved.)')
        next_page = request.POST.get('next', '/')
        if not next_page.startswith('/') or next_page.startswith('//'):
            next_page = '/'
        return redirect(next_page)
    return redirect('home')
