from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Orden
from .serializers import OrdenSerializer
from apps.usuarios.permissions import IsOwnerOrReadOnly, EsVendedorOAdmin

class OrdenViewSet(viewsets.ModelViewSet):
    serializer_class = OrdenSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.rol == 'admin':
            return Orden.objects.all().select_related('usuario')
        return Orden.objects.filter(usuario=user).select_related('usuario')

    @action(detail=False, methods=['get'], url_path='mis-ordenes')
    def mis_ordenes(self, request):
        """GET /api/ordenes/mis-ordenes/ -> Órdenes del usuario autenticado."""
        ordenes = Orden.objects.filter(usuario=request.user).order_by('-fecha_creacion')
        serializer = self.get_serializer(ordenes, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='cancelar')
    def cancelar(self, request, pk=None):
        """POST /api/ordenes/{id}/cancelar/ -> Solo si está 'pendiente'."""
        orden = self.get_object()
        try:
            orden.cancelar()
            return Response({'mensaje': 'Orden cancelada.', 'estado': orden.estado})
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)