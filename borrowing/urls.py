from django.urls import path
from . import views

urlpatterns = [
    path('requests/received/', views.requests_received, name='requests_received'),
    path('requests/sent/', views.requests_sent, name='requests_sent'),
    path('requests/<int:request_id>/', views.request_detail, name='request_detail'),
    path('requests/<int:request_id>/action/', views.request_action, name='request_action'),
    path('requests/<int:request_id>/agreement/', views.agreement, name='agreement'),
    path('items/<int:item_id>/request/', views.send_borrow_request, name='send_request'),
    path('requests/<int:request_id>/message/', views.send_message, name='send_message'),
    path('messages/', views.inbox, name='inbox'),
]
