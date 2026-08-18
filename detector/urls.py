from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='detector/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('analyze/',views.analyze_email_view,name='analyze_email'),
    path('analysis/<int:analysis_id>/',views.analysis_detail_view,name='analysis_detail'),
    path('history/',views.analysis_history_view,name='analysis_history'),
    path('reports/',views.reports_view,name='reports'),
    path('profile/',views.profile_view,name='profile'),
]