from menu.models import Pastel
from django.core.exceptions import ValidationError
import re


def validar_cantidad_carrito(pastel_id, cantidad):
    try:
        pastel = Pastel.objects.get(pk=pastel_id)
    except Pastel.DoesNotExist:
        return {'valid': False, 'message': 'Pastel no encontrado'}
    
    if not pastel.activo:
        return {'valid': False, 'message': 'Pastel no disponible'}
    
    if cantidad < 1:
        return {'valid': False, 'message': 'Cantidad debe ser mayor a 0'}
    
    if cantidad > 10:
        return {'valid': False, 'message': 'Máximo 10 unidades por pedido'}
    
    return {'valid': True, 'message': 'OK'}


def validar_carrito_completo(cart_dict):
    errors = []
    for pastel_id, cantidad in cart_dict.items():
        result = validar_cantidad_carrito(pastel_id, cantidad)
        if not result['valid']:
            errors.append(f"Pastel ID {pastel_id}: {result['message']}")
    
    return {'valid': len(errors) == 0, 'errors': errors}


def validar_telefono(telefono):
    if not telefono:
        return {'valid': False, 'message': 'Teléfono de contacto es requerido.'}
    telefono = telefono.strip()
    pattern = re.compile(r'^[\+\d][\d \-\(\)]+$')
    if not pattern.match(telefono) or len(re.sub(r"\D", "", telefono)) < 7:
        return {'valid': False, 'message': 'Teléfono inválido. Incluye código de país si aplica.'}
    return {'valid': True, 'message': 'OK'}


def validar_datos_envio(nombre, telefono, direccion):
    errors = []
    if not nombre or not nombre.strip():
        errors.append('Nombre del receptor es requerido.')
    tel_res = validar_telefono(telefono)
    if not tel_res['valid']:
        errors.append(tel_res['message'])
    if not direccion or len(direccion.strip()) < 10:
        errors.append('Dirección demasiado corta. Incluye calle, número y ciudad.')
    return {'valid': len(errors) == 0, 'errors': errors}
