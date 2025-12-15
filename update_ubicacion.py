
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pasteleria_project.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.contrib.sites.models import Site
from django.core.management.base import CommandError

def update_ubicacion():
    print("=" * 60)
    print(" ACTUALIZAR INFORMACIÓN DE LA PASTELERÍA ")
    print("=" * 60)
    print()
    
    print(" INFORMACIÓN ACTUAL")
    print("-" * 60)
    
    settings_file = 'pasteleria_project/settings.py'
    
    print()
    print(" NUEVA INFORMACIÓN")
    print("-" * 60)
    
    direccion = input(" Dirección de la pastelería: ").strip()
    if not direccion:
        direccion = "Calle Principal 123, Ciudad"
    
    telefono = input(" Teléfono de contacto: ").strip()
    if not telefono:
        telefono = "+502 XXXX-XXXX"
    
    whatsapp = input(" WhatsApp (opcional): ").strip()
    
    horario_lun_vie = input(" Horario Lunes-Viernes (ej: 9:00 AM - 6:00 PM): ").strip()
    if not horario_lun_vie:
        horario_lun_vie = "9:00 AM - 6:00 PM"
    
    horario_sabado = input(" Horario Sábado (ej: 10:00 AM - 2:00 PM): ").strip()
    if not horario_sabado:
        horario_sabado = "10:00 AM - 2:00 PM"
    
    email_contacto = input(" Email de contacto (opcional): ").strip()
    
    print()
    print(" DATOS CAPTURADOS")
    print("-" * 60)
    print(f" Dirección: {direccion}")
    print(f" Teléfono: {telefono}")
    if whatsapp:
        print(f" WhatsApp: {whatsapp}")
    print(f" Lunes-Viernes: {horario_lun_vie}")
    print(f" Sábado: {horario_sabado}")
    if email_contacto:
        print(f" Email: {email_contacto}")
    
    config_content = f'''# Configuración de ubicación de la pastelería

PASTELERIA_CONFIG = {
    {
    'direccion': '{direccion}',
    'telefono': '{telefono}',
    'whatsapp': '{whatsapp}',
    'horario_lunes_viernes': '{horario_lun_vie}',
    'horario_sabado': '{horario_sabado}',
    'email': '{email_contacto}',
}
}