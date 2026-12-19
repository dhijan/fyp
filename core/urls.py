from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('safety/', views.safety, name='safety'),
    path('terms/', views.terms, name='terms'),
    path('damage-policy/', views.damage_policy, name='damage_policy'),
    path('404-preview/', views.not_found, name='not_found_preview'),
    path('demo-action/', views.demo_action, name='demo_action'),
]
