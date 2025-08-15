from django.urls import path
from .views import NotebookUploadView, NotebookPreviewView

app_name = 'notebooks'

urlpatterns = [
    path('upload/', NotebookUploadView.as_view(), name='notebook_upload'),
    path('preview/<int:pk>/', NotebookPreviewView.as_view(), name='notebook_preview'),
]
