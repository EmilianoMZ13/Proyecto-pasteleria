from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Cliente

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'get_full_name', 'tipo_usuario', 'is_active')
    list_filter = ('tipo_usuario', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {
            'fields': ('tipo_usuario', 'telefono', 'direccion')
        }),
    )

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'historial_pedidos')
    search_fields = ('usuario__first_name', 'usuario__last_name', 'usuario__email')
