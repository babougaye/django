from django.shortcuts import redirect, get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView, UpdateView, TemplateView, 
    ListView, DetailView
)
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .forms import CustomUserCreationForm, ProfileUpdateForm, ProjectForm
from accounts.models import CustomUser
from .models import Project, Notebook, Review, CollaborationRequest

# Ajout de l'importation manquante
from django.contrib.auth.decorators import login_required

# ====================== 🎯 VUES DE TABLEAU DE BORD ======================

class AdminDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/admin_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_admin():
            return super().dispatch(request, *args, **kwargs)
        raise PermissionDenied("Accès réservé aux administrateurs")

class ResearchDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/research_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_researcher():
            return super().dispatch(request, *args, **kwargs)
        
        if request.user.is_student():
            return redirect('accounts:student_dashboard')
        
        raise PermissionDenied("Accès réservé aux chercheurs")

class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/student_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_superuser or request.user.is_student():
            return super().dispatch(request, *args, **kwargs)
        
        if request.user.is_researcher():
            return redirect('accounts:research_dashboard')
        
        raise PermissionDenied("Accès réservé aux étudiants")

# ====================== ✅ VUES D'AUTHENTIFICATION ======================

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        role_name = form.cleaned_data.get('role', 'Étudiant')
        
        try:
            group = Group.objects.get(name=role_name)
        except Group.DoesNotExist:
            group = Group.objects.create(name=role_name)
            messages.info(self.request, f"Le groupe {role_name} a été créé")

        user.role = group
        user.save()
        user.groups.add(group)
        login(self.request, user)
        
        messages.success(self.request, "Compte créé avec succès!")
        
        if role_name == 'Chercheur':
            return redirect('accounts:research_dashboard')
        elif role_name == 'Administrateur':
            return redirect('accounts:admin_dashboard')
        return redirect('accounts:student_dashboard')

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_update.html'

    def get_success_url(self):
        messages.success(self.request, "Profil mis à jour avec succès!")
        if self.request.user.is_admin():
            return reverse('accounts:admin_dashboard')
        elif self.request.user.is_researcher():
            return reverse('accounts:research_dashboard')
        return reverse('accounts:student_dashboard')

    def get_object(self):
        return self.request.user

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        messages.success(self.request, "Connecté avec succès!")
        user = self.request.user
        
        if user.is_superuser or user.is_admin():
            return reverse_lazy('accounts:admin_dashboard')
        elif user.is_researcher():
            return reverse_lazy('accounts:research_dashboard')
        return reverse_lazy('accounts:student_dashboard')

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')
    
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, "Vous avez été déconnecté avec succès.")
        return super().dispatch(request, *args, **kwargs)

class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'accounts/password_change.html'
    
    def get_success_url(self):
        messages.success(self.request, "Mot de passe modifié avec succès!")
        if self.request.user.is_admin():
            return reverse('accounts:admin_dashboard')
        elif self.request.user.is_researcher():
            return reverse('accounts:research_dashboard')
        return reverse('accounts:student_dashboard')

# ====================== 🚀 VUES DE PROJETS ======================

class ProjectListView(ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    ordering = ['-created_at']
    paginate_by = 10

class ProjectDetailView(DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.object
        
        # Ajout des demandes de collaboration en attente
        context['collaboration_requests'] = project.get_pending_collaboration_requests()
        
        # Vérifier si l'utilisateur actuel a une demande en attente
        if self.request.user.is_authenticated:
            context['request_sent'] = CollaborationRequest.objects.filter(
                user=self.request.user,
                project=project,
                status='pending'
            ).exists()
        
        return context

class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_create.html'
    
    def form_valid(self, form):
        form.instance.creator = self.request.user
        response = super().form_valid(form)
        
        if self.request.user.is_student():
            self.object.collaborators.add(self.request.user)
        
        return response
    
    def get_success_url(self):
        if self.request.user.is_researcher():
            return reverse('accounts:research_dashboard')
        return reverse('accounts:student_dashboard')

class StudentProjectCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/student_project_create.html'
    success_url = reverse_lazy('accounts:student_dashboard')
    
    def test_func(self):
        return self.request.user.is_student()
    
    def form_valid(self, form):
        project = form.save(commit=False)
        project.creator = self.request.user
        project.save()
        project.collaborators.add(self.request.user)
        messages.success(self.request, "Projet créé avec succès!")
        return redirect(self.get_success_url())

# ====================== 📓 VUES DE NOTEBOOKS ======================

class NotebookCreateView(LoginRequiredMixin, CreateView):
    model = Notebook
    fields = ['title', 'description', 'file']
    template_name = 'projects/notebook_create.html'

    def form_valid(self, form):
        form.instance.project_id = self.kwargs['project_id']
        form.instance.creator = self.request.user
        messages.success(self.request, "Notebook créé avec succès!")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.kwargs['project_id']})

class NotebookUploadView(LoginRequiredMixin, CreateView):
    model = Notebook
    fields = ['title', 'file']
    template_name = 'projects/notebook_upload.html'

    def form_valid(self, form):
        form.instance.project_id = self.kwargs['project_id']
        form.instance.creator = self.request.user
        messages.success(self.request, "Notebook téléchargé avec succès!")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.kwargs['project_id']})

def notebook_preview(request, pk):
    notebook = get_object_or_404(Notebook, pk=pk)
    return render(request, 'projects/notebook_preview.html', {'notebook': notebook})

# ====================== ⭐ VUES D'ÉVALUATION ======================

class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    fields = ['rating', 'comment']
    template_name = 'projects/review_create.html'

    def form_valid(self, form):
        form.instance.project_id = self.kwargs['pk']
        form.instance.reviewer = self.request.user
        messages.success(self.request, "Évaluation ajoutée avec succès!")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.kwargs['pk']})

# ====================== 🤝 VUES DE COLLABORATION ======================

@login_required
def request_collaboration(request, pk):
    project = get_object_or_404(Project, pk=pk)
    
    # Vérifier si l'utilisateur n'est pas déjà collaborateur ou propriétaire
    if request.user != project.creator and request.user not in project.collaborators.all():
        # Vérifier si une demande existe déjà
        existing_request = CollaborationRequest.objects.filter(
            user=request.user, 
            project=project,
            status='pending'
        ).exists()
        
        if not existing_request:
            # Créer une nouvelle demande
            CollaborationRequest.objects.create(
                user=request.user,
                project=project,
                status='pending'
            )
            messages.success(request, 'Votre demande de collaboration a été envoyée.')
        else:
            messages.warning(request, 'Vous avez déjà une demande en attente pour ce projet.')
    else:
        messages.warning(request, 'Vous êtes déjà membre de ce projet.')
    
    return redirect('projects:project_detail', pk=pk)

@login_required
def approve_collaboration(request, request_id):
    collab_request = get_object_or_404(CollaborationRequest, id=request_id)
    
    if request.user == collab_request.project.creator:
        collab_request.status = 'approved'
        collab_request.save()

        # Créer la collaboration avec sender
        Collaboration.objects.create(
            project=collab_request.project,
            user=collab_request.user,
            sender=request.user,
            is_approved=True
        )
        
        messages.success(request, f'{collab_request.user.get_full_name()} a été ajouté comme collaborateur.')
    else:
        messages.error(request, "Vous n'êtes pas autorisé à effectuer cette action.")
    
    return redirect('projects:project_detail', pk=collab_request.project.pk)


@login_required
def reject_collaboration(request, request_id):
    collab_request = get_object_or_404(CollaborationRequest, id=request_id)
    
    # Vérifier que l'utilisateur est le créateur du projet
    if request.user == collab_request.project.creator:
        collab_request.status = 'rejected'
        collab_request.save()
        messages.success(request, f"La demande de {collab_request.user.get_full_name()} a été rejetée.")
    else:
        messages.error(request, "Vous n'êtes pas autorisé à effectuer cette action.")
    
    return redirect('projects:project_detail', pk=collab_request.project.pk)

class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_update.html'
    context_object_name = 'project'
    
    def test_func(self):
        project = self.get_object()
        return self.request.user == project.creator or self.request.user.is_superuser
    
    def form_valid(self, form):
        messages.success(self.request, "Projet mis à jour avec succès!")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.id})

          # Ajoutez cette importation si nécessaire
# Ajoutez DeleteView aux imports
from django.views.generic import (
    CreateView, UpdateView, TemplateView, 
    ListView, DetailView, DeleteView  # Ajout de DeleteView
)

# ... reste du code ...

class ProjectDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html'
    context_object_name = 'project'
    
    def test_func(self):
        project = self.get_object()
        return self.request.user == project.creator or self.request.user.is_superuser
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, "Projet supprimé avec succès!")
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        if self.request.user.is_researcher():
            return reverse('accounts:research_dashboard')
        return reverse('accounts:student_dashboard')
    

from django.shortcuts import get_object_or_404, redirect
from .models import Project

def request_completion(request, pk):
    project = get_object_or_404(Project, pk=pk)
    # Logique pour demander la complétion du projet (exemple)
    # Peut-être créer un objet CollaborationRequest ou changer un statut
    # Puis rediriger vers une page, par ex. détail du projet

    # Exemple simple :
    project.is_completed = True
    project.save()
    return redirect('projects:project_detail', pk=pk)
