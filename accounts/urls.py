from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from . import views
from .views import (
    SignUpView, 
    CustomLoginView,
    CustomLogoutView,
    ProfileUpdateView,
    ResearchDashboardView,
    ResearchAnalyticsView,
    StudentDashboardView,
    StudentAnalyticsView,
    dashboard_redirect,
    admin_dashboard,
    PasswordChangeDoneView,  # Correction : Utilisation de la vue classe
    CustomPasswordChangeView  # Déjà importé
)

app_name = 'accounts'

urlpatterns = [
    # Authentification
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('profile/update/', ProfileUpdateView.as_view(), name='profile_update'),
    
    # Changement de mot de passe
    path('password_change/', CustomPasswordChangeView.as_view(), name='password_change'),
    path('password_change/done/', PasswordChangeDoneView.as_view(), name='password_change_done'),  # Utilisation de la vue classe

    # Réinitialisation de mot de passe
    path('password_reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='accounts/password_reset.html',
             email_template_name='accounts/password_reset_email.html',
             subject_template_name='accounts/password_reset_subject.txt',
             success_url=reverse_lazy('accounts:password_reset_done')
         ), 
         name='password_reset'),
    path('password_reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='accounts/password_reset_done.html'
         ), 
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='accounts/password_reset_confirm.html',
             success_url=reverse_lazy('accounts:password_reset_complete')
         ), 
         name='password_reset_confirm'),
    path('reset/done/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='accounts/password_reset_complete.html'
         ), 
         name='password_reset_complete'),

    # Tableaux de bord
    path('admin/dashboard/', admin_dashboard, name='admin_dashboard'),
    path('research/dashboard/', ResearchDashboardView.as_view(), name='research_dashboard'),
    path('research/analytics/', ResearchAnalyticsView.as_view(), name='research_analytics'),
    path('student/dashboard/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('student/analytics/', StudentAnalyticsView.as_view(), name='student_analytics'),

    # Redirection automatique vers le bon dashboard
    path('dashboard/', dashboard_redirect, name='dashboard_redirect'),
]