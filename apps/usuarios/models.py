"""
Modelo de usuario personalizado para TecnoMarket.
Soporta tres roles: admin, vendedor, cliente.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """
    Usuario extendido con roles de negocio.
    - admin: owner de la plataforma (CRUD completo)
    - vendedor: gestiona sus productos y órdenes
    - cliente: compra, gestiona su perfil y carrito
    """

    class Rol(models.TextChoices):
        ADMIN = 'admin', 'Administrador'
        VENDEDOR = 'vendedor', 'Vendedor'
        CLIENTE = 'cliente', 'Cliente'

    rol = models.CharField(
        max_length=10,
        choices=Rol.choices,
        default=Rol.CLIENTE,
        help_text='Rol del usuario en la plataforma',
    )
    telefono = models.CharField(max_length=15, blank=True)
    direccion = models.TextField(blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    puntos_fidelidad = models.PositiveIntegerField(
        default=0,
        help_text='Puntos acumulados por compras',
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-fecha_registro']

    def __str__(self):
        return f'{self.username} ({self.get_rol_display()})'

    @property
    def es_vendedor(self):
        return self.rol == self.Rol.VENDEDOR

    @property
    def es_cliente(self):
        return self.rol == self.Rol.CLIENTE

    @property
    def es_admin_plataforma(self):
        return self.rol == self.Rol.ADMIN or self.is_superuser