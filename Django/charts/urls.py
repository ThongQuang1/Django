# charts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),          # root -> dashboard
    path('api/q1/', views.api_q1, name='api_q1'),         # API Q1
    path('api/q2/', views.api_q2, name='api_q2'),         # API Q2
    path('api/q3/', views.api_q3, name='api_q3'),
    path('api/q4/', views.api_q4, name='api_q4'),
    path('api/q5/', views.api_q5, name='api_q5'),
    path('api/q6/', views.api_q6, name='api_q6'),
    path('api/q7/', views.api_q7, name='api_q7'),
    path('api/q8/', views.api_q8, name='api_q8'),
    path('api/q9/', views.api_q9, name='api_q9'),
    path('api/q10/', views.api_q10, name='api_q10'),
    path('api/q11/', views.api_q11, name='api_q11'),
    path('api/q12/', views.api_q12, name='api_q12'),
    
    path('api/q<int:q>/', views.api_q_dispatch, name='api_q_dispatch'),  # generic dispatcher
]
