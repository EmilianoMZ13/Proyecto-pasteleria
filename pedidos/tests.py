from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from menu.models import Categoria, Pastel
from usuarios.models import Cliente
from pedidos.models import Pedido, DetallePedido
from pedidos.validators import validar_cantidad_carrito, validar_carrito_completo

User = get_user_model()


class ValidatorsTestCase(TestCase):
    
    def setUp(self):
        self.categoria = Categoria.objects.create(
            nombre='Test',
            descripcion='Test',
            activa=True
        )
        self.pastel = Pastel.objects.create(
            nombre='Test Cake',
            descripcion='Test cake',
            categoria=self.categoria,
            sabor='Chocolate',
            tamaño='mediano',
            precio_base=100.00,
            decoraciones_disponibles='Test',
            tiempo_preparacion=24,
            activo=True
        )
    
    def test_validar_cantidad_carrito_valida(self):
        result = validar_cantidad_carrito(self.pastel.id, 5)
        self.assertTrue(result['valid'])
        self.assertEqual(result['message'], 'OK')
    
    def test_validar_cantidad_carrito_pastel_no_existe(self):
        result = validar_cantidad_carrito(9999, 1)
        self.assertFalse(result['valid'])
    
    def test_validar_cantidad_carrito_cantidad_cero(self):
        result = validar_cantidad_carrito(self.pastel.id, 0)
        self.assertFalse(result['valid'])
    
    def test_validar_cantidad_carrito_cantidad_excesiva(self):
        result = validar_cantidad_carrito(self.pastel.id, 11)
        self.assertFalse(result['valid'])
    
    def test_validar_carrito_completo(self):
        cart = {str(self.pastel.id): 3}
        result = validar_carrito_completo(cart)
        self.assertTrue(result['valid'])


class CartWorkflowTestCase(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='test_cliente',
            password='test123',
            tipo_usuario='cliente',
            first_name='Test',
            last_name='User'
        )
        self.cliente = Cliente.objects.create(usuario=self.user)
        
        self.categoria = Categoria.objects.create(
            nombre='Test',
            descripcion='Test',
            activa=True
        )
        self.pastel = Pastel.objects.create(
            nombre='Test Cake',
            descripcion='Test cake',
            categoria=self.categoria,
            sabor='Chocolate',
            tamaño='mediano',
            precio_base=100.00,
            decoraciones_disponibles='Test',
            tiempo_preparacion=24,
            activo=True
        )
        
        self.client = Client()
    
    def test_add_to_cart(self):
        self.client.login(username='test_cliente', password='test123')
        response = self.client.post(reverse('cart_add'), {
            'pastel_id': self.pastel.id,
            'cantidad': 2
        })
        self.assertEqual(response.status_code, 302)  
        self.assertIn('cart_items', self.client.session)
        self.assertEqual(self.client.session['cart_items'][str(self.pastel.id)], 2)
    
    def test_view_cart(self):
        self.client.login(username='test_cliente', password='test123')
        self.client.post(reverse('cart_add'), {
            'pastel_id': self.pastel.id,
            'cantidad': 1
        })
        response = self.client.get(reverse('cart_view'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Cake')
    
    def test_remove_cart_item(self):
        self.client.login(username='test_cliente', password='test123')
        self.client.post(reverse('cart_add'), {
            'pastel_id': self.pastel.id,
            'cantidad': 1
        })
        response = self.client.post(reverse('cart_remove'), {
            'pastel_id': self.pastel.id
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.client.session['cart_items']), 0)
    
    def test_cart_checkout_creates_order(self):
        self.client.login(username='test_cliente', password='test123')
        self.client.post(reverse('cart_add'), {
            'pastel_id': self.pastel.id,
            'cantidad': 2
        })
        
        initial_count = Pedido.objects.count()
        response = self.client.post(reverse('cart_checkout'), {
            'fecha_entrega': '2025-12-20T14:00'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Pedido.objects.count() > initial_count)
        
        pedido = Pedido.objects.latest('id')
        self.assertEqual(pedido.cliente, self.cliente)
        self.assertEqual(pedido.items.count(), 1)
        self.assertEqual(pedido.items.first().cantidad, 2)
        self.assertEqual(pedido.total, 200.00) 


class PedidoCreationTestCase(TestCase):
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='test_cliente2',
            password='test123',
            tipo_usuario='cliente',
            first_name='Test',
            last_name='User'
        )
        self.cliente = Cliente.objects.create(usuario=self.user)
        
        self.categoria = Categoria.objects.create(
            nombre='Test',
            descripcion='Test',
            activa=True
        )
        self.pastel = Pastel.objects.create(
            nombre='Test Cake',
            descripcion='Test cake',
            categoria=self.categoria,
            sabor='Chocolate',
            tamaño='mediano',
            precio_base=150.00,
            decoraciones_disponibles='Test',
            tiempo_preparacion=24,
            activo=True
        )
        
        self.client = Client()
    
    def test_crear_pedido_direct(self):
        self.client.login(username='test_cliente2', password='test123')
        response = self.client.post(reverse('crear_pedido'), {
            'pastel_id': self.pastel.id,
            'cantidad': 1
        })
        
        self.assertEqual(response.status_code, 302)
        
        pedido = Pedido.objects.latest('id')
        self.assertEqual(pedido.cliente, self.cliente)
        self.assertEqual(pedido.total, 150.00)
