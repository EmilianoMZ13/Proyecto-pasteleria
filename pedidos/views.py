from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import models
from .models import Pedido
from menu.models import Pastel
from inventario.models import MateriaPrima
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from pedidos.models import DetallePedido
from usuarios.models import Cliente
from django.http import JsonResponse
from .validators import validar_cantidad_carrito, validar_carrito_completo, validar_datos_envio
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.shortcuts import get_object_or_404

CART_SESSION_KEY = 'cart_items'

@login_required
def dashboard(request):
    pedidos_hoy = Pedido.objects.filter(
        fecha_pedido__date=timezone.now().date()
    ).count()
    
    pedidos_pendientes = Pedido.objects.filter(
        estado__in=['pendiente', 'confirmado', 'en_preparacion']
    ).count()
    
    pasteles_activos = Pastel.objects.filter(activo=True).count()
    
    materias_primas_bajas = MateriaPrima.objects.filter(
         cantidad_actual__lte= models.F('cantidad_minima')
    ).count()
    
    context = {
        'pedidos_hoy': pedidos_hoy,
        'pedidos_pendientes': pedidos_pendientes,
        'pasteles_activos': pasteles_activos,
        'materias_primas_bajas': materias_primas_bajas,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
@require_POST
def crear_pedido(request):
    pastel_id = request.POST.get('pastel_id')
    cantidad = int(request.POST.get('cantidad', 1))
    pastel = get_object_or_404(Pastel, pk=pastel_id, activo=True)

    cliente_obj = None
    try:
        cliente_obj = Cliente.objects.get(usuario=request.user)
    except Cliente.DoesNotExist:
        return redirect('dashboard_cliente')

    pedido = Pedido.objects.create(
        cliente=cliente_obj,
        fecha_entrega=timezone.now(),
        estado='pendiente',
        total=0,
        creado_por=request.user
    )

    detalle = DetallePedido.objects.create(
        pedido=pedido,
        pastel=pastel,
        cantidad=cantidad,
        precio_unitario=pastel.precio,
    )

    pedido.total = pedido.calcular_total()
    pedido.save()

    return redirect(reverse('pagos:seleccionar_metodo', args=[pedido.id]))


@login_required
@require_POST
def add_to_cart(request):
    pastel_id = request.POST.get('pastel_id')
    cantidad = int(request.POST.get('cantidad', 1))
    
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    validation = validar_cantidad_carrito(pastel_id, cantidad)
    if not validation['valid']:
        if is_ajax:
            return JsonResponse({'ok': False, 'message': validation['message']}, status=400)
        return redirect('dashboard_cliente')
    
    pastel = get_object_or_404(Pastel, pk=pastel_id, activo=True)

    cart = request.session.get(CART_SESSION_KEY, {})
    cart[str(pastel.id)] = cart.get(str(pastel.id), 0) + cantidad
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True

    if is_ajax:
        return JsonResponse({'ok': True, 'cart_count': sum(cart.values())})

    return redirect('dashboard_cliente')


@login_required
@require_POST
def update_cart_item(request):
    pastel_id = request.POST.get('pastel_id')
    cantidad = int(request.POST.get('cantidad', 1))
    
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    cart = request.session.get(CART_SESSION_KEY, {})
    if cantidad <= 0:
        cart.pop(str(pastel_id), None)
    else:
        cart[str(pastel_id)] = cantidad
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True
    
    if is_ajax:
        return JsonResponse({'ok': True})
    
    return redirect('cart_view')


@login_required
@require_POST
def remove_cart_item(request):
    pastel_id = request.POST.get('pastel_id')
    
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    cart = request.session.get(CART_SESSION_KEY, {})
    cart.pop(str(pastel_id), None)
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True
    
    if is_ajax:
        return JsonResponse({'ok': True})
    
    return redirect('cart_view')


@login_required
def view_cart(request):
    cart = request.session.get(CART_SESSION_KEY, {})
    items = []
    total = 0
    for pid, qty in cart.items():
        try:
            pastel = Pastel.objects.get(pk=pid)
        except Pastel.DoesNotExist:
            continue
        subtotal = pastel.precio * qty
        items.append({'pastel': pastel, 'cantidad': qty, 'subtotal': subtotal})
        total += subtotal

    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'count': sum(cart.values())})

    return render(request, 'pedidos/cart.html', {'items': items, 'total': total, 'mostrar_navbar': True})


@login_required
def cart_checkout(request):
    cart = request.session.get(CART_SESSION_KEY, {})
    if not cart:
        return redirect('dashboard_cliente')

    cart_validation = validar_carrito_completo(cart)
    if not cart_validation['valid']:
        from django.contrib import messages
        for error in cart_validation['errors']:
            messages.error(request, error)
        return redirect('cart_view')

    try:
        cliente_obj = Cliente.objects.get(usuario=request.user)
    except Cliente.DoesNotExist:
        return redirect('dashboard_cliente')

    fecha_entrega_str = request.POST.get('fecha_entrega')
    if not fecha_entrega_str:
        fecha_entrega = timezone.now() + timezone.timedelta(days=1)
    else:
        try:
            from datetime import datetime
            fecha_entrega = datetime.fromisoformat(fecha_entrega_str)
            fecha_entrega = timezone.make_aware(fecha_entrega) if timezone.is_naive(fecha_entrega) else fecha_entrega
        except:
            fecha_entrega = timezone.now() + timezone.timedelta(days=1)

    tipo_entrega = request.POST.get('tipo_entrega', 'domicilio')
    nombre_receptor = request.POST.get('nombre_receptor', '')
    telefono_entrega = request.POST.get('telefono_entrega', '')
    direccion_entrega = request.POST.get('direccion_entrega', '')
    hora_recogida = request.POST.get('hora_recogida', '')

    if tipo_entrega == 'domicilio':
        envio_val = validar_datos_envio(nombre_receptor, telefono_entrega, direccion_entrega)
        if not envio_val['valid']:
            from django.contrib import messages
            for err in envio_val['errors']:
                messages.error(request, err)
            return redirect('cart_view')

    pedido = Pedido.objects.create(
        cliente=cliente_obj,
        fecha_entrega=fecha_entrega,
        estado='pendiente',
        total=0,
        creado_por=request.user,
        tipo_entrega=tipo_entrega,
        nombre_receptor=nombre_receptor,
        telefono_entrega=telefono_entrega,
        direccion_entrega=direccion_entrega,
        hora_recogida=hora_recogida if hora_recogida else None,
    )

    for pid, qty in cart.items():
        pastel = Pastel.objects.get(pk=pid)
        DetallePedido.objects.create(
            pedido=pedido,
            pastel=pastel,
            cantidad=qty,
            precio_unitario=pastel.precio,
        )

    pedido.total = pedido.calcular_total()
    pedido.save()

    request.session[CART_SESSION_KEY] = {}
    request.session.modified = True

    return redirect(reverse('pagos:seleccionar_metodo', args=[pedido.id]))


@login_required
def pedido_partial(request, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)
    html = render_to_string('dashboard/partials/pedido_detail.html', {'pedido': pedido, 'request': request})
    return JsonResponse({'html': html})


@login_required
def pedido_json(request, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id, cliente__usuario=request.user)
    items = []
    for it in pedido.items.all():
        items.append({'nombre': it.pastel.nombre, 'cantidad': it.cantidad, 'precio_unitario': float(it.precio_unitario), 'subtotal': float(it.subtotal)})
    data = {
        'numero_pedido': pedido.numero_pedido,
        'fecha_pedido': pedido.fecha_pedido.isoformat(),
        'fecha_entrega': pedido.fecha_entrega.isoformat(),
        'estado': pedido.get_estado_display(),
        'total': float(pedido.total),
        'tipo_entrega': pedido.tipo_entrega,
        'items': items,
    }
    return JsonResponse(data)


@login_required
@require_POST
def marcar_pedido_listo(request, pedido_id):
    if not getattr(request.user, 'tipo_usuario', None) == 'repostero':
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden('No tienes permisos para realizar esta acción.')

    try:
        pedido = get_object_or_404(Pedido, pk=pedido_id)
        pedido.estado = 'listo'
        pedido.save()
        messages.success(request, f'Pedido #{pedido.numero_pedido or pedido.id} marcado como listo.')
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.headers.get('Accept') == 'application/json':
            return JsonResponse({'ok': True, 'pedido_id': pedido.id, 'estado': pedido.estado})
        return redirect('dashboard_repostero')
    except Exception as e:
        messages.error(request, f'Error al marcar el pedido como listo: {str(e)}')
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.headers.get('Accept') == 'application/json':
            return JsonResponse({'ok': False, 'error': str(e)}, status=500)
        return redirect('dashboard_repostero')