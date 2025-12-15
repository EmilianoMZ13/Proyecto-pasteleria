
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Categoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=100)),
                ('descripcion', models.TextField(blank=True)),
                ('activa', models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name='Pastel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=200)),
                ('descripcion', models.TextField()),
                ('sabor', models.CharField(max_length=100)),
                ('tamaño', models.CharField(choices=[('chico', 'Chico (8 porciones)'), ('mediano', 'Mediano (12 porciones)'), ('grande', 'Grande (16 porciones)'), ('extra', 'Extra Grande (24 porciones)')], max_length=20)),
                ('precio_base', models.DecimalField(decimal_places=2, max_digits=10)),
                ('decoraciones_disponibles', models.TextField(help_text='Decoraciones disponibles separadas por coma')),
                ('tiempo_preparacion', models.IntegerField(help_text='Tiempo en horas')),
                ('imagen', models.FileField(blank=True, null=True, upload_to='pasteles/')),
                ('activo', models.BooleanField(default=True)),
                ('categoria', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='menu.categoria')),
            ],
        ),
    ]
