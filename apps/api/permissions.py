from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """Permiso exclusivo para usuarios con rol de Administrador o superusuarios."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.is_superuser:
            return True
        perfil = getattr(request.user, 'perfil', None)
        return bool(perfil and perfil.rol == 'ADMIN')


class IsVeterinarioOrReadOnly(permissions.BasePermission):
    """
    Permite lectura (GET, HEAD, OPTIONS) a cualquier usuario autenticado,
    pero requiere rol de VETERINARIO o ADMIN para acciones de modificación/creación médica.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_superuser:
            return True
        perfil = getattr(request.user, 'perfil', None)
        return bool(perfil and perfil.rol in ['VETERINARIO', 'ADMIN'])


class IsRecepcionistaOrAdmin(permissions.BasePermission):
    """
    Permite lectura a usuarios autenticados, y gestión completa a Recepcionistas y Administradores.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_superuser:
            return True
        perfil = getattr(request.user, 'perfil', None)
        return bool(perfil and perfil.rol in ['RECEPCIONISTA', 'ADMIN', 'VETERINARIO'])


class IsOwnerOrStaff(permissions.BasePermission):
    """
    Permite a los usuarios acceder o editar sus propios registros,
    o acceso total si son staff/administradores.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        # Si el objeto tiene relación directa con user
        if hasattr(obj, 'usuario') and obj.usuario == request.user:
            return True
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        if hasattr(obj, 'veterinario') and obj.veterinario == request.user:
            return True
        perfil = getattr(request.user, 'perfil', None)
        return bool(perfil and perfil.rol in ['ADMIN', 'RECEPCIONISTA'])
