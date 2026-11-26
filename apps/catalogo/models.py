"""
Modelos del catálogo: Categoria, Producto, Reseña.
"""
from decimal import Decimal  # <-- IMPORTANTE: Importar Decimal
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


class Categoria(models.Model):
    """Categoría de productos (laptops, smartphones, etc.)."""
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='categorias/', null=True, blank=True)
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """
    Producto tecnológico en venta.
    Soporta marketplace: cada producto pertenece a un vendedor.
    """
    sku = models.CharField(max_length=50, unique=True,
                           help_text='Código único de producto')
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    marca = models.CharField(max_length=100, db_index=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos',
    )
    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='productos_vendidos',
        limit_choices_to={'rol': 'vendedor'},
    )
    precio = models.DecimalField(max_digits=10, decimal_places=2,
                                 validators=[MinValueValidator(0)])
    descuento_porcentaje = models.PositiveIntegerField(
        default=0,
        validators=[MaxValueValidator(100)],
        help_text='Descuento aplicado (0-100)',
    )
    stock = models.PositiveIntegerField(default=0)
    especificaciones = models.JSONField(
        default=dict, blank=True,
        help_text='Especificaciones técnicas en JSON',
    )
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['categoria', 'activo']),
            models.Index(fields=['marca']),
        ]

    def __str__(self):
        return f'{self.sku} - {self.nombre}'

    # ----------------------- Campos calculados -----------------------
    @property
    def precio_con_descuento(self):
        """Precio final aplicando descuento_porcentaje."""
        if self.descuento_porcentaje:
            descuento = Decimal(self.descuento_porcentaje) / Decimal('100')
            precio_final = self.precio * (Decimal('1') - descuento)
            return round(precio_final, 2)
        return self.precio

    @property
    def disponible(self):
        """True si hay stock > 0."""
        return self.stock > 0

    @property
    def rating_promedio(self):
        """Promedio de calificaciones de reseñas."""
        agg = self.resenas.aggregate(promedio=models.Avg('calificacion'))
        return round(agg['promedio'], 2) if agg['promedio'] else 0.0

    def get_absolute_url(self):
        return reverse('producto-detail', args=[self.pk])


class ImagenProducto(models.Model):
    """Imágenes múltiples de un producto (RF1: imágenes múltiples)."""
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='imagenes',
    )
    imagen = models.ImageField(upload_to='productos/')
    es_principal = models.BooleanField(default=False)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Imagen de producto'
        verbose_name_plural = 'Imágenes de productos'
        ordering = ['orden']

    def __str__(self):
        return f'Imagen de {self.producto.sku}'


class Reseña(models.Model):
    """
    Reseña de un producto. Solo usuarios que compraron pueden reseñar
    (validación en serializer + permission).
    """
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resenas',
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='resenas',
    )
    calificacion = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    titulo = models.CharField(max_length=150)
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Reseña'
        verbose_name_plural = 'Reseñas'
        ordering = ['-fecha_creacion']
        unique_together = ('usuario', 'producto')  # 1 reseña por usuario/producto

    def __str__(self):
        return f'{self.usuario.username} → {self.producto.sku} ({self.calificacion}★)'