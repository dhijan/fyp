from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('login/', views.admin_login, name='admin_login'),
    path('verifications/', views.admin_verifications, name='admin_verifications'),
    path('verifications/<int:verification_id>/', views.admin_verification_detail, name='admin_verification_detail'),
    path('users/', views.admin_users, name='admin_users'),
    path('listings/', views.admin_listings, name='admin_listings'),
    path('requests/', views.admin_needs, name='admin_needs'),
    path('categories/', views.admin_categories, name='admin_categories'),
    path('reports/', views.admin_reports, name='admin_reports'),
    path('reports/<int:report_id>/', views.admin_report_detail, name='admin_report_detail'),
]
