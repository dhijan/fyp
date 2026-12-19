from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from core.helpers import is_user, login_needed, get_areas, show_form_errors
from core.models import Area
from borrowing.models import BorrowRequest
from feedback.views import get_review_context
from items.models import Item
from items.recommendations import get_recommendations
from items.views import check_photos
from .forms import DocumentsForm, RegisterForm
from .models import User


def login_page(request):
    next_page = request.GET.get('next', '')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        next_page = request.POST.get('next', '')
        user = authenticate(request, username=email, password=password)
        if user is None:
            messages.error(request, 'Wrong email or password.')
            return render(request, 'pages/accounts/login.html', {'next': next_page, 'email': email})
        login(request, user)
        messages.success(request, 'Welcome back, ' + user.full_name + '.')
        if next_page.startswith('/') and not next_page.startswith('//'):
            return redirect(next_page)
        return redirect('dashboard')
    return render(request, 'pages/accounts/login.html', {'next': next_page})


def register_page(request):
    context = {'areas': get_areas(), 'values': {}}
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if not form.is_valid():
            show_form_errors(request, form)
            context['values'] = request.POST
            return render(request, 'pages/accounts/register.html', context)
        data = form.cleaned_data
        user = User.objects.create_user(
            email=data['email'],
            password=data['password'],
            full_name=data['full_name'],
            phone=data['phone'],
            area=data['area'],
            citizenship_photo=data['citizenship'],
            selfie_photo=data['selfie'],
        )
        login(request, user)
        messages.success(request, 'Your account was created. An administrator will now review your documents.')
        return redirect('verification')
    return render(request, 'pages/accounts/register.html', context)


def logout_page(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been logged out.')
    return redirect('home')


def dashboard(request):
    if not is_user(request):
        return login_needed(request)
    me = request.user
    waiting = BorrowRequest.objects.filter(item__owner=me, status='Pending').count()
    active = BorrowRequest.objects.filter(borrower=me).exclude(status__in=['Returned', 'Rejected', 'Cancelled']).count()
    context = {
        'listing_count': Item.objects.filter(owner=me).count(),
        'received_count': waiting,
        'sent_count': active,
        'unread_count': me.notifications.filter(is_read=False).count(),
        'recommendations': get_recommendations(me),
        'notifications': me.notifications.all()[:4],
    }
    return render(request, 'pages/accounts/dashboard.html', context)


def profile(request):
    if not is_user(request):
        return login_needed(request)
    context = get_review_context(request.user)
    context['me'] = request.user
    return render(request, 'pages/accounts/profile.html', context)


def profile_edit(request):
    if not is_user(request):
        return login_needed(request)
    me = request.user
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        area_id = request.POST.get('area', '')
        bio = request.POST.get('bio', '').strip()
        photo = request.FILES.get('profile_photo')
        if full_name == '':
            messages.error(request, 'Please enter your full name.')
            return redirect('profile_edit')
        if len(bio) > 300:
            messages.error(request, 'About me can be at most 300 characters.')
            return redirect('profile_edit')
        if photo:
            errors = check_photos([photo])
            if errors:
                messages.error(request, errors[0])
                return redirect('profile_edit')
        me.full_name = full_name
        me.phone = phone
        me.bio = bio
        if area_id.isdigit():
            me.area = Area.objects.filter(id=area_id, is_active=True).first()
        if photo:
            me.photo.delete(save=False)
            me.photo = photo
        elif request.POST.get('remove_photo') == 'yes':
            me.photo.delete(save=False)
        me.save()
        messages.success(request, 'Your profile was updated.')
        return redirect('profile')
    return render(request, 'pages/accounts/profile_edit.html', {'me': me, 'areas': get_areas()})


def change_password(request):
    if not is_user(request):
        return login_needed(request)
    if request.method != 'POST':
        return redirect('profile_edit')
    me = request.user
    old_password = request.POST.get('old_password', '')
    new_password = request.POST.get('new_password', '')
    new_password2 = request.POST.get('new_password2', '')
    if not me.check_password(old_password):
        messages.error(request, 'Your current password is not correct.')
        return redirect('profile_edit')
    if new_password != new_password2:
        messages.error(request, 'The two new passwords do not match.')
        return redirect('profile_edit')
    try:
        validate_password(new_password, me)
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
        return redirect('profile_edit')
    me.set_password(new_password)
    me.save()
    update_session_auth_hash(request, me)
    messages.success(request, 'Your password was changed.')
    return redirect('profile')


def notifications(request):
    if not is_user(request):
        return login_needed(request)
    notes = list(request.user.notifications.all()[:50])
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'pages/accounts/notifications.html', {'notifications': notes})


def public_profile(request, user_id):
    member = get_object_or_404(User, id=user_id, is_active=True)
    listings = Item.objects.filter(owner=member).exclude(status='Paused').prefetch_related('photos')
    context = get_review_context(member)
    context['member'] = member
    context['listings'] = listings
    return render(request, 'pages/accounts/public_profile.html', context)


def verification_status(request):
    if not is_user(request):
        return login_needed(request)
    if request.method == 'POST':
        form = DocumentsForm(request.POST, request.FILES)
        if not form.is_valid():
            show_form_errors(request, form)
            return redirect('verification')
        user = request.user
        user.citizenship_photo.delete(save=False)
        user.selfie_photo.delete(save=False)
        user.citizenship_photo = form.cleaned_data['citizenship']
        user.selfie_photo = form.cleaned_data['selfie']
        user.id_status = 'pending'
        user.id_review_note = ''
        user.save()
        messages.success(request, 'Your new documents were sent for review.')
        return redirect('verification')
    reason = request.user.id_review_note or 'The administrator could not approve the documents. Please upload clearer photos.'
    return render(request, 'pages/accounts/verification.html', {'status': request.user.id_status, 'reason': reason})


def view_document(request, user_id, kind):
    if not request.user.is_authenticated or not request.user.is_staff:
        raise Http404
    owner = get_object_or_404(User, id=user_id)
    if kind == 'citizenship':
        photo = owner.citizenship_photo
    elif kind == 'selfie':
        photo = owner.selfie_photo
    else:
        raise Http404
    if not photo:
        raise Http404
    response = FileResponse(photo.open('rb'))
    response['Cache-Control'] = 'no-store'
    return response


def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        user = User.objects.filter(email=email, is_active=True).first()
        if user is not None:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = request.build_absolute_uri(reverse('reset_password', args=[uid, token]))
            text = 'Hello ' + user.full_name + ',\n\nOpen this link to choose a new password:\n' + link + '\n\nIf you did not ask for this, you can ignore this email.'
            send_mail('Reset your Sajha Share password', text, None, [user.email])
        return render(request, 'pages/accounts/forgot_password.html', {'sent': True})
    return render(request, 'pages/accounts/forgot_password.html', {'sent': False})


def reset_password(request, uidb64, token):
    user = None
    try:
        user_id = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.filter(pk=user_id, is_active=True).first()
    except ValueError:
        user = None
    if user is None or not default_token_generator.check_token(user, token):
        messages.error(request, 'This reset link is not valid or was already used. Please ask for a new one.')
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        if password != password2:
            messages.error(request, 'The two passwords do not match.')
            return render(request, 'pages/accounts/reset_password.html')
        try:
            validate_password(password, user)
        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))
            return render(request, 'pages/accounts/reset_password.html')
        user.set_password(password)
        user.save()
        messages.success(request, 'Your password was changed. Please log in.')
        return redirect('login')
    return render(request, 'pages/accounts/reset_password.html')
