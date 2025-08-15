from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.db import transaction

class CustomUserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError(_('L\'adresse email est obligatoire'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Le superutilisateur doit avoir is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Le superutilisateur doit avoir is_superuser=True.'))

        return self._create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    # Suppression du champ username
    username = None
    email = models.EmailField(_('Adresse email'), unique=True)

    # Rôles système
    SYSTEM_ROLES = ['Étudiant', 'Chercheur', 'Administrateur']
    
    # Champ role avec gestion améliorée
    role = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Rôle'),
        related_name='users',
        limit_choices_to={'name__in': SYSTEM_ROLES}
    )

    # Champs personnels
    first_name = models.CharField(_('Prénom'), max_length=30)
    last_name = models.CharField(_('Nom'), max_length=30)
    birth_date = models.DateField(_('Date de naissance'), null=True, blank=True)
    address = models.TextField(_('Adresse'), blank=True)
    
    profile_picture = models.ImageField(
        _('Photo de profil'),
        upload_to='profiles/',
        null=True,
        blank=True
    )

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def clean(self):
        super().clean()
        
        # Validation du rôle
        if self.role and self.role.name not in self.SYSTEM_ROLES:
            raise ValidationError(
                {'role': _('Rôle système invalide. Choisissez parmi: ') + ", ".join(self.SYSTEM_ROLES)}
            )
        
        # Validation de l'email (déjà gérée par unique=True mais utile pour les formulaires)
        if CustomUser.objects.filter(email=self.email).exclude(pk=self.pk).exists():
            raise ValidationError(
                {'email': _('Un utilisateur avec cet email existe déjà.')}
            )

    def save(self, *args, **kwargs):
        # Sauvegarde de l'utilisateur dans une transaction
        with transaction.atomic():
            super().save(*args, **kwargs)
            
            # Synchronisation avec les groupes
            if self.role:
                # Ajoute au groupe correspondant
                self.groups.add(self.role)
                
                # Supprime des autres groupes système
                other_system_groups = Group.objects.filter(name__in=self.SYSTEM_ROLES).exclude(pk=self.role.pk)
                for group in other_system_groups:
                    self.groups.remove(group)
            else:
                # Supprime de tous les groupes système
                system_groups = Group.objects.filter(name__in=self.SYSTEM_ROLES)
                for group in system_groups:
                    self.groups.remove(group)

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'
    
    # Méthodes utilitaires pour vérifier les rôles
    def is_student(self):
        return self.role and self.role.name == 'Étudiant'
    
    def is_researcher(self):
        return self.role and self.role.name == 'Chercheur'
    
    def is_admin(self):
        return self.role and self.role.name == 'Administrateur'
    
    # Propriétés pour une utilisation simplifiée dans les templates
    @property
    def is_student_user(self):
        return self.is_student()
    
    @property
    def is_researcher_user(self):
        return self.is_researcher()
    
    @property
    def is_admin_user(self):
        return self.is_admin()