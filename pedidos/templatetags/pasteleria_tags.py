from django import template
from pedidos.models import Tienda

register = template.Library()

@register.simple_tag
def get_tienda():
    try:
        return Tienda.objects.first()
    except:
        return None
