from django.urls import path
from . import views
from .views import (
    ProjectListView, ProjectDetailView, 
    ProjectCreateView, ProjectUpdateView,
    ProjectDeleteView,  # Ajout de l'import manquant
    StudentProjectCreateView,
    NotebookCreateView, NotebookUploadView, 
    ReviewCreateView,
    notebook_preview
)

app_name = 'projects'

urlpatterns = [
    # ====================== 🚀 VUES DE PROJETS ======================
    path('', ProjectListView.as_view(), name='project_list'),
    path('create/', ProjectCreateView.as_view(), name='project_create'),
    path('student/create/', StudentProjectCreateView.as_view(), name='student_project_create'),
    path('research/create/', ProjectCreateView.as_view(), name='research_project_create'),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('<int:pk>/update/', ProjectUpdateView.as_view(), name='project_update'),
    path('<int:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),
    
    # ====================== 🤝 VUES DE COLLABORATION ======================
    path('project/<int:pk>/request-collaboration/', views.request_collaboration, name='request_collaboration'),
    path('collaboration-request/<int:request_id>/approve/', views.approve_collaboration, name='approve_collaboration'),
    path('collaboration-request/<int:request_id>/reject/', views.reject_collaboration, name='reject_collaboration'),
    
    # ====================== 📓 VUES DE NOTEBOOKS ======================
    path('<int:project_id>/notebooks/create/', NotebookCreateView.as_view(), name='notebook_create'),
    path('<int:project_id>/notebooks/upload/', NotebookUploadView.as_view(), name='notebook_upload'),
    path('notebooks/<int:pk>/preview/', notebook_preview, name='notebook_preview'),
    # Ajoute cette ligne dans urlpatterns, par exemple sous la section collaboration
    path('project/<int:pk>/request-completion/', views.request_completion, name='request_completion'),

    # ====================== ⭐ VUES D'ÉVALUATION ======================
    path('<int:pk>/reviews/create/', ReviewCreateView.as_view(), name='review_create'),
]