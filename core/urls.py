from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', views.SignInView.as_view(), name='login'),
    path('logout/', views.SignOutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('aptitude/', views.aptitude, name='aptitude'),
    path('resume/upload/', views.resume_upload, name='resume-upload'),
    path('resume/<int:resume_id>/', views.resume_detail, name='resume-detail'),
    path('jobs/', views.jobs, name='jobs'),
    path('applications/', views.applications, name='applications'),
    path('applications/<int:application_id>/edit/', views.application_update, name='application-edit'),
    path('applications/<int:application_id>/delete/', views.application_delete, name='application-delete'),
]
