from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated

from .models import Producto, Categoria, Reseña
from .serializers import ProductoSerializer, CategoriaSerializer, ReseñaSerializer
from .filters import ProductoFilter
from apps.usuarios.permissions import EsVendedorOAdmin, IsOwnerOrReadOnly
from apps.usuarios.throttles import SearchRateThrottle


class CategoriaViewSet(viewsets.ReadOnlyModelViewSet):
    """Solo lectura para categorías (se gestionan por admin)."""
    queryset = Categoria.objects.filter(activa=True)
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    # Evita que herede el ProductoFilter global y rompa Swagger
    filter_backends = [] 


class ProductoViewSet(viewsets.ModelViewSet):
    """
    ViewSet completo de Productos.
    - Listar, detalle, crear, actualizar, eliminar.
    - Filtros: categoría, marca, precio, disponible.
    - Búsqueda full-text: nombre, descripción, marca.
    - Ordenamiento: precio, rating, fecha.
    """
    queryset = Producto.objects.filter(activo=True).select_related(
        'categoria', 'vendedor'
    ).prefetch_related('imagenes', 'resenas')
    
    serializer_class = ProductoSerializer
    
    # Filtros avanzados
    filter_backends = [
        DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter
    ]
    filterset_class = ProductoFilter
    
    search_fields = ['nombre', 'descripcion', 'marca', 'sku']
    ordering_fields = ['precio', 'rating_promedio', 'fecha_creacion', 'nombre']
    ordering = ['-fecha_creacion']
    
    # Throttling para búsquedas
    throttle_classes = [SearchRateThrottle]

    def get_permissions(self):
        """Asignar permisos según la acción solicitada."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            # Solo vendedores o admin pueden crear/editar/eliminar
            permission_classes = [EsVendedorOAdmin]
        else:
            # Cualquiera puede ver el catálogo
            permission_classes = [IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        # El producto se asocia automáticamente al vendedor autenticado
        serializer.save(vendedor=self.request.user)

    @action(detail=True, methods=['get'], url_path='resenas')
    def resenas(self, request, pk=None):
        """GET /api/productos/{id}/resenas/ -> Reseñas del producto."""
        producto = self.get_object()
        resenas = producto.resenas.all()
        serializer = ReseñaSerializer(resenas, many=True, context={'request': request})
        return Response(serializer.data)


class ReseñaViewSet(viewsets.ModelViewSet):
    """
    ViewSet de reseñas.
    - GET público (listar).
    - POST autenticado (crear).
    - DELETE propio o admin.
    """
    queryset = Reseña.objects.select_related('usuario', 'producto')
    serializer_class = ReseñaSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)