# management/commands/reset_admin_log.py
from django.core.management.base import BaseCommand
from django.contrib.admin.models import LogEntry

class Command(BaseCommand):
    help = 'Reset django_admin_log table'
    
    def handle(self, *args, **options):
        LogEntry.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Admin log reset successfully'))