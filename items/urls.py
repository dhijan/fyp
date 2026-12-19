from django.urls import path
from . import views

urlpatterns = [
    path('', views.browse_items, name='browse_items'),
    path('mine/', views.my_listings, name='my_listings'),
    path('alerts/', views.item_alerts, name='item_alerts'),
    path('alerts/<int:alert_id>/delete/', views.alert_delete, name='alert_delete'),
    path('new/', views.item_create, name='item_create'),
    path('<int:item_id>/', views.item_detail, name='item_detail'),
    path('<int:item_id>/edit/', views.item_edit, name='item_edit'),
    path('<int:item_id>/toggle/', views.item_toggle, name='item_toggle'),
    path('<int:item_id>/delete/', views.item_delete, name='item_delete'),
]
