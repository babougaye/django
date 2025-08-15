from django.db import models
from accounts.models import CustomUser
from projects.models import Project

class Notebook(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='notebooks/')
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='notebooks'
    )
    owner = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='owned_notebooks'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title