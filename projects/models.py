from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

# Choix globaux pour les catégories, types d'analyses et statuts
CATEGORY_CHOICES = [
    ('data_science', 'Data Science'),
    ('ml', 'Machine Learning'),
    ('ai', 'Intelligence Artificielle'),
    ('Finance', 'Finance'),
    ('Marketing', 'Marketing'),
    ('Énergie', 'Énergie'),
    ('E-commerce', 'E-commerce'),
]

STATUS_CHOICES = [
    ('draft', 'Brouillon'),
    ('in_progress', 'En cours'),
    ('completed', 'Terminé'),
    ('planifier', 'Planifié'),
]

ANALYSIS_TYPES = (
    ('CL', 'Classification'),
    ('CK', 'Clustering'),
    ('RG', 'Regression'),
    ('NL', 'NLP'),
    ('TS', 'Time Series'),
    ('OT', 'Other'),
    ('DA', 'Data Analys'),
)


class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='data_science')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    analysis_type = models.CharField(max_length=2, choices=ANALYSIS_TYPES, default='CL')

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_projects'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False)

    collaborators = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='Collaboration',
        through_fields=('project', 'user'),
        related_name='collaborated_projects'
    )

    def __str__(self):
        return self.title

    @property
    def approved_collaborators(self):
        """Retourne uniquement les collaborateurs approuvés"""
        return self.collaborators.filter(collaboration__is_approved=True)

    def get_pending_collaboration_requests(self):
        """Retourne les demandes de collaboration en attente"""
        return self.collaboration_requests.filter(status=CollaborationRequest.PENDING)


class Collaboration(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='collaborations'
    )
    user = models.ForeignKey(  # Collaborateur
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_collaborations'
    )
    sender = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    null=True,  # <-- autoriser NULL temporairement
    blank=True
)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('project', 'user')

    def __str__(self):
        status = "approved" if self.is_approved else "pending"
        return f"{self.user} on {self.project} ({status})"


class Notebook(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='project_notebooks'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_notebooks_authored'
    )
    title = models.CharField(max_length=200, default="Untitled")
    description = models.TextField()
    file = models.FileField(upload_to='notebooks/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def clean(self):
        if not self.project.collaborators.filter(id=self.author.id).exists():
            raise ValidationError("L'auteur doit être un collaborateur du projet")


class Review(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='project_reviews'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_reviews'
    )
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('project', 'user')

    def __str__(self):
        return f"{self.rating} stars by {self.user}"


class CollaborationRequest(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'

    STATUS_CHOICES = [
        (PENDING, 'En attente'),
        (APPROVED, 'Approuvée'),
        (REJECTED, 'Rejetée'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='collaboration_requests_sent'
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='collaboration_requests'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'project')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} - {self.project} ({self.status})"
