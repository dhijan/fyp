from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from core.helpers import is_user, is_verified, login_needed, verification_needed, check_dates
from core.notify import notify
from items.models import Item
from .models import BorrowRequest, Message

ACTIVE_STATUSES = ['Pending', 'Approved', 'Handed over']


def agreement_state(borrow, user):
    if borrow.status in ['Pending', 'Rejected', 'Cancelled']:
        return 'not_ready'
    owner_signed = borrow.owner_signed_at is not None
    borrower_signed = borrow.borrower_signed_at is not None
    if owner_signed and borrower_signed:
        return 'signed'
    if user.id == borrow.borrower_id:
        if borrower_signed:
            return 'waiting_other'
        return 'waiting_you'
    if owner_signed:
        return 'waiting_other'
    return 'waiting_you'


def describe(borrow, user):
    is_owner = borrow.item.owner_id == user.id
    if is_owner:
        other = borrow.borrower
    else:
        other = borrow.item.owner
    return {
        'id': borrow.id,
        'direction': 'received' if is_owner else 'sent',
        'item_id': borrow.item_id,
        'item_name': borrow.item.name,
        'other_id': other.id,
        'other_name': other.full_name,
        'dates': borrow.dates,
        'message': borrow.message,
        'status': borrow.status,
        'status_label': borrow.status,
        'step': borrow.step,
        'agreement': agreement_state(borrow, user),
    }


def get_my_request(request, request_id):
    borrow = get_object_or_404(BorrowRequest.objects.select_related('item', 'item__owner', 'borrower'), id=request_id)
    if request.user.id != borrow.borrower_id and request.user.id != borrow.item.owner_id:
        raise Http404
    return borrow


def has_overlap(borrow):
    others = BorrowRequest.objects.filter(item=borrow.item, status__in=['Approved', 'Handed over']).exclude(id=borrow.id)
    return others.filter(from_date__lte=borrow.to_date, to_date__gte=borrow.from_date).exists()


def requests_received(request):
    if not is_user(request):
        return login_needed(request)
    rows = []
    for borrow in BorrowRequest.objects.filter(item__owner=request.user).select_related('item', 'item__owner', 'borrower'):
        rows.append(describe(borrow, request.user))
    return render(request, 'pages/borrowing/received.html', {'requests': rows})


def requests_sent(request):
    if not is_user(request):
        return login_needed(request)
    rows = []
    for borrow in BorrowRequest.objects.filter(borrower=request.user).select_related('item', 'item__owner', 'borrower'):
        rows.append(describe(borrow, request.user))
    return render(request, 'pages/borrowing/sent.html', {'requests': rows})


def request_detail(request, request_id):
    if not is_user(request):
        return login_needed(request)
    borrow = get_my_request(request, request_id)
    context = {
        'borrow': describe(borrow, request.user),
        'record': borrow,
        'steps': ['Requested', 'Approved', 'Handed over', 'Returned'],
        'my_review': borrow.reviews.filter(reviewer=request.user).first(),
    }
    return render(request, 'pages/borrowing/detail.html', context)


def send_borrow_request(request, item_id):
    if not is_user(request):
        return login_needed(request)
    if not is_verified(request):
        return verification_needed(request)
    item = get_object_or_404(Item, id=item_id)
    if request.method != 'POST':
        return redirect('item_detail', item_id=item_id)

    error = ''
    if item.owner_id == request.user.id:
        error = 'You cannot borrow your own item.'
    elif item.status != 'Available':
        error = 'This item is not available right now.'
    else:
        error = check_dates(request.POST.get('from_date', ''), request.POST.get('to_date', ''), item.max_days)
    if not error:
        already = BorrowRequest.objects.filter(item=item, borrower=request.user, status__in=ACTIVE_STATUSES).exists()
        if already:
            error = 'You already have an open request for this item.'
    if error:
        messages.error(request, error)
        return redirect('item_detail', item_id=item_id)

    borrow = BorrowRequest.objects.create(
        item=item,
        borrower=request.user,
        from_date=request.POST['from_date'],
        to_date=request.POST['to_date'],
        message=request.POST.get('note', '').strip()[:500],
    )
    notify(item.owner, request.user.full_name + ' asked to borrow your ' + item.name + '.', reverse('request_detail', args=[borrow.id]))
    messages.success(request, 'Your request was sent to ' + item.owner.full_name + '.')
    return redirect('request_detail', request_id=borrow.id)


def request_action(request, request_id):
    if not is_user(request):
        return login_needed(request)
    borrow = get_my_request(request, request_id)
    if request.method != 'POST':
        return redirect('request_detail', request_id=borrow.id)

    action = request.POST.get('action', '')
    is_owner = borrow.item.owner_id == request.user.id
    is_borrower = borrow.borrower_id == request.user.id
    item = borrow.item
    link = reverse('request_detail', args=[borrow.id])
    now = timezone.now()
    both_signed = borrow.owner_signed_at is not None and borrow.borrower_signed_at is not None

    if action == 'approve' and is_owner and borrow.status == 'Pending':
        if has_overlap(borrow):
            messages.error(request, 'These dates overlap with another approved request for this item.')
        else:
            borrow.status = 'Approved'
            borrow.owner_signed_at = now
            borrow.save()
            notify(borrow.borrower, 'Your request for ' + item.name + ' was approved. Please read and sign the agreement.', link)
            messages.success(request, 'Request approved. The borrower will now sign the agreement.')

    elif action == 'reject' and is_owner and borrow.status == 'Pending':
        borrow.status = 'Rejected'
        borrow.save()
        notify(borrow.borrower, 'Your request for ' + item.name + ' was not accepted.', link)
        messages.success(request, 'Request rejected.')

    elif action == 'cancel' and is_borrower and borrow.status in ['Pending', 'Approved']:
        borrow.status = 'Cancelled'
        borrow.save()
        notify(item.owner, request.user.full_name + ' cancelled the request for ' + item.name + '.', link)
        messages.success(request, 'Request cancelled.')

    elif action == 'sign' and is_borrower and borrow.status == 'Approved' and borrow.borrower_signed_at is None:
        borrow.borrower_signed_at = now
        borrow.save()
        notify(item.owner, request.user.full_name + ' signed the agreement for ' + item.name + '. You can now record the handover.', link)
        messages.success(request, 'You signed the agreement.')

    elif action == 'handover' and is_owner and borrow.status == 'Approved' and both_signed:
        condition = request.POST.get('condition', '')
        if condition not in ['Like new', 'Good', 'Fair']:
            messages.error(request, 'Please choose the condition.')
        else:
            borrow.handover_condition = condition
            borrow.handover_note = request.POST.get('note', '').strip()[:200]
            borrow.handed_over_at = now
            borrow.status = 'Handed over'
            borrow.save()
            item.status = 'Borrowed'
            item.save()
            notify(borrow.borrower, item.name + ' was handed over to you. Please return it on time.', link)
            messages.success(request, 'Handover recorded. The item is now marked as lent out.')

    elif action == 'return' and is_owner and borrow.status == 'Handed over':
        condition = request.POST.get('condition', '')
        if condition not in ['Like new', 'Good', 'Fair', 'Damaged']:
            messages.error(request, 'Please choose the condition.')
        else:
            borrow.return_condition = condition
            borrow.return_note = request.POST.get('note', '').strip()[:200]
            borrow.returned_at = now
            borrow.status = 'Returned'
            borrow.save()
            if item.status == 'Borrowed':
                item.status = 'Available'
                item.save()
            if condition == 'Damaged':
                notify(borrow.borrower, 'The return of ' + item.name + ' was recorded as damaged. Please read the damage policy.', link)
            else:
                notify(borrow.borrower, 'The return of ' + item.name + ' was recorded. Thank you!', link)
            messages.success(request, 'Return recorded. The item is available again.')

    else:
        messages.error(request, 'That action is not possible right now.')

    return redirect('request_detail', request_id=borrow.id)


def agreement(request, request_id):
    if not is_user(request):
        return login_needed(request)
    borrow = get_my_request(request, request_id)
    context = {
        'borrow': describe(borrow, request.user),
        'item': borrow.item,
        'state': agreement_state(borrow, request.user),
        'owner_name': borrow.item.owner.full_name,
        'borrower_name': borrow.borrower.full_name,
        'owner_signed': borrow.owner_signed_at is not None,
        'borrower_signed': borrow.borrower_signed_at is not None,
    }
    return render(request, 'pages/borrowing/agreement.html', context)


def inbox(request):
    if not is_user(request):
        return login_needed(request)
    my_requests = BorrowRequest.objects.filter(
        Q(borrower=request.user) | Q(item__owner=request.user)
    ).select_related('item', 'item__owner', 'borrower')

    conversations = []
    for borrow in my_requests:
        row = describe(borrow, request.user)
        row['last'] = borrow.chat_messages.last()
        conversations.append(row)

    chat = None
    chat_messages = []
    chat_id = request.GET.get('chat', '')
    for row in conversations:
        if str(row['id']) == chat_id:
            chat = row
    if chat is None and conversations:
        chat = conversations[0]
    if chat is not None:
        borrow = my_requests.get(id=chat['id'])
        chat['open'] = borrow.chat_open
        chat_messages = borrow.chat_messages.select_related('sender')

    context = {
        'conversations': conversations,
        'chat': chat,
        'chat_messages': chat_messages,
    }
    return render(request, 'pages/borrowing/inbox.html', context)


def send_message(request, request_id):
    if not is_user(request):
        return login_needed(request)
    borrow = get_my_request(request, request_id)
    inbox_link = reverse('inbox') + '?chat=' + str(borrow.id)
    if request.method != 'POST':
        return redirect(inbox_link)

    text = request.POST.get('text', '').strip()
    if not borrow.chat_open:
        messages.error(request, 'This conversation is closed because the request is ' + borrow.status.lower() + '.')
    elif text == '':
        messages.error(request, 'Please write a message.')
    elif len(text) > 1000:
        messages.error(request, 'Messages can be at most 1000 characters.')
    else:
        Message.objects.create(borrow=borrow, sender=request.user, text=text)
        if request.user.id == borrow.borrower_id:
            receiver = borrow.item.owner
        else:
            receiver = borrow.borrower
        notify(receiver, 'New message from ' + request.user.full_name + ' about ' + borrow.item.name + '.', inbox_link)
    return redirect(inbox_link)
