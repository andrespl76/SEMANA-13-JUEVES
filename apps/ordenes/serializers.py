from rest_framework import serializers
from .models import Orden, ItemOrden
from apps.catalogo.serializers import ProductoSerializer


# =========================================================
# ITEM ORDEN (SNAPSHOT de precios)
# =========================================================
class ItemOrdenSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemOrden
        fields = ['id', 'producto', 'nombre_producto', 
                  'precio_unitario', 'cantidad', 'subtotal']
        read_only_fields = ['nombre_producto', 'precio_unitario', 'subtotal']


# =========================================================
# ORDEN (AVANZADO: Complejo, Calculados)
# =========================================================
class OrdenSerializer(serializers.ModelSerializer):
    """
    Serializador complejo:
    - items con snapshot al momento de compra.
    - Campo calculado: tiempo_estimado_entrega.
    - Campo readonly: numero_seguimiento (generado al enviar).
    - Nested serialization.
    """
    items = ItemOrdenSerializer(many=True, read_only=True)
    tiempo_estimado_entrega = serializers.ReadOnlyField()
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Orden
        fields = [
            'id', 'numero_orden', 'usuario', 'items', 'direccion_envio',
            'metodo_pago', 'estado', 'subtotal', 'impuestos', 'total',
            'numero_seguimiento', 'tiempo_estimado_entrega', 
            'fecha_creacion', 'fecha_actualizacion',
        ]
        read_only_fields = [
            'numero_orden', 'subtotal', 'impuestos', 'total',
            'numero_seguimiento', 'fecha_creacion', 'fecha_actualizacion',
        ]