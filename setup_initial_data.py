import os
import django
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pasteleria_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from menu.models import Categoria, Pastel
from inventario.models import MateriaPrima
from usuarios.models import Cliente

def crear_datos_iniciales():
    User = get_user_model()
    
    print("=" * 50)
    print("INICIANDO CONFIGURACIÓN INICIAL DEL SISTEMA")
    print("=" * 50)
    
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@pasteleria.com',
            password='admin123',
            first_name='Administrador',
            last_name='Sistema',
            tipo_usuario='admin',
            telefono='1234567890',
            direccion='Dirección de la pastelería'
        )
        print(" Usuario administrador creado:")
        print(f"   Usuario: admin")
        print(f"   Password: admin123")
        print(f"   Email: admin@pasteleria.com")
    else:
        print("  Usuario administrador ya existe")
    
    usuarios_ejemplo = [
        {
            'username': 'cliente_ejemplo',
            'email': 'cliente@ejemplo.com',
            'password': 'cliente123',
            'first_name': 'Juan',
            'last_name': 'Pérez',
            'tipo_usuario': 'cliente',
            'telefono': '5551234567',
            'direccion': 'Calle Ejemplo 123',
            'is_staff': False
        },
        {
            'username': 'repostero1',
            'email': 'repostero@pasteleria.com',
            'password': 'repostero123',
            'first_name': 'María',
            'last_name': 'González',
            'tipo_usuario': 'repostero',
            'telefono': '5557890123',
            'direccion': 'Calle Hornos 456',
            'is_staff': True
        },
        {
            'username': 'recepcionista1',
            'email': 'recepcion@pasteleria.com',
            'password': 'recepcion123',
            'first_name': 'Carlos',
            'last_name': 'Ramírez',
            'tipo_usuario': 'recepcionista',
            'telefono': '5554567890',
            'direccion': 'Calle Mostrador 789',
            'is_staff': True
        }
    ]

    for datos_usuario in usuarios_ejemplo:
        if not User.objects.filter(username=datos_usuario['username']).exists():
            usuario = User.objects.create_user(
                username=datos_usuario['username'],
                email=datos_usuario['email'],
                password=datos_usuario['password'],
                first_name=datos_usuario['first_name'],
                last_name=datos_usuario['last_name'],
                tipo_usuario=datos_usuario['tipo_usuario'],
                telefono=datos_usuario['telefono'],
                direccion=datos_usuario['direccion']
            )
            usuario.is_staff = datos_usuario['is_staff']
            usuario.save()

            if datos_usuario['tipo_usuario'] == 'cliente':
                Cliente.objects.create(
                    usuario=usuario,
                    preferencias='Chocolate, Vainilla',
                    historial_pedidos=0
                )
            
            print(f" Usuario {datos_usuario['tipo_usuario']} creado:")
            print(f"   Usuario: {datos_usuario['username']}")
            print(f"   Password: {datos_usuario['password']}")
        else:
            print(f"  Usuario {datos_usuario['username']} ya existe")
    
    categorias_data = [
        ('Pasteles de Cumpleaños', 'Pasteles decorados para celebraciones de cumpleaños'),
        ('Pasteles de Bodas', 'Pasteles elegantes para bodas y eventos formales'),
        ('Postres Individuales', 'Porciones individuales y cupcakes'),
        ('Pasteles Especiales', 'Pasteles temáticos y personalizados'),
    ]
    
    categorias_creadas = []
    for nombre, descripcion in categorias_data:
        categoria, created = Categoria.objects.get_or_create(
            nombre=nombre,
            defaults={'descripcion': descripcion, 'activa': True}
        )
        if created:
            categorias_creadas.append(nombre)
            print(f" Categoría '{nombre}' creada")
        else:
            print(f"  Categoría '{nombre}' ya existe")
    
    if categorias_creadas:
        pasteles_data = [
            {
                'nombre': 'Pastel de Chocolate Clásico',
                'descripcion': 'Delicioso pastel de chocolate con relleno de ganache',
                'categoria': Categoria.objects.get(nombre='Pasteles de Cumpleaños'),
                'sabor': 'Chocolate',
                'tamaño': 'mediano',
                'precio_base': 450.00,
                'decoraciones_disponibles': 'Fondant, Crema, Frutas, Figuras',
                'tiempo_preparacion': 24,
                'activo': True
            },
            {
                'nombre': 'Red Velvet',
                'descripcion': 'Pastel aterciopelado rojo con frosting de queso crema',
                'categoria': Categoria.objects.get(nombre='Pasteles de Bodas'),
                'sabor': 'Vainilla',
                'tamaño': 'grande',
                'precio_base': 800.00,
                'decoraciones_disponibles': 'Flores, Fondant, Perlas',
                'tiempo_preparacion': 48,
                'activo': True
            },
            {
                'nombre': 'Tres Leches',
                'descripcion': 'Esponjoso pastel remojado en mezcla de tres leches',
                'categoria': Categoria.objects.get(nombre='Pasteles de Cumpleaños'),
                'sabor': 'Vainilla',
                'tamaño': 'chico',
                'precio_base': 280.00,
                'decoraciones_disponibles': 'Crema, Frutas, Nueces',
                'tiempo_preparacion': 12,
                'activo': True
            }
        ]
        
        for datos_pastel in pasteles_data:
            pastel, created = Pastel.objects.get_or_create(
                nombre=datos_pastel['nombre'],
                defaults=datos_pastel
            )
            if created:
                print(f" Pastel '{datos_pastel['nombre']}' creado - ${datos_pastel['precio_base']}")
            else:
                print(f"  Pastel '{datos_pastel['nombre']}' ya existe")
    
    materias_data = [
        {
            'nombre': 'Harina de Trigo',
            'descripcion': 'Harina para repostería',
            'unidad_medida': 'kg',
            'cantidad_actual': 50.000,
            'cantidad_minima': 10.000,
            'precio_unitario': 15.50,
            'proveedor': 'Proveedor A',
            'activo': True
        },
        {
            'nombre': 'Azúcar Refinada',
            'descripcion': 'Azúcar blanca refinada',
            'unidad_medida': 'kg',
            'cantidad_actual': 30.000,
            'cantidad_minima': 5.000,
            'precio_unitario': 22.00,
            'proveedor': 'Proveedor B',
            'activo': True
        },
        {
            'nombre': 'Chocolate Amargo',
            'descripcion': 'Chocolate para repostería',
            'unidad_medida': 'kg',
            'cantidad_actual': 15.000,
            'cantidad_minima': 3.000,
            'precio_unitario': 180.00,
            'proveedor': 'Proveedor C',
            'activo': True
        },
        {
            'nombre': 'Huevo',
            'descripcion': 'Huevo grade A',
            'unidad_medida': 'pz',
            'cantidad_actual': 200.000,
            'cantidad_minima': 50.000,
            'precio_unitario': 3.50,
            'proveedor': 'Proveedor D',
            'activo': True
        }
    ]
    
    for datos_materia in materias_data:
        materia, created = MateriaPrima.objects.get_or_create(
            nombre=datos_materia['nombre'],
            defaults=datos_materia
        )
        if created:
            print(f" Materia prima '{datos_materia['nombre']}' creada - {datos_materia['cantidad_actual']} {datos_materia['unidad_medida']}")
        else:
            print(f"  Materia prima '{datos_materia['nombre']}' ya existe")
    
    print("=" * 50)
    print(" CONFIGURACIÓN INICIAL COMPLETADA EXITOSAMENTE!")
    print("=" * 50)
    print("\n RESUMEN DE ACCESOS:")
    print("   Admin: http://localhost:8000/admin/")
    print("   Usuario: admin")
    print("   Password: admin123")
    print("\n   Cliente ejemplo:")
    print("   Usuario: cliente_ejemplo")
    print("   Password: cliente123")
    print("\n¡Ahora puedes ejecutar: python manage.py runserver")

if __name__ == '__main__':
    crear_datos_iniciales()