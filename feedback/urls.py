from django.urls import path
from . import views

urlpatterns = [
    path('review/<int:request_id>/', views.review_form, name='review_form'),
    path('report/<str:kind>/<int:target_id>/', views.report_form, name='report_form'),
    path('reports/mine/', views.my_reports, name='my_reports'),
]
