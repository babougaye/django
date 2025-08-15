from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.apps import apps

class Command(BaseCommand):
    help = 'Crée les rôles système par défaut et les permissions associées'
    
    # Définition des rôles système
    SYSTEM_ROLES = ['Étudiant', 'Chercheur', 'Administrateur']
    
    # Permissions spéciales pour les chercheurs
    RESEARCHER_PERMISSIONS = {
        'projects': ['add_project', 'change_project', 'delete_project', 'view_project'],
    }

    def handle(self, *args, **kwargs):
        # 1. Création des groupes de rôles
        for role in self.SYSTEM_ROLES:
            Group.objects.get_or_create(name=role)
            self.stdout.write(self.style.SUCCESS(f'Rôle créé: {role}'))
        
        # 2. Création des permissions spéciales pour les chercheurs
        try:
            researcher_group = Group.objects.get(name='Chercheur')
            
            # Ajouter toutes les permissions pour tous les modèles aux administrateurs
            admin_group = Group.objects.get(name='Administrateur')
            for permission in Permission.objects.all():
                admin_group.permissions.add(permission)
            self.stdout.write(self.style.SUCCESS('Toutes permissions ajoutées aux administrateurs'))
            
            # Ajouter les permissions spécifiques aux chercheurs
            for app_label, codenames in self.RESEARCHER_PERMISSIONS.items():
                for codename in codenames:
                    try:
                        # Trouver la permission par codename
                        perm = Permission.objects.get(
                            content_type__app_label=app_label,
                            codename=codename
                        )
                        researcher_group.permissions.add(perm)
                        self.stdout.write(self.style.SUCCESS(
                            f'Permission ajoutée: {app_label}.{codename}'
                        ))
                    except Permission.DoesNotExist:
                        self.stdout.write(self.style.WARNING(
                            f'Permission non trouvée: {app_label}.{codename}'
                        ))
            
            # Ajouter des permissions supplémentaires si nécessaire
            self.add_extra_researcher_permissions(researcher_group)
            
            self.stdout.write(self.style.SUCCESS('Permissions ajoutées au rôle Chercheur'))
        except Group.DoesNotExist:
            self.stdout.write(self.style.ERROR('Groupe Chercheur non trouvé'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Erreur permissions: {e}'))
    
    def add_extra_researcher_permissions(self, researcher_group):
        """Ajoute des permissions supplémentaires pour les chercheurs si nécessaire"""
        try:
            # Exemple: Permission de gérer les notebooks
            if apps.is_installed('projects'):
                content_type = ContentType.objects.get(app_label='projects', model='notebook')
                
                perm, created = Permission.objects.get_or_create(
                    codename='manage_notebooks',
                    name='Peut gérer les notebooks',
                    content_type=content_type
                )
                
                if created:
                    self.stdout.write(self.style.SUCCESS('Permission créée: manage_notebooks'))
                
                researcher_group.permissions.add(perm)
                self.stdout.write(self.style.SUCCESS('Permission ajoutée: manage_notebooks'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Erreur permissions supplémentaires: {e}'))