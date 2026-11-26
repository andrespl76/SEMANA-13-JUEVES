from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Usuario
from .serializers import UsuarioSerializer


class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Vista de usuarios.
    - GET /api/usuarios/ -> lista (solo admin, pero lo manejamos con permisos)
    - GET /api/usuarios/{id}/ -> detalle
    - GET /api/usuarios/perfil/ -> perfil del usuario autenticado (@action)
    """
    queryset = Usuario.objects.all().order_by('-fecha_registro')
    serializer_class = UsuarioSerializer

    @action(detail=False, methods=['get'], url_path='perfil',
            permission_classes=[IsAuthenticated])
    def perfil(self, request):
        """GET /api/usuarios/perfil/ -> Datos del usuario autenticado."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)