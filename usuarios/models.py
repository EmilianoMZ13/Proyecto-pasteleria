from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    TIPO_USUARIO = [
        ('admin', 'Administrador'),
        ('recepcionista', 'Recepcionista'),
        ('repostero', 'Repostero'),
        ('cliente', 'Cliente'),
    ]
    
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO)
    telefono = models.CharField(max_length=15, blank=True)
    direccion = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.tipo_usuario})"

class Cliente(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE)
    preferencias = models.TextField(blank=True)
    historial_pedidos = models.IntegerField(default=0)
    
    def __str__(self):
        return self.usuario.get_full_name()