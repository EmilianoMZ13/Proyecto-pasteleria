from django.contrib import admin
from .models import Pedido, DetallePedido
from .models import Tienda

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('numero_pedido', 'cliente', 'fecha_pedido', 'fecha_entrega', 'estado', 'total', 'tipo_entrega')
    list_filter = ('estado', 'fecha_pedido', 'tipo_entrega')
    search_fields = ('cliente__usuario__username', 'numero_pedido', 'notas')
    readonly_fields = ('numero_pedido', 'fecha_pedido')
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido', 'cliente', 'fecha_pedido', 'estado', 'total', 'creado_por')
        }),
        ('Fechas', {
            'fields': ('fecha_entrega',)
        }),
        ('Información de Entrega', {
            'fields': ('tipo_entrega', 'nombre_receptor', 'telefono_entrega', 'direccion_entrega', 'hora_recogida')
        }),
        ('Notas', {
            'fields': ('notas',)
        }),
    )

@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ('pedido', 'pastel', 'cantidad', 'precio_unitario', 'subtotal')
    search_fields = ('pedido__numero_pedido', 'pastel__nombre')
    readonly_fields = ('subtotal',)
    
    def subtotal(self, obj):
        return obj.subtotal
    subtotal.short_description = 'Subtotal'


@admin.register(Tienda)
class TiendaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'direccion', 'telefono')
    search_fields = ('nombre', 'direccion', 'telefono')

