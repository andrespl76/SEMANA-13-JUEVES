from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Carrito, ItemCarrito
from .serializers import CarritoSerializer
from apps.catalogo.models import Producto
from apps.usuarios.throttles import CheckoutRateThrottle


class CarritoViewSet(viewsets.ModelViewSet):
    """
    ViewSet del carrito. Solo el propietario puede ver/modificar su carrito.
    """
    serializer_class = CarritoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Solo el carrito del usuario autenticado
        return Carrito.objects.filter(usuario=self.request.user, activo=True)

    def get_or_create_carrito(self):
        """Obtiene o crea el carrito activo del usuario."""
        carrito, _ = Carrito.objects.get_or_create(
            usuario=self.request.user, activo=True
        )
        return carrito

    @action(detail=False, methods=['post'], url_path='agregar')
    def agregar(self, request):
        """POST /api/carrito/agregar/ {producto_id, cantidad}"""
        carrito = self.get_or_create_carrito()
        producto_id = request.data.get('producto_id')
        cantidad = int(request.data.get('cantidad', 1))

        producto = get_object_or_404(Producto, id=producto_id)
        
        # Validar stock
        if cantidad > producto.stock:
            return Response(
                {'error': f'Stock insuficiente. Disponible: {producto.stock}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Agregar o actualizar item
        item, created = ItemCarrito.objects.get_or_create(
            carrito=carrito, producto=producto,
            defaults={'cantidad': cantidad}
        )
        if not created:
            item.cantidad += cantidad
            if item.cantidad > producto.stock:
                return Response(
                    {'error': f'Stock insuficiente. Disponible: {producto.stock}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            item.save()

        return Response(
            CarritoSerializer(carrito, context={'request': request}).data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['post'], url_path='eliminar')
    def eliminar(self, request):
        """POST /api/carrito/eliminar/ {producto_id}"""
        carrito = self.get_or_create_carrito()
        producto_id = request.data.get('producto_id')
        ItemCarrito.objects.filter(carrito=carrito, producto_id=producto_id).delete()
        return Response(
            CarritoSerializer(carrito, context={'request': request}).data
        )

    @action(detail=False, methods=['post'], url_path='actualizar')
    def actualizar(self, request):
        """POST /api/carrito/actualizar/ {producto_id, cantidad}"""
        carrito = self.get_or_create_carrito()
        producto_id = request.data.get('producto_id')
        cantidad = int(request.data.get('cantidad', 1))

        item = get_object_or_404(ItemCarrito, carrito=carrito, producto_id=producto_id)
        if cantidad > item.producto.stock:
            return Response(
                {'error': f'Stock insuficiente. Disponible: {item.producto.stock}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        item.cantidad = cantidad
        item.save()
        return Response(
            CarritoSerializer(carrito, context={'request': request}).data
        )

    @action(detail=False, methods=['post'], url_path='vaciar')
    def vaciar(self, request):
        """POST /api/carrito/vaciar/ -> Elimina todos los items."""
        carrito = self.get_or_create_carrito()
        carrito.items.all().delete()
        return Response({'mensaje': 'Carrito vaciado.'})

    @action(detail=False, methods=['post'], url_path='checkout', throttle_classes=[CheckoutRateThrottle])
    def checkout(self, request):
        """POST /api/carrito/checkout/ -> Convierte carrito en orden."""
        from apps.ordenes.models import Orden, ItemOrden
        
        carrito = self.get_or_create_carrito()
        if not carrito.items.exists():
            return Response({'error': 'El carrito está vacío.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Crear la orden con snapshot de precios
        orden = Orden.objects.create(
            usuario=request.user,
            direccion_envio=request.data.get('direccion_envio', 'Sin dirección'),
            metodo_pago=request.data.get('metodo_pago', 'culqi'),
            subtotal=carrito.subtotal,
            impuestos=carrito.impuestos,
            total=carrito.total,
        )

        # Pasar items del carrito a items de orden (snapshot)
        for item in carrito.items.select_related('producto'):
            ItemOrden.objects.create(
                orden=orden,
                producto=item.producto,
                nombre_producto=item.producto.nombre,
                precio_unitario=item.producto.precio_con_descuento,
                cantidad=item.cantidad,
                subtotal=item.subtotal,
            )
            # Descontar stock
            item.producto.stock -= item.cantidad
            item.producto.save()

        # Desactivar carrito actual
        carrito.activo = False
        carrito.save()

        return Response({
            'mensaje': 'Orden creada exitosamente.',
            'orden_id': orden.id,
            'numero_orden': orden.numero_orden,
            'total': orden.total,
        }, status=status.HTTP_201_CREATED)