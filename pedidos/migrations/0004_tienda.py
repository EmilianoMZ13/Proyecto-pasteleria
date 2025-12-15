
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('pedidos', '0003_pedido_direccion_entrega_pedido_hora_recogida_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='Tienda',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(default='Mi Pastelería', max_length=200)),
                ('direccion', models.TextField(blank=True)),
                ('telefono', models.CharField(blank=True, max_length=50)),
                ('mapa_url', models.TextField(blank=True, help_text='URL iframe para incrustar mapa (embed)')),
                ('horario', models.TextField(blank=True, help_text='Texto con horario de atención')),
            ],
            options={
                'verbose_name': 'Tienda',
                'verbose_name_plural': 'Tienda',
            },
        ),
    ]
