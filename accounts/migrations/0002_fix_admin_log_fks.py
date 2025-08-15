# accounts/migrations/XXXX_fix_admin_log_fks.py
from django.db import migrations

def fix_foreign_keys(apps, schema_editor):
    # Désactiver les vérifications FK
    schema_editor.execute("SET FOREIGN_KEY_CHECKS=0;")
    
    # Supprimer les anciennes contraintes
    schema_editor.execute("""
        ALTER TABLE django_admin_log 
        DROP FOREIGN KEY django_admin_log_user_id_c564eba6_fk_auth_user_id;
    """)
    
    # Recréer la contrainte correctement
    schema_editor.execute("""
        ALTER TABLE django_admin_log 
        ADD CONSTRAINT django_admin_log_user_id_fk_customuser
        FOREIGN KEY (user_id) REFERENCES accounts_customuser(id);
    """)
    
    # Réactiver les vérifications FK
    schema_editor.execute("SET FOREIGN_KEY_CHECKS=1;")

class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
        ('admin', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(fix_foreign_keys),
    ]