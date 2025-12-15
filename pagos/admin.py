from django.contrib import admin
from .models import Pago, Envio

@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('id', 'pedido', 'metodo_pago', 'monto', 'estado', 'fecha_pago')
    list_filter = ('estado', 'metodo_pago')
    search_fields = ('pedido__id', 'referencia')

@admin.register(Envio)
class EnvioAdmin(admin.ModelAdmin):
    list_display = ('pedido', 'tipo_entrega', 'fecha_entrega', 'entregado')
    list_filter = ('tipo_entrega', 'entregado')
    search_fields = ('pedido__id', 'direccion')

