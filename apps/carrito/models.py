"""
Modelos del carrito de compras.
Un usuario solo puede tener 1 carrito activo a la vez.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum, F

from apps.catalogo.models import Producto


class Carrito(models.Model):
    """
    Carrito de compras de un usuario.
    Regla de negocio: un usuario solo puede tener 1 carrito activo.
    """
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='carritos',
    )
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'
        ordering = ['-fecha_actualizacion']
        constraints = [
            # Solo un carrito activo por usuario
            models.UniqueConstraint(
                fields=['usuario'],
                condition=models.Q(activo=True),
                name='unique_carrito_activo_por_usuario',
            )
        ]

    def __str__(self):
        return f'Carrito de {self.usuario.username} ({self.cantidad_items} items)'

    # ----------------------- Campos calculados -----------------------
    @property
    def subtotal(self):
        """Suma de (precio_con_descuento * cantidad) de todos los items."""
        total = 0
        for item in self.items.select_related('producto').all():
            total += item.producto.precio_con_descuento * item.cantidad
        return round(total, 2)

    @property
    def impuestos(self):
        """IGV 18% (Perú)."""
        return round(self.subtotal * 0.18, 2)

    @property
    def total(self):
        """Subtotal + impuestos."""
        return round(self.subtotal + self.impuestos, 2)

    @property
    def cantidad_items(self):
        """Suma de cantidades de todos los items (RF2)."""
        agg = self.items.aggregate(total=Sum('cantidad'))
        return agg['total'] or 0


class ItemCarrito(models.Model):
    """
    Item individual dentro del carrito.
    Regla: cantidad no puede exceder stock disponible.
    """
    carrito = models.ForeignKey(
        Carrito,
        on_delete=models.CASCADE,
        related_name='items',
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='items_carrito',
    )
    cantidad = models.PositiveIntegerField(default=1)
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Item de carrito'
        verbose_name_plural = 'Items de carrito'
        ordering = ['fecha_agregado']
        unique_together = ('carrito', 'producto')  # No duplicar producto en el carrito

    def __str__(self):
        return f'{self.cantidad}x {self.producto.nombre}'

    # ----------------------- Validaciones -----------------------
    def clean(self):
        if self.cantidad > self.producto.stock:
            raise ValidationError(
                f'Stock insuficiente. Disponible: {self.producto.stock}'
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    # ----------------------- Campos calculados -----------------------
    @property
    def precio_unitario(self):
        return self.producto.precio_con_descuento

    @property
    def subtotal(self):
        return round(self.precio_unitario * self.cantidad, 2)