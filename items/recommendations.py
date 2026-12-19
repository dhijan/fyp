from django.urls import reverse
from borrowing.models import BorrowRequest
from core.notify import notify
from .models import Alert, Item


def alert_matches(alert, user=None):
    items = Item.objects.exclude(status='Paused').filter(name__icontains=alert.keyword)
    if alert.area_id:
        items = items.filter(area_id=alert.area_id)
    if user is not None and user.is_authenticated:
        items = items.exclude(owner=user)
    return list(items.order_by('-id').prefetch_related('photos'))


def notify_alert_matches(item):
    notified = []
    for alert in Alert.objects.exclude(user=item.owner).select_related('user'):
        if alert.user_id in notified:
            continue
        if alert.keyword.lower() not in item.name.lower():
            continue
        if alert.area_id and alert.area_id != item.area_id:
            continue
        text = 'A new item matches your alert "' + alert.keyword + '": ' + item.name + ' in ' + item.locality + ', ' + item.area.name + '.'
        notify(alert.user, text, reverse('item_detail', args=[item.id]))
        notified.append(alert.user_id)


def get_score(recommendation):
    return recommendation['score']


def get_recommendations(user):
    borrowed_categories = []
    past = BorrowRequest.objects.filter(borrower=user).exclude(status__in=['Rejected', 'Cancelled'])
    for row in past.select_related('item__category'):
        borrowed_categories.append(row.item.category.slug)

    alerts = list(Alert.objects.filter(user=user))

    candidates = Item.objects.exclude(status='Paused').exclude(owner=user)
    candidates = candidates.select_related('category', 'area').prefetch_related('photos')

    recommendations = []
    for item in candidates:
        score = 0
        reasons = []

        for alert in alerts:
            if alert.keyword.lower() not in item.name.lower():
                continue
            if alert.area_id and alert.area_id != item.area_id:
                continue
            score = score + 3
            reasons.append('Matches your alert "' + alert.keyword + '"')

        if item.category.slug in borrowed_categories:
            score = score + 1
            reasons.append('Same category as items you borrowed before')

        if user.area_id and item.area_id == user.area_id:
            score = score + 1
            reasons.append('In your area')

        if score > 0:
            recommendations.append({'item': item, 'score': score, 'reason': ', '.join(reasons)})

    recommendations.sort(key=get_score, reverse=True)
    return recommendations[:4]
