from django.db import models

class Pedido(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('en_preparacion', 'En Preparación'),
        ('listo', 'Listo para Entregar'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    TIPO_ENTREGA = [
        ('domicilio', 'Envío a Domicilio'),
        ('tienda', 'Recoger en la Tienda'),
    ]
    
    cliente = models.ForeignKey('usuarios.Cliente', on_delete=models.CASCADE)
    fecha_pedido = models.DateTimeField(auto_now_add=True)
    fecha_entrega = models.DateTimeField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notas = models.TextField(blank=True)
    creado_por = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE)
    
    tipo_entrega = models.CharField(max_length=20, choices=TIPO_ENTREGA, default='domicilio')
    nombre_receptor = models.CharField(max_length=255, blank=True)
    telefono_entrega = models.CharField(max_length=20, blank=True)
    direccion_entrega = models.TextField(blank=True)
    hora_recogida = models.TimeField(null=True, blank=True)
    numero_pedido = models.CharField(max_length=20, unique=True, null=True, blank=True)
    
    def __str__(self):
        return f"Pedido #{self.numero_pedido or self.id} - {self.cliente} - {self.get_estado_display()}"
    
    def save(self, *args, **kwargs):
        if not self.numero_pedido:
            import uuid
            self.numero_pedido = f"PED-{self.id or uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
        if self.numero_pedido.startswith("PED-") and self.numero_pedido[4:].isalnum() and len(self.numero_pedido[4:]) == 8:
            self.numero_pedido = f"PED-{self.id:06d}"
            super().save(update_fields=['numero_pedido'])
    
    def calcular_total(self):
        return sum(item.subtotal for item in self.items.all())

class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name='items', on_delete=models.CASCADE)
    pastel = models.ForeignKey('menu.Pastel', on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    decoraciones_personalizadas = models.TextField(blank=True)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    notas = models.TextField(blank=True)
    
    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario
    
    def __str__(self):
        return f"{self.cantidad} x {self.pastel.nombre}"


class Tienda(models.Model):
    nombre = models.CharField(max_length=200, default='Mi Pastelería')
    direccion = models.TextField(blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    mapa_url = models.TextField(blank=True, help_text='URL iframe para incrustar mapa (embed)')
    horario = models.TextField(blank=True, help_text='Texto con horario de atención')

    class Meta:
        verbose_name = 'Tienda'
        verbose_name_plural = 'Tienda'

    def __str__(self):
        return self.nombre