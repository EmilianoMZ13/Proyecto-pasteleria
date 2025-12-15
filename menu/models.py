from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    
    def __str__(self):
        return self.nombre

class Pastel(models.Model):
    TAMANOS = [
        ('chico', 'Chico (8 porciones)'),
        ('mediano', 'Mediano (12 porciones)'),
        ('grande', 'Grande (16 porciones)'),
        ('extra', 'Extra Grande (24 porciones)'),
    ]
    
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    sabor = models.CharField(max_length=100)
    tamaño = models.CharField(max_length=20, choices=TAMANOS)
    precio_base = models.DecimalField(max_digits=10, decimal_places=2)
    decoraciones_disponibles = models.TextField(help_text="Decoraciones disponibles separadas por coma")
    tiempo_preparacion = models.IntegerField(help_text="Tiempo en horas")
    imagen = models.FileField(upload_to='pasteles/', blank=True, null=True)
    activo = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.sabor} ({self.get_tamaño_display()})"

    @property
    def precio(self):
        return self.precio_base