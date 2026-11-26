import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.usuarios.models import Usuario
from apps.catalogo.models import Categoria, Producto, Reseña
from apps.ordenes.models import Orden, ItemOrden


class Command(BaseCommand):
    help = 'Pobla la base de datos con datos de prueba realistas'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Iniciando población de datos...'))

        # 1. Limpiar datos existentes (opcional, para evitar duplicados)
        self.stdout.write('Limpiando base de datos...')
        Orden.objects.all().delete()
        Reseña.objects.all().delete()
        Producto.objects.all().delete()
        Categoria.objects.all().delete()
        # No borramos usuarios para no perder el superusuario, 
        # pero borramos los que crearemos aquí
        Usuario.objects.filter(username__in=['vendedor1', 'vendedor2', 'cliente1', 'cliente2']).delete()

        # 2. Crear Usuarios
        self.stdout.write('Creando usuarios...')
        admin_user = Usuario.objects.filter(username='admin').first()
        
        vendedor1 = Usuario.objects.create_user(
            username='vendedor1', password='password123', rol='vendedor',
            email='vendedor1@tecnomarket.pe', first_name='TechStore'
        )
        vendedor2 = Usuario.objects.create_user(
            username='vendedor2', password='password123', rol='vendedor',
            email='vendedor2@tecnomarket.pe', first_name='GadgetsPeru'
        )
        cliente1 = Usuario.objects.create_user(
            username='cliente1', password='password123', rol='cliente',
            email='cliente1@gmail.com', first_name='Juan'
        )

        # 3. Crear Categorías
        self.stdout.write('Creando categorías...')
        cat_laptops, _ = Categoria.objects.get_or_create(nombre='Laptops', descripcion='Computadoras portátiles')
        cat_smartphones, _ = Categoria.objects.get_or_create(nombre='Smartphones', descripcion='Teléfonos móviles')
        cat_accesorios, _ = Categoria.objects.get_or_create(nombre='Accesorios', descripcion='Periféricos y complementos')

        # 4. Crear Productos
        self.stdout.write('Creando productos...')
        productos_data = [
            # Laptops
            {'sku': 'LAP-001', 'nombre': 'Laptop Gamer ASUS ROG', 'marca': 'ASUS', 'categoria': cat_laptops, 'vendedor': vendedor1, 'precio': 4500.00, 'stock': 15, 'descuento_porcentaje': 10},
            {'sku': 'LAP-002', 'nombre': 'MacBook Pro M3', 'marca': 'Apple', 'categoria': cat_laptops, 'vendedor': vendedor1, 'precio': 8500.00, 'stock': 5, 'descuento_porcentaje': 0},
            {'sku': 'LAP-003', 'nombre': 'Lenovo IdeaPad 3', 'marca': 'Lenovo', 'categoria': cat_laptops, 'vendedor': vendedor2, 'precio': 2200.00, 'stock': 30, 'descuento_porcentaje': 5},
            # Smartphones
            {'sku': 'SMA-001', 'nombre': 'iPhone 15 Pro Max', 'marca': 'Apple', 'categoria': cat_smartphones, 'vendedor': vendedor2, 'precio': 5800.00, 'stock': 10, 'descuento_porcentaje': 0},
            {'sku': 'SMA-002', 'nombre': 'Samsung Galaxy S24 Ultra', 'marca': 'Samsung', 'categoria': cat_smartphones, 'vendedor': vendedor1, 'precio': 5200.00, 'stock': 8, 'descuento_porcentaje': 8},
            {'sku': 'SMA-003', 'nombre': 'Xiaomi 14', 'marca': 'Xiaomi', 'categoria': cat_smartphones, 'vendedor': vendedor2, 'precio': 2800.00, 'stock': 0, 'descuento_porcentaje': 0}, # Agotado
            # Accesorios
            {'sku': 'ACC-001', 'nombre': 'Mouse Logitech MX Master 3', 'marca': 'Logitech', 'categoria': cat_accesorios, 'vendedor': vendedor1, 'precio': 350.00, 'stock': 50, 'descuento_porcentaje': 15},
            {'sku': 'ACC-002', 'nombre': 'Teclado Mecánico Redragon', 'marca': 'Redragon', 'categoria': cat_accesorios, 'vendedor': vendedor2, 'precio': 200.00, 'stock': 25, 'descuento_porcentaje': 0},
        ]

        for p_data in productos_data:
            Producto.objects.get_or_create(
                sku=p_data['sku'],
                defaults={
                    'nombre': p_data['nombre'],
                    'descripcion': f"Excelente {p_data['nombre']} para todo tipo de tareas.",
                    'marca': p_data['marca'],
                    'categoria': p_data['categoria'],
                    'vendedor': p_data['vendedor'],
                    'precio': p_data['precio'],
                    'stock': p_data['stock'],
                    'descuento_porcentaje': p_data['descuento_porcentaje'],
                    'especificaciones': {'Procesador': 'Intel Core i7', 'RAM': '16GB', 'Almacenamiento': '512GB SSD'}
                }
            )

        # 5. Crear una Orden de prueba para permitir una Reseña
        self.stdout.write('Creando orden de prueba y reseñas...')
        prod_resena = Producto.objects.get(sku='LAP-001')
        
        orden = Orden.objects.create(
            usuario=cliente1,
            direccion_envio='Av. Arequipa 123, Lima',
            metodo_pago='culqi',
            estado='entregada',
            subtotal=4050.00, # precio con descuento
            impuestos=729.00,
            total=4779.00
        )
        
        ItemOrden.objects.create(
            orden=orden,
            producto=prod_resena,
            nombre_producto=prod_resena.nombre,
            precio_unitario=prod_resena.precio_con_descuento,
            cantidad=1,
            subtotal=4050.00
        )

        # 6. Crear Reseña (el cliente ya compró la laptop)
        Reseña.objects.create(
            usuario=cliente1,
            producto=prod_resena,
            calificacion=5,
            titulo='¡Increíble máquina!',
            comentario='Corre todos los juegos a máxima calidad. 100% recomendado.'
        )

        self.stdout.write(self.style.SUCCESS('¡Datos de prueba poblados exitosamente!'))
        self.stdout.write(self.style.SUCCESS('Usuarios creados: vendedor1, vendedor2, cliente1 (password: password123)'))