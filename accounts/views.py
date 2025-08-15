from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, UpdateView, TemplateView
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm

from projects.models import Project
from notebooks.models import Notebook
from .forms import CustomUserCreationForm, ProfileUpdateForm
from .models import CustomUser

# ====================== 🎯 VUES DE TABLEAU DE BORD ======================
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('access_denied')
    
    try:
        total_users = CustomUser.objects.count()
        active_users = CustomUser.objects.filter(is_active=True).count()
        total_groups = Group.objects.count()
    except Exception as e:
        total_users = 0
        active_users = 0
        total_groups = 0
        print(f"Error fetching stats: {e}")

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'total_groups': total_groups,
    }
    
    return render(request, 'accounts/admin_dashboard.html', context)

class ResearchDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/research_dashboard.html'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        
        # Utilisation des méthodes du modèle
        if hasattr(request.user, 'is_researcher') and request.user.is_researcher():
            return super().dispatch(request, *args, **kwargs)
        
        # Si l'utilisateur est étudiant, rediriger
        if hasattr(request.user, 'is_student') and request.user.is_student():
            return redirect('accounts:student_dashboard')
        
        raise PermissionDenied("Accès réservé aux chercheurs")

class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/student_dashboard.html'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        
        # Utilisation des méthodes du modèle
        if hasattr(request.user, 'is_student') and request.user.is_student():
            return super().dispatch(request, *args, **kwargs)
        
        # Si l'utilisateur est chercheur, rediriger
        if hasattr(request.user, 'is_researcher') and request.user.is_researcher():
            return redirect('accounts:research_dashboard')
        
        raise PermissionDenied("Accès non autorisé à ce tableau de bord")
class ResearchAnalyticsView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/research_analytics.html'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser or (hasattr(request.user, 'is_researcher') and request.user.is_researcher()):
            return super().dispatch(request, *args, **kwargs)
        
        if hasattr(request.user, 'is_student') and request.user.is_student():
            return redirect('accounts:student_dashboard')
        
        raise PermissionDenied("Accès réservé aux chercheurs")
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context['project_stats'] = {
            'total': Project.objects.filter(creator=user).count(),
            'completed': Project.objects.filter(creator=user, is_completed=True).count(),
            'active': Project.objects.filter(creator=user, is_completed=False).count(),
        }
        
        # CORRECTION: Remplacer 'author' par 'owner'
        context['notebook_stats'] = {
            'total': Notebook.objects.filter(owner=user).count(),
            'recent': Notebook.objects.filter(owner=user).order_by('-created_at')[:5]
        }
        
        return context

class StudentAnalyticsView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/student_analytics.html'
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser or (hasattr(request.user, 'is_student') and request.user.is_student()):
            return super().dispatch(request, *args, **kwargs)
        
        if hasattr(request.user, 'is_researcher') and request.user.is_researcher():
            return redirect('accounts:research_dashboard')
        
        raise PermissionDenied("Accès réservé aux étudiants")
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context['project_stats'] = {
            'total': Project.objects.filter(creator=user).count(),
            'completed': Project.objects.filter(creator=user, is_completed=True).count(),
            'active': Project.objects.filter(creator=user, is_completed=False).count(),
        }
        
        # CORRECTION: Remplacer 'author' par 'owner'
        context['notebook_stats'] = {
            'total': Notebook.objects.filter(owner=user).count(),
            'recent': Notebook.objects.filter(owner=user).order_by('-created_at')[:5]
        }
        
        return context

# ====================== 🔑 VUES D'AUTHENTIFICATION ======================
class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        group = form.cleaned_data.get("role")
        
        if group:
            user.role = group
        else:
            messages.error(self.request, "Veuillez sélectionner un rôle valide.")
            return self.form_invalid(form)
        
        user.save()
        login(self.request, user)
        messages.success(self.request, "Compte créé avec succès!")

        # Redirection basée sur le rôle
        return redirect('accounts:dashboard_redirect')

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_update.html'
    
    def get_success_url(self):
        messages.success(self.request, "Profil mis à jour avec succès!")
        return reverse('accounts:dashboard_redirect')
    
    def get_object(self):
        return self.request.user

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        messages.success(self.request, "Connecté avec succès!")
        return reverse_lazy('accounts:dashboard_redirect')

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')
    
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, "Vous avez été déconnecté avec succès.")
        return super().dispatch(request, *args, **kwargs)

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:password_change_done')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Mot de passe modifié avec succès!")
        return response
    
class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def form_valid(self, form):
        # Crée la session
        response = super().form_valid(form)
        
        # Gestion de "Se souvenir de moi"
        remember_me = self.request.POST.get('remember_me')
        if not remember_me:
            self.request.session.set_expiry(0)  # Session expire à la fermeture du navigateur
        
        messages.success(self.request, "Connecté avec succès!")
        return response

    def get_success_url(self):
        # Redirection vers la page demandée ou le tableau de bord
        next_url = self.request.POST.get('next', self.request.GET.get('next', ''))
        return next_url or reverse_lazy('accounts:dashboard_redirect')

# ====================== 🔄 VUE DE REDIRECTION ======================
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:password_change_done')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Votre mot de passe a été changé avec succès!")
        return response
@login_required
def dashboard_redirect(request):
    # Utilisation des méthodes du modèle pour vérifier les rôles
    if request.user.is_superuser:
        return redirect('accounts:admin_dashboard')
    
    if hasattr(request.user, 'is_admin') and request.user.is_admin():
        return redirect('accounts:admin_dashboard')
    
    if hasattr(request.user, 'is_researcher') and request.user.is_researcher():
        return redirect('accounts:research_dashboard')
    
    # Par défaut, rediriger vers le tableau de bord étudiant
    return redirect('accounts:student_dashboard')

# ====================== ✅ VUE DE CONFIRMATION ======================
def password_change_done(request):
    
    return render(request, 'accounts/password_change_done.html')



from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import TemplateView

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:password_change_done')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Votre mot de passe a été changé avec succès!")
        return response

class PasswordChangeDoneView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/password_change_done.html'