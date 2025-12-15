from django.db import models

class Pago(models.Model):
    METODOS_PAGO = [
        ('transferencia', 'Transferencia Bancaria'),
        ('tarjeta', 'Tarjeta de Crédito/Débito'),
        ('efectivo', 'Efectivo'),
    ]
    
    ESTADOS_PAGO = [
        ('pendiente', 'Pendiente'),
        ('completado', 'Completado'),
        ('fallido', 'Fallido'),
        ('reembolsado', 'Reembolsado'),
    ]
    
    pedido = models.OneToOneField('pedidos.Pedido', on_delete=models.CASCADE)
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20, choices=ESTADOS_PAGO, default='pendiente')
    fecha_pago = models.DateTimeField(null=True, blank=True)
    referencia = models.CharField(max_length=100, blank=True)
    notas = models.TextField(blank=True)
    
    def __str__(self):
        return f"Pago #{self.id} - {self.pedido} - ${self.monto}"

class Envio(models.Model):
    TIPOS_ENTREGA = [
        ('pickup', 'Recoger en Tienda'),
        ('domicilio', 'Entrega a Domicilio'),
    ]
    
    pedido = models.OneToOneField('pedidos.Pedido', on_delete=models.CASCADE)
    tipo_entrega = models.CharField(max_length=20, choices=TIPOS_ENTREGA)
    direccion = models.TextField(blank=True)
    costo_envio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha_entrega = models.DateTimeField()
    entregado = models.BooleanField(default=False)
    notas = models.TextField(blank=True)
    
    def __str__(self):
        return f"Envío #{self.id} - {self.pedido}"