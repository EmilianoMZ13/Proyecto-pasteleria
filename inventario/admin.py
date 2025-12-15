from django.contrib import admin
from .models import MateriaPrima, Receta

@admin.register(MateriaPrima)
class MateriaPrimaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cantidad_actual', 'cantidad_minima', 'unidad_medida', 'necesita_reabastecer')
    list_filter = ('activo', 'unidad_medida')
    search_fields = ('nombre', 'proveedor')

@admin.register(Receta)
class RecetaAdmin(admin.ModelAdmin):
    list_display = ('pastel', 'materia_prima', 'cantidad_requerida')
    search_fields = ('pastel__nombre', 'materia_prima__nombre')

