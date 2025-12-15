from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'usuarios'
    
    def ready(self):
        from django.contrib import admin
        admin.site.site_header = "Administración Pastelería"
        admin.site.site_title = "Admin Pastelería"
        admin.site.index_title = "Bienvenido al Administrador"
