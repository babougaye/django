from django.shortcuts import render
from django.views.generic import CreateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from .models import Notebook
from projects.models import Project

class NotebookUploadView(CreateView):
    model = Notebook
    fields = ['title', 'description', 'file', 'project']
    template_name = 'notebooks/notebook_form.html'
    
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return '/accounts/research/dashboard/'

class NotebookPreviewView(LoginRequiredMixin, DetailView):
    model = Notebook
    template_name = 'notebooks/notebook_preview.html'
    context_object_name = 'notebook'
    
    def dispatch(self, request, *args, **kwargs):
        notebook = self.get_object()
        user = request.user
        
        # Vérification des permissions
        if (
            user.is_superuser or
            notebook.owner == user or
            (notebook.project and notebook.project.members.filter(id=user.id).exists())
        ):
            return super().dispatch(request, *args, **kwargs)
        
        raise PermissionDenied("Vous n'avez pas accès à ce notebook")