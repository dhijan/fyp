from django import forms
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core import sample_data
from core.models import Area
from core.helpers import is_user, is_verified, login_needed, verification_needed, get_area_names, get_areas, get_categories, show_form_errors
from .forms import ItemForm
from .models import Alert, Item, ItemPhoto
from .recommendations import alert_matches, notify_alert_matches

MAX_PHOTOS = 5
MAX_PHOTO_SIZE = 5 * 1024 * 1024


def browse_items(request):
    keyword = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    area = request.GET.get('area', '')
    condition = request.GET.get('condition', '')
    sort = request.GET.get('sort', 'newest')

    results = Item.objects.exclude(status='Paused').filter(owner__is_active=True)
    if keyword:
        results = results.filter(name__icontains=keyword)
    if category:
        results = results.filter(category__slug=category)
    if area:
        results = results.filter(area__name=area)
    if condition:
        results = results.filter(condition=condition)

    if sort == 'name':
        results = results.order_by('name')
    elif sort == 'oldest':
        results = results.order_by('id')
    else:
        results = results.order_by('-id')
    results = results.select_related('category', 'area').prefetch_related('photos')

    paginator = Paginator(results, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    query_string = params.urlencode()
    if query_string:
        query_string = query_string + '&'

    context = {
        'items': page_obj,
        'page_obj': page_obj,
        'total_found': paginator.count,
        'query_string': query_string,
        'selected_sort': sort,
        'categories': get_categories(),
        'areas': get_area_names(),
        'conditions': sample_data.CONDITIONS,
        'keyword': keyword,
        'selected_category': category,
        'selected_area': area,
        'selected_condition': condition,
    }
    return render(request, 'pages/items/browse.html', context)


def item_detail(request, item_id):
    item = get_object_or_404(Item.objects.select_related('owner', 'category', 'area').prefetch_related('photos'), id=item_id)
    is_owner = request.user.is_authenticated and item.owner_id == request.user.id
    if item.status == 'Paused' and not is_owner:
        return render(request, '404.html', status=404)
    similar = Item.objects.exclude(status='Paused').exclude(id=item.id).filter(category=item.category)
    context = {
        'item': item,
        'owner': item.owner,
        'similar_items': similar.order_by('-id').prefetch_related('photos')[:4],
        'is_owner': is_owner,
        'can_act': is_verified(request),
    }
    return render(request, 'pages/items/detail.html', context)


def my_listings(request):
    if not is_user(request):
        return login_needed(request)
    items = Item.objects.filter(owner=request.user).select_related('category', 'area').order_by('-id')
    return render(request, 'pages/items/my_listings.html', {'items': items})


def check_photos(files):
    errors = []
    for photo in files:
        if photo.size > MAX_PHOTO_SIZE:
            errors.append(photo.name + ' is bigger than 5 MB.')
            continue
        try:
            forms.ImageField().clean(photo)
        except ValidationError:
            errors.append(photo.name + ' is not a valid image.')
    return errors


def form_context(mode, values, item=None):
    return {
        'mode': mode,
        'values': values,
        'item': item,
        'categories': get_categories(),
        'areas': get_areas(),
        'conditions': sample_data.CONDITIONS,
        'statuses': Item.STATUS_CHOICES,
        'photos': item.photos.all() if item else [],
    }


def item_values(item):
    return {
        'name': item.name,
        'category': str(item.category_id),
        'condition': item.condition,
        'description': item.description,
        'area': str(item.area_id),
        'locality': item.locality,
        'max_days': str(item.max_days),
        'pickup_notes': item.pickup_notes,
        'status': item.status,
    }


def item_create(request):
    if not is_user(request):
        return login_needed(request)
    if not is_verified(request):
        return verification_needed(request)
    if request.method == 'POST':
        form = ItemForm(request.POST)
        photos = request.FILES.getlist('photos')
        photo_errors = check_photos(photos)
        if len(photos) == 0:
            photo_errors.append('Please add at least one photo.')
        if len(photos) > MAX_PHOTOS:
            photo_errors.append('You can add up to ' + str(MAX_PHOTOS) + ' photos.')
        if form.is_valid() and not photo_errors:
            item = form.save(commit=False)
            item.owner = request.user
            item.save()
            for photo in photos:
                ItemPhoto.objects.create(item=item, image=photo)
            notify_alert_matches(item)
            messages.success(request, 'Your item was listed.')
            return redirect('my_listings')
        show_form_errors(request, form)
        for error in photo_errors:
            messages.error(request, 'Photos: ' + error)
        return render(request, 'pages/items/item_form.html', form_context('create', request.POST))
    return render(request, 'pages/items/item_form.html', form_context('create', {}))


def item_edit(request, item_id):
    if not is_user(request):
        return login_needed(request)
    item = get_object_or_404(Item, id=item_id, owner=request.user)
    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        new_photos = request.FILES.getlist('photos')
        remove_ids = []
        for photo_id in request.POST.getlist('remove_photos'):
            if photo_id.isdigit():
                remove_ids.append(int(photo_id))
        kept = item.photos.exclude(id__in=remove_ids).count()
        photo_errors = check_photos(new_photos)
        if kept + len(new_photos) == 0:
            photo_errors.append('An item needs at least one photo.')
        if kept + len(new_photos) > MAX_PHOTOS:
            photo_errors.append('You can have up to ' + str(MAX_PHOTOS) + ' photos.')
        if form.is_valid() and not photo_errors:
            form.save()
            for photo in item.photos.filter(id__in=remove_ids):
                photo.image.delete(save=False)
                photo.delete()
            for photo in new_photos:
                ItemPhoto.objects.create(item=item, image=photo)
            messages.success(request, 'Your listing was updated.')
            return redirect('my_listings')
        show_form_errors(request, form)
        for error in photo_errors:
            messages.error(request, 'Photos: ' + error)
        item = get_object_or_404(Item, id=item_id, owner=request.user)
        return render(request, 'pages/items/item_form.html', form_context('edit', request.POST, item))
    return render(request, 'pages/items/item_form.html', form_context('edit', item_values(item), item))


def item_toggle(request, item_id):
    if not is_user(request):
        return login_needed(request)
    item = get_object_or_404(Item, id=item_id, owner=request.user)
    if request.method == 'POST':
        if item.status == 'Paused':
            item.status = 'Available'
            messages.success(request, item.name + ' is visible again.')
        else:
            item.status = 'Paused'
            messages.success(request, item.name + ' is now hidden from the public.')
        item.save()
    return redirect('my_listings')


def item_delete(request, item_id):
    if not is_user(request):
        return login_needed(request)
    item = get_object_or_404(Item, id=item_id, owner=request.user)
    if request.method == 'POST':
        if item.requests.exists():
            messages.error(request, 'This item has borrowing history, so it cannot be deleted. Hide it instead.')
            return redirect('my_listings')
        name = item.name
        for photo in item.photos.all():
            photo.image.delete(save=False)
        item.delete()
        messages.success(request, name + ' was deleted.')
    return redirect('my_listings')


def item_alerts(request):
    if not is_user(request):
        return login_needed(request)
    if request.method == 'POST':
        keyword = request.POST.get('keyword', '').strip()[:60]
        area_id = request.POST.get('area', '')
        area = None
        if area_id.isdigit():
            area = Area.objects.filter(id=area_id, is_active=True).first()
        if keyword == '':
            messages.error(request, 'Please type the item you are looking for.')
        elif Alert.objects.filter(user=request.user).count() >= 10:
            messages.error(request, 'You can have up to 10 alerts. Please delete one first.')
        else:
            Alert.objects.create(user=request.user, keyword=keyword, area=area)
            messages.success(request, 'Alert created for "' + keyword + '". We will notify you when someone lists it.')
        return redirect('item_alerts')
    rows = []
    for alert in Alert.objects.filter(user=request.user).select_related('area'):
        rows.append({'alert': alert, 'matches': alert_matches(alert, request.user)})
    return render(request, 'pages/items/alerts.html', {'rows': rows, 'areas': get_areas()})


def alert_delete(request, alert_id):
    if not is_user(request):
        return login_needed(request)
    alert = get_object_or_404(Alert, id=alert_id, user=request.user)
    if request.method == 'POST':
        alert.delete()
        messages.success(request, 'Alert deleted.')
    return redirect('item_alerts')
