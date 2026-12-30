from rest_framework.permissions import BasePermission


def _role(request):
    user = getattr(request, "user", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    if hasattr(user, "utilisateur"):
        return user.utilisateur.role
    return getattr(user, "role", None)


class IsClient(BasePermission):
    def has_permission(self, request, view):
        return _role(request) == "client"


class IsProfessionnel(BasePermission):
    def has_permission(self, request, view):
        return _role(request) == "professionnel"


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return _role(request) == "admin"
