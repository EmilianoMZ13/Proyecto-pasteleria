from django.contrib import admin
from .models import Categoria, Pastel

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'activa')
    search_fields = ('nombre',)

@admin.register(Pastel)
class PastelAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio_base', 'activo')
    list_filter = ('categoria', 'activo', 'tamaño')
    search_fields = ('nombre', 'descripcion')

