from rest_framework import serializers
from .models import Categoria, Producto, ImagenProducto, Reseña


# =========================================================
# CATEGORÍA
# =========================================================
class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'descripcion', 'imagen', 'activa']


# =========================================================
# IMAGEN DE PRODUCTO
# =========================================================
class ImagenProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImagenProducto
        fields = ['id', 'imagen', 'es_principal', 'orden']


# =========================================================
# PRODUCTO (AVANZADO: Nested, Calculados, HATEOAS)
# =========================================================
class ProductoSerializer(serializers.HyperlinkedModelSerializer):
    """
    Serializador avanzado con:
    - Nested: Categoria completa
    - HATEOAS: url hacia detalle, vendedor, reseñas
    - Campos calculados: precio_con_descuento, rating_promedio, disponible
    - Imágenes múltiples
    """
    categoria = CategoriaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), source='categoria', write_only=True
    )
    
    # HATEOAS: enlaces
    vendedor = serializers.HyperlinkedRelatedField(
        view_name='usuario-detail', read_only=True
    )
    resenas = serializers.HyperlinkedIdentityField(
        view_name='producto-resenas', read_only=True
    )
    imagenes = ImagenProductoSerializer(many=True, read_only=True)
    
    # Campos calculados
    precio_con_descuento = serializers.ReadOnlyField()
    rating_promedio = serializers.ReadOnlyField()
    disponible = serializers.ReadOnlyField()

    class Meta:
        model = Producto
        fields = [
            'url', 'id', 'sku', 'nombre', 'descripcion', 'marca',
            'categoria', 'categoria_id', 'vendedor', 'resenas',
            'precio', 'descuento_porcentaje', 'precio_con_descuento',
            'stock', 'disponible', 'especificaciones', 'imagenes',
            'rating_promedio', 'activo', 'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a 0.')
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError('El stock no puede ser negativo.')
        return value


# =========================================================
# RESEÑA (AVANZADO: Validaciones)
# =========================================================
class ReseñaSerializer(serializers.ModelSerializer):
    """
    Serializador con validaciones:
    - Usuario solo puede reseñar productos que ha comprado.
    - Calificación 1-5.
    - Campo calculado: es_compra_verificada.
    """
    usuario = serializers.StringRelatedField(read_only=True)
    es_compra_verificada = serializers.SerializerMethodField()
    
    class Meta:
        model = Reseña
        fields = [
            'id', 'usuario', 'producto', 'calificacion', 'titulo',
            'comentario', 'es_compra_verificada', 'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    def get_es_compra_verificada(self, obj):
        """True si el usuario tiene una orden entregada con este producto."""
        return obj.usuario.ordenes.filter(
            estado='entregada', items__producto=obj.producto
        ).exists()

    def validate_calificacion(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError('La calificación debe estar entre 1 y 5.')
        return value

    def validate(self, data):
        request = self.context.get('request')
        if request and request.method == 'POST':
            usuario = request.user
            producto = data.get('producto')
            # Validar que haya comprado el producto
            ha_comprado = usuario.ordenes.filter(
                estado__in=['pagada', 'enviada', 'entregada'],
                items__producto=producto
            ).exists()
            if not ha_comprado:
                raise serializers.ValidationError(
                    'Solo puedes reseñar productos que has comprado.'
                )
            # Validar que no haya reseñado ya
            if Reseña.objects.filter(usuario=usuario, producto=producto).exists():
                raise serializers.ValidationError(
                    'Ya has reseñado este producto.'
                )
        return data