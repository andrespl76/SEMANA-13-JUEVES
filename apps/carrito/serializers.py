from rest_framework import serializers
from .models import Carrito, ItemCarrito
from apps.catalogo.serializers import ProductoSerializer


# =========================================================
# ITEM CARRITO
# =========================================================
class ItemCarritoSerializer(serializers.ModelSerializer):
    producto = ProductoSerializer(read_only=True)
    producto_id = serializers.IntegerField(write_only=True)
    subtotal = serializers.ReadOnlyField()
    precio_unitario = serializers.ReadOnlyField()

    class Meta:
        model = ItemCarrito
        fields = ['id', 'producto', 'producto_id', 'cantidad', 
                  'precio_unitario', 'subtotal']

    def validate(self, data):
        producto_id = data.get('producto_id')
        cantidad = data.get('cantidad', 1)

        from apps.catalogo.models import Producto
        try:
            producto = Producto.objects.get(id=producto_id)
        except Producto.DoesNotExist:
            raise serializers.ValidationError({'producto_id': 'El producto no existe.'})

        if cantidad > producto.stock:
            raise serializers.ValidationError(
                {'cantidad': f'Stock insuficiente. Disponible: {producto.stock}'}
            )
        data['producto'] = producto
        return data


# =========================================================
# CARRITO (AVANZADO: Calculados)
# =========================================================
class CarritoSerializer(serializers.ModelSerializer):
    """
    Serializador con lógica de negocio:
    - items (lista de producto + cantidad)
    - Campos calculados: subtotal, impuestos, total, cantidad_items
    - Validación: usuario no puede tener más de 1 carrito activo.
    """
    items = ItemCarritoSerializer(many=True, read_only=True)
    subtotal = serializers.ReadOnlyField()
    impuestos = serializers.ReadOnlyField()
    total = serializers.ReadOnlyField()
    cantidad_items = serializers.ReadOnlyField()

    class Meta:
        model = Carrito
        fields = ['id', 'usuario', 'items', 'subtotal', 'impuestos',
                  'total', 'cantidad_items', 'activo', 'fecha_creacion']
        read_only_fields = ['usuario', 'fecha_creacion']