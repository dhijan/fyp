from datetime import date
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from core.helpers import is_user, is_verified, login_needed, verification_needed, check_dates, get_area_names, get_areas, show_form_errors
from core.notify import notify
from .forms import NeedForm
from .models import NeedRequest


def i_need(request):
    keyword = request.GET.get('q', '').strip()
    area = request.GET.get('area', '')
    results = NeedRequest.objects.filter(status='Open', to_date__gte=date.today()).select_related('area', 'requester')
    if keyword:
        results = results.filter(title__icontains=keyword)
    if area:
        results = results.filter(area__name=area)
    context = {'needs': results, 'areas': get_area_names(), 'keyword': keyword, 'selected_area': area}
    return render(request, 'pages/needs/list.html', context)


def need_detail(request, need_id):
    need = get_object_or_404(NeedRequest.objects.select_related('area', 'requester'), id=need_id)
    context = {
        'need': need,
        'is_owner': request.user.is_authenticated and need.requester_id == request.user.id,
        'can_act': is_verified(request),
    }
    return render(request, 'pages/needs/detail.html', context)


def need_values(need):
    return {
        'title': need.title,
        'description': need.description,
        'area': str(need.area_id),
        'locality': need.locality,
        'from_date': need.from_date.isoformat(),
        'to_date': need.to_date.isoformat(),
    }


def need_create(request):
    if not is_user(request):
        return login_needed(request)
    if not is_verified(request):
        return verification_needed(request)
    if request.method == 'POST':
        form = NeedForm(request.POST)
        error = check_dates(request.POST.get('from_date', ''), request.POST.get('to_date', ''))
        if form.is_valid() and not error:
            need = form.save(commit=False)
            need.requester = request.user
            need.save()
            messages.success(request, 'Your I Need request was posted.')
            return redirect('my_needs')
        show_form_errors(request, form)
        if error:
            messages.error(request, error)
        return render(request, 'pages/needs/form.html', {'mode': 'create', 'values': request.POST, 'areas': get_areas()})
    return render(request, 'pages/needs/form.html', {'mode': 'create', 'values': {}, 'areas': get_areas()})


def need_edit(request, need_id):
    if not is_user(request):
        return login_needed(request)
    need = get_object_or_404(NeedRequest, id=need_id, requester=request.user)
    if need.status != 'Open':
        messages.error(request, 'Only open requests can be edited.')
        return redirect('my_needs')
    if request.method == 'POST':
        form = NeedForm(request.POST, instance=need)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your request was updated.')
            return redirect('my_needs')
        show_form_errors(request, form)
        return render(request, 'pages/needs/form.html', {'mode': 'edit', 'values': request.POST, 'areas': get_areas()})
    return render(request, 'pages/needs/form.html', {'mode': 'edit', 'values': need_values(need), 'areas': get_areas()})


def need_status(request, need_id):
    if not is_user(request):
        return login_needed(request)
    need = get_object_or_404(NeedRequest, id=need_id, requester=request.user)
    if request.method == 'POST' and need.status == 'Open':
        action = request.POST.get('action', '')
        if action == 'fulfilled':
            need.status = 'Fulfilled'
            need.save()
            messages.success(request, 'Marked as fulfilled. Thank you!')
        elif action == 'closed':
            need.status = 'Closed'
            need.save()
            messages.success(request, 'The request was closed.')
    return redirect('my_needs')


def need_offer(request, need_id):
    if not is_user(request):
        return login_needed(request)
    if not is_verified(request):
        return verification_needed(request)
    need = get_object_or_404(NeedRequest, id=need_id)
    if request.method != 'POST':
        return redirect('need_detail', need_id=need.id)
    text = request.POST.get('offer', '').strip()[:300]
    if need.requester_id == request.user.id:
        messages.error(request, 'This is your own request.')
    elif not need.is_open:
        messages.error(request, 'This request is no longer open.')
    elif text == '':
        messages.error(request, 'Please write a short message with your offer.')
    else:
        notify(need.requester, request.user.full_name + ' can help with "' + need.title + '": ' + text, '/i-need/' + str(need.id) + '/')
        messages.success(request, 'Your offer was sent to ' + need.requester.full_name + '.')
    return redirect('need_detail', need_id=need.id)


def my_needs(request):
    if not is_user(request):
        return login_needed(request)
    needs = NeedRequest.objects.filter(requester=request.user).select_related('area')
    return render(request, 'pages/needs/my_needs.html', {'needs': needs})
