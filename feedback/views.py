from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from core.helpers import is_user, login_needed
from core.notify import notify
from accounts.models import User
from borrowing.models import BorrowRequest
from items.models import Item
from needs.models import NeedRequest
from .models import Review, Report

REASONS = [
    'Description does not match the item',
    'Inappropriate content',
    'Suspicious or unsafe behaviour',
    'Did not return an item',
    'Item was damaged or lost',
    'Other',
]


def get_review_context(member):
    reviews = list(Review.objects.filter(reviewed=member).select_related('reviewer', 'borrow__item'))
    total = 0
    for review in reviews:
        total = total + review.rating
    average = 0
    if reviews:
        average = round(total / len(reviews), 1)
    full_stars = round(average)
    return {
        'reviews': reviews,
        'rating_average': average,
        'rating_stars': '★' * full_stars + '☆' * (5 - full_stars),
    }


def review_form(request, request_id):
    if not is_user(request):
        return login_needed(request)
    borrow = get_object_or_404(BorrowRequest.objects.select_related('item', 'item__owner', 'borrower'), id=request_id, status='Returned')
    if request.user.id == borrow.borrower_id:
        other = borrow.item.owner
    elif request.user.id == borrow.item.owner_id:
        other = borrow.borrower
    else:
        raise Http404

    if Review.objects.filter(borrow=borrow, reviewer=request.user).exists():
        messages.info(request, 'You have already reviewed this borrowing.')
        return redirect('request_detail', request_id=borrow.id)

    if request.method == 'POST':
        rating = request.POST.get('rating', '')
        comment = request.POST.get('comment', '').strip()
        if rating not in ['1', '2', '3', '4', '5']:
            messages.error(request, 'Please choose a rating from 1 to 5.')
        elif comment == '':
            messages.error(request, 'Please write a short comment.')
        elif len(comment) > 500:
            messages.error(request, 'The comment can be at most 500 characters.')
        else:
            Review.objects.create(borrow=borrow, reviewer=request.user, reviewed=other, rating=int(rating), comment=comment)
            notify(other, request.user.full_name + ' left you a review for ' + borrow.item.name + '.', reverse('profile'))
            messages.success(request, 'Thank you. Your review is now shown on ' + other.full_name + "'s profile.")
            return redirect('request_detail', request_id=borrow.id)

    details = {'id': borrow.id, 'item_name': borrow.item.name, 'other_name': other.full_name}
    return render(request, 'pages/feedback/review_form.html', {'borrow': details})


def find_report_target(request, kind, target_id):
    if kind == 'item':
        row = Item.objects.filter(id=target_id).first()
        if row:
            return row.name
    elif kind == 'user':
        row = User.objects.filter(id=target_id, is_active=True).first()
        if row and row.id != request.user.id:
            return row.full_name
    elif kind == 'need':
        row = NeedRequest.objects.filter(id=target_id).first()
        if row:
            return row.title
    elif kind == 'borrow':
        row = BorrowRequest.objects.filter(id=target_id).select_related('item', 'borrower', 'item__owner').first()
        if row and request.user.id in [row.borrower_id, row.item.owner_id]:
            return row.item.name + ' loan: ' + row.item.owner.full_name + ' and ' + row.borrower.full_name
    return ''


def report_form(request, kind, target_id):
    if not is_user(request):
        return login_needed(request)
    target_name = find_report_target(request, kind, target_id)
    if target_name == '':
        raise Http404

    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        details = request.POST.get('details', '').strip()
        already = Report.objects.filter(reporter=request.user, kind=kind, target_id=target_id, status='Open').exists()
        if already:
            messages.info(request, 'You already have an open report about this. An administrator will look at it.')
            return redirect('my_reports')
        if reason not in REASONS:
            messages.error(request, 'Please choose a reason.')
        elif details == '':
            messages.error(request, 'Please describe what happened.')
        elif len(details) > 1000:
            messages.error(request, 'The details can be at most 1000 characters.')
        else:
            report = Report.objects.create(
                reporter=request.user,
                kind=kind,
                target_id=target_id,
                target_name=target_name[:200],
                reason=reason,
                details=details,
            )
            admin_link = reverse('admin:feedback_report_change', args=[report.id])
            for staff in User.objects.filter(is_staff=True, is_active=True):
                notify(staff, 'New report about ' + report.target_name + '.', admin_link)
            messages.success(request, 'Your report was sent to the administrators.')
            return redirect('my_reports')

    context = {'kind': kind, 'target_name': target_name, 'reasons': REASONS}
    return render(request, 'pages/feedback/report_form.html', context)


def my_reports(request):
    if not is_user(request):
        return login_needed(request)
    reports = Report.objects.filter(reporter=request.user)
    return render(request, 'pages/feedback/my_reports.html', {'reports': reports})
