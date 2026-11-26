"""
Modelos de órdenes de compra.
Una orden se genera a partir del checkout de un carrito.
Guarda snapshot de precios para que cambios futuros no afecten la orden.
"""
import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.catalogo.models import Producto


class Orden(models.Model):
    """
    Orden de compra. Flujo de estados:
    pendiente → pagada → enviada → entregada
                     ↘ cancelada
    """

    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        PAGADA = 'pagada', 'Pagada'
        ENVIADA = 'enviada', 'Enviada'
        ENTREGADA = 'entregada', 'Entregada'
        CANCELADA = 'cancelada', 'Cancelada'

    class MetodoPago(models.TextChoices):
        CULQI = 'culqi', 'Culqi'
        MERCADOPAGO = 'mercadopago', 'MercadoPago'
        NIUBIZ = 'niubiz', 'Niubiz'
        CONTRA_ENTREGA = 'contra_entrega', 'Contra entrega'

    numero_orden = models.CharField(
        max_length=20, unique=True, editable=False,
        help_text='Generado automáticamente',
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='ordenes',
    )
    estado = models.CharField(
        max_length=15, choices=Estado.choices, default=Estado.PENDIENTE,
    )
    metodo_pago = models.CharField(
        max_length=20, choices=MetodoPago.choices,
        default=MetodoPago.CULQI,
    )
    direccion_envio = models.TextField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    numero_seguimiento = models.CharField(
        max_length=50, blank=True, null=True,
        help_text='Se genera cuando la orden pasa a "enviada"',
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Orden'
        verbose_name_plural = 'Órdenes'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['usuario', 'estado']),
            models.Index(fields=['-fecha_creacion']),
        ]

    def __str__(self):
        return f'Orden {self.numero_orden} - {self.usuario.username} ({self.get_estado_display()})'

    def save(self, *args, **kwargs):
        # Generar número de orden único al crear
        if not self.numero_orden:
            self.numero_orden = self._generar_numero_orden()
        super().save(*args, **kwargs)

    @staticmethod
    def _generar_numero_orden():
        """Formato: TM-YYYYMMDD-XXXX (ej: TM-20261126-A3F9)."""
        fecha = timezone.now().strftime('%Y%m%d')
        sufijo = uuid.uuid4().hex[:4].upper()
        return f'TM-{fecha}-{sufijo}'

    # ----------------------- Campos calculados -----------------------
    @property
    def tiempo_estimado_entrega(self):
        """RF3: fecha_creacion + 3 a 5 días."""
        inicio = self.fecha_creacion + timedelta(days=3)
        fin = self.fecha_creacion + timedelta(days=5)
        return f'{inicio.date()} a {fin.date()}'

    @property
    def puede_cancelarse(self):
        """Solo se puede cancelar si está pendiente (RF3)."""
        return self.estado == self.Estado.PENDIENTE

    # ----------------------- Transiciones de estado -----------------------
    def marcar_pagada(self):
        if self.estado != self.Estado.PENDIENTE:
            raise ValueError('Solo se puede pagar una orden pendiente.')
        self.estado = self.Estado.PAGADA
        self.save()

    def marcar_enviada(self):
        if self.estado != self.Estado.PAGADA:
            raise ValueError('Solo se puede enviar una orden pagada.')
        self.estado = self.Estado.ENVIADA
        # Generar número de seguimiento
        if not self.numero_seguimiento:
            self.numero_seguimiento = f'OLVA-{uuid.uuid4().hex[:10].upper()}'
        self.save()

    def marcar_entregada(self):
        if self.estado != self.Estado.ENVIADA:
            raise ValueError('Solo se puede entregar una orden enviada.')
        self.estado = self.Estado.ENTREGADA
        self.save()

    def cancelar(self):
        if not self.puede_cancelarse:
            raise ValueError('Solo se puede cancelar una orden pendiente.')
        self.estado = self.Estado.CANCELADA
        self.save()


class ItemOrden(models.Model):
    """
    Item individual de una orden.
    Guarda snapshot del precio y nombre del producto al momento de la compra.
    """
    orden = models.ForeignKey(
        Orden,
        on_delete=models.CASCADE,
        related_name='items',
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='items_orden',
    )
    # ---- Snapshot al momento de la compra ----
    nombre_producto = models.CharField(max_length=200)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Item de orden'
        verbose_name_plural = 'Items de orden'
        ordering = ['id']

    def __str__(self):
        return f'{self.cantidad}x {self.nombre_producto}'

    def save(self, *args, **kwargs):
        # Auto-calcular subtotal
        self.subtotal = round(self.precio_unitario * self.cantidad, 2)
        super().save(*args, **kwargs)