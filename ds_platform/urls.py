# ds_platform/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from notebooks.views import NotebookUploadView 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Accounts - inclut une seule fois
    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),
    
    # Projects - inclut une seule fois
    path('projects/', include(('projects.urls', 'projects'), namespace='projects')),
    
    # Notebooks - inclut une seule fois
    path('notebooks/', include(('notebooks.urls', 'notebooks'), namespace='notebooks')),
    
    # Notebook upload - conservez cette route spécifique si nécessaire
    path('notebooks/upload/', NotebookUploadView.as_view(), name='notebook_upload'),
    
    # Redirect root to projects
    path('', RedirectView.as_view(url='/projects/', permanent=False)),
    path('notebooks/', include('notebooks.urls', namespace='notebooks')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)