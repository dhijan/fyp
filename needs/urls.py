from django.urls import path
from . import views

urlpatterns = [
    path('', views.i_need, name='i_need'),
    path('new/', views.need_create, name='need_create'),
    path('mine/', views.my_needs, name='my_needs'),
    path('<int:need_id>/', views.need_detail, name='need_detail'),
    path('<int:need_id>/status/', views.need_status, name='need_status'),
    path('<int:need_id>/offer/', views.need_offer, name='need_offer'),
    path('<int:need_id>/edit/', views.need_edit, name='need_edit'),
]
