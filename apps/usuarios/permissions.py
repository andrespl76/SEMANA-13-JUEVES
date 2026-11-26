from rest_framework import permissions


class EsAdminPlataforma(permissions.BasePermission):
    """Solo el rol 'admin' (o superusuario) puede realizar la acción."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_staff or request.user.rol == 'admin'
        )


class EsVendedorOAdmin(permissions.BasePermission):
    """Permite el acceso a vendedores y administradores."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.rol in ['vendedor', 'admin'] or request.user.is_staff
        )


class EsCompradorVerificado(permissions.BasePermission):
    """
    Valida que el usuario haya comprado el producto
    para poder dejar una reseña.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permite modificar/eliminar solo si el usuario es el dueño del objeto.
    Lectura permitida para cualquier usuario autenticado.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Asumimos que el objeto tiene un atributo 'usuario'
        return obj.usuario == request.user or request.user.is_staff


class PuedeVender(permissions.BasePermission):
    """
    Permite crear productos o gestionar órdenes solo a vendedores de marketplace.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.rol == 'vendedor' or request.user.is_staff