# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User, Group

@receiver(post_save, sender=User)
def assign_default_role(sender, instance, created, **kwargs):
    if created:
        # Récupérer le groupe par défaut (ex: 'Utilisateur standard')
        default_group, _ = Group.objects.get_or_create(name='Utilisateur standard')
        instance.groups.add(default_group)