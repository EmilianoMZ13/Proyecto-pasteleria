from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from pedidos.models import Pedido
from menu.models import Pastel
from menu.models import Categoria
from inventario.models import MateriaPrima
from django.db import models
from django.contrib import messages
from django.contrib.auth import authenticate, login
from .models import Usuario, Cliente
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.contrib.auth import logout as auth_logout
from django.shortcuts import redirect
from django.urls import reverse

def es_repostero(user):
    return user.is_authenticated and user.tipo_usuario == 'repostero'

def es_recepcionista(user):
    return user.is_authenticated and user.tipo_usuario == 'recepcionista'

def es_cliente(user):
    return user.is_authenticated and user.tipo_usuario == 'cliente'

def registro_cliente(request):
    if request.user.is_authenticated:
        return redirect('dashboard_cliente')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        password_confirm = request.POST.get('password_confirm', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()
        
        errors = []
        
        if not username:
            errors.append('El nombre de usuario es requerido.')
        elif Usuario.objects.filter(username=username).exists():
            errors.append('Este nombre de usuario ya está en uso.')
        
        if not email:
            errors.append('El correo electrónico es requerido.')
        elif Usuario.objects.filter(email=email).exists():
            errors.append('Este correo electrónico ya está registrado.')
        
        if not password:
            errors.append('La contraseña es requerida.')
        elif len(password) < 6:
            errors.append('La contraseña debe tener al menos 6 caracteres.')
        
        if password != password_confirm:
            errors.append('Las contraseñas no coinciden.')
        
        if not first_name:
            errors.append('El nombre es requerido.')
        
        if not last_name:
            errors.append('El apellido es requerido.')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'registration/registro.html')
        
        usuario = Usuario.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            tipo_usuario='cliente',
            telefono=telefono,
            direccion=direccion
        )
        
        Cliente.objects.create(usuario=usuario)
        
        usuario = authenticate(username=username, password=password)
        if usuario:
            login(request, usuario)
            messages.success(request, '¡Bienvenido! Tu cuenta ha sido creada exitosamente.')
            return redirect('dashboard_cliente')
        else:
            messages.error(request, 'Error al iniciar sesión. Por favor, intenta nuevamente.')
            return redirect('login')
    
    return render(request, 'registration/registro.html')

@login_required
@user_passes_test(es_repostero)
def dashboard_repostero(request):
    pedidos_en_preparacion = Pedido.objects.filter(
        estado__in=['confirmado', 'en_preparacion']
    ).order_by('fecha_entrega')
    
    materias_primas_bajas = MateriaPrima.objects.filter(
        cantidad_actual__lte=models.F('cantidad_minima')
    )
    
    context = {
        'usuario': request.user,
        'pedidos_en_preparacion': pedidos_en_preparacion,
        'materias_primas_bajas': materias_primas_bajas,
        'mostrar_navbar': True,
    }
    return render(request, 'dashboard/repostero.html', context)

@login_required
@user_passes_test(es_recepcionista)
def dashboard_recepcionista(request):
    pedidos_por_entregar = Pedido.objects.filter(
        estado='listo'
    ).order_by('fecha_entrega')
    
    pedidos_hoy = Pedido.objects.filter(
        fecha_entrega__date=timezone.now().date()
    )
    
    pasteles_disponibles = Pastel.objects.filter(activo=True)
    
    context = {
        'usuario': request.user,
        'pedidos_por_entregar': pedidos_por_entregar,
        'pedidos_hoy': pedidos_hoy,
        'pasteles_disponibles': pasteles_disponibles,
        'mostrar_navbar': True,
    }
    return render(request, 'dashboard/recepcionista.html', context)

@login_required
@user_passes_test(es_cliente)
def dashboard_cliente(request):
    pedidos_cliente = Pedido.objects.filter(
        cliente__usuario=request.user
    ).order_by('-fecha_pedido')
    
    categoria_id = request.GET.get('categoria')
    search_q = request.GET.get('q')
    pasteles_qs = Pastel.objects.filter(activo=True)
    if categoria_id:
        pasteles_qs = pasteles_qs.filter(categoria_id=categoria_id)
    if search_q:
        pasteles_qs = pasteles_qs.filter(nombre__icontains=search_q)
    pasteles_disponibles = pasteles_qs

    categorias = Categoria.objects.filter(activa=True)
    
    try:
        cliente = Cliente.objects.get(usuario=request.user)
    except Cliente.DoesNotExist:
        cliente = None
    
    context = {
        'usuario': request.user,
        'cliente': cliente,
        'pedidos_cliente': pedidos_cliente,
        'pasteles_disponibles': pasteles_disponibles,
        'categorias': categorias,
        'mostrar_navbar': True,
    }

    if request.GET.get('ajax') == '1' or request.headers.get('Accept') == 'application/json':
        return render(request, 'dashboard/partials/pedidos_list.html', context)

    return render(request, 'dashboard/cliente.html', context)


def logout_and_redirect(request):
    user_type = None
    is_admin = request.user.is_staff or request.user.is_superuser if request.user.is_authenticated else False
    
    if request.user.is_authenticated:
        user_type = getattr(request.user, 'tipo_usuario', None)
    
    auth_logout(request)
    
    if is_admin:
        return redirect(reverse('admin:login'))
    elif user_type == 'cliente':
        return redirect('login_cliente')
    elif user_type in ('recepcionista', 'repostero'):
        return redirect('login_personal')
    else:
        return redirect('login')


@login_required
@user_passes_test(es_recepcionista)
def crear_pedido_recepcionista(request):
    if request.method == 'POST':
        from datetime import datetime
        from menu.models import Pastel
        from pedidos.models import Pedido, DetallePedido
        
        try:
            pastel_id = request.POST.get('pastel_id')
            cantidad = int(request.POST.get('cantidad', 1))
            nombre_receptor = request.POST.get('nombre_receptor', '').strip()
            telefono_entrega = request.POST.get('telefono_entrega', '').strip()
            tipo_entrega = request.POST.get('tipo_entrega', 'domicilio')
            direccion_entrega = request.POST.get('direccion_entrega', '').strip()
            fecha_entrega_str = request.POST.get('fecha_entrega', '')
            notas = request.POST.get('notas', '').strip()
            
            pastel = Pastel.objects.get(id=pastel_id, activo=True)
            
            cliente_obj = None
            try:
                usuario_cliente = Usuario.objects.get(
                    first_name__icontains=nombre_receptor.split()[0] if nombre_receptor else '',
                    tipo_usuario='cliente'
                )
                cliente_obj = Cliente.objects.get(usuario=usuario_cliente)
            except (Usuario.DoesNotExist, Cliente.DoesNotExist, IndexError):
                messages.warning(request, f'No se encontró cliente con nombre "{nombre_receptor}". Contacta al administrador.')
                return redirect('dashboard_recepcionista')
            
            fecha_entrega = datetime.fromisoformat(fecha_entrega_str)
            
            pedido = Pedido.objects.create(
                cliente=cliente_obj,
                fecha_entrega=fecha_entrega,
                estado='confirmado',  # Creado por recepcionista, ya está confirmado
                creado_por=request.user,
                tipo_entrega=tipo_entrega,
                nombre_receptor=nombre_receptor,
                telefono_entrega=telefono_entrega,
                direccion_entrega=direccion_entrega if tipo_entrega == 'domicilio' else '',
                notas=notas
            )
            
            detalle = DetallePedido.objects.create(
                pedido=pedido,
                pastel=pastel,
                cantidad=cantidad,
                precio_unitario=pastel.precio
            )
            
            pedido.total = pedido.calcular_total()
            pedido.save()
            
            messages.success(request, f'Pedido #{pedido.numero_pedido} creado exitosamente para {nombre_receptor}.')
            return redirect('dashboard_recepcionista')
            
        except Pastel.DoesNotExist:
            messages.error(request, 'El pastel seleccionado no existe o no está disponible.')
        except ValueError as e:
            messages.error(request, f'Error en los datos ingresados: {str(e)}')
        except Exception as e:
            messages.error(request, f'Error al crear el pedido: {str(e)}')
        
        return redirect('dashboard_recepcionista')
    
    return redirect('dashboard_recepcionista')



class LoginClienteView(LoginView):
    template_name = 'registration/login_cliente.html'
    redirect_authenticated_user = False
    
    def get_success_url(self):
        if self.request.user.tipo_usuario == 'cliente':
            return reverse_lazy('dashboard_cliente')
        messages.warning(self.request, 'No tienes permisos de cliente. Accede con la cuenta apropiada.')
        return reverse_lazy('login_cliente')

    def form_invalid(self, form):
        messages.error(self.request, 'Usuario o contraseña incorrectos.')
        return super().form_invalid(form)


class LoginPersonalView(LoginView):
    template_name = 'registration/login_personal.html'
    redirect_authenticated_user = False
    
    def get_success_url(self):
        if self.request.user.tipo_usuario == 'recepcionista':
            return reverse_lazy('dashboard_recepcionista')
        elif self.request.user.tipo_usuario == 'repostero':
            return reverse_lazy('dashboard_repostero')
        else:
            messages.warning(self.request, 'No tienes permisos como personal. Accede con la cuenta apropiada.')
            return reverse_lazy('login_personal')

    def form_invalid(self, form):
        messages.error(self.request, 'Usuario o contraseña incorrectos.')
        return super().form_invalid(form)


class LoginRedirectView(LoginView):
    
    def get(self, request, *args, **kwargs):
        next_url = request.GET.get('next', '')
        
        if 'admin' in next_url:
            return redirect('admin:login' + ('?' + request.GET.urlencode() if request.GET else ''))
        
        if 'repostero' in next_url or 'recepcionista' in next_url:
            return redirect('login_personal' + ('?' + request.GET.urlencode() if request.GET else ''))
        
        return super().get(request, *args, **kwargs)
    
    template_name = 'registration/login_cliente.html'
    redirect_authenticated_user = False
    
    def get_success_url(self):
        if self.request.user.tipo_usuario == 'cliente':
            return reverse_lazy('dashboard_cliente')
        messages.warning(self.request, 'No tienes permisos de cliente. Accede con la cuenta apropiada.')
        return reverse_lazy('login')


class LogoutCustomView(LogoutView):
    def get_next_page(self):
        if self.request.user.is_staff or self.request.user.is_superuser:
            return reverse_lazy('admin:login')
        return super().get_next_page()


class AdminLoginView(LoginView):
    template_name = 'admin/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('admin:index')
