from rest_framework import serializers
from .models import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    """
    Serializador diferenciado:
    - Vista pública: nombre, tipo (rol), carrera (si existe).
    - Vista privada (propio o admin): email, teléfono, historial.
    - Campo readonly: prestamos_activos (count) -> lo adaptamos a ordenes_activas.
    """
    ordenes_activas = serializers.SerializerMethodField()
    
    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'rol', 'telefono', 'direccion', 'puntos_fidelidad',
            'ordenes_activas', 'fecha_registro',
        ]
        read_only_fields = ['username', 'fecha_registro', 'puntos_fidelidad']

    def get_ordenes_activas(self, obj):
        return obj.ordenes.exclude(estado__in=['entregada', 'cancelada']).count()

    def to_representation(self, instance):
        """Oculta datos privados a otros usuarios."""
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request and request.user != instance and not request.user.is_staff:
            # Vista pública: solo datos básicos
            data = {
                'id': data['id'],
                'username': data['username'],
                'rol': data['rol'],
            }
        return data