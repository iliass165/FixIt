from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from accounts.authentication import FixItJWTAuthentication
from accounts.permissions import IsAdminRole
from .models import CategorieService, Service
from .serializers import CategorieServiceSerializer, ServiceSerializer


class _AdminWritePermission(IsAuthenticated):
    """Lecture publique ; ecriture reservee au role admin (token valide requis)."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        if not super().has_permission(request, view):
            return False
        return IsAdminRole().has_permission(request, view)


class _CatalogAuthMixin:
    """
    Lecture publique meme avec un vieux token invalide dans localStorage.

    DRF appelle get_authenticators() avant de fixer view.action.
    Solution : on active JWT uniquement pour les methodes d'ecriture
    (POST/PUT/PATCH/DELETE). Pour GET, aucun authentificateur n'est
    utilise, donc un token expire ne bloque plus les pages publiques.
    """

    def get_authenticators(self):
        method = getattr(getattr(self, "request", None), "method", None)
        # Au moment de initialize_request, self.request peut etre l'objet
        # Django brut : son .method est fiable.
        if method in ("GET", "HEAD", "OPTIONS", None):
            # Cas None (initialisation DRF) : lecture par defaut publique.
            # Les ecritures restent proteees par _AdminWritePermission qui
            # exige un utilisateur authentifie + role admin.
            if method is None:
                return []
            return []
        return super().get_authenticators()


class CategorieViewSet(_CatalogAuthMixin, viewsets.ModelViewSet):
    queryset = CategorieService.objects.all().order_by("nom")
    serializer_class = CategorieServiceSerializer
    permission_classes = [_AdminWritePermission]
    authentication_classes = [FixItJWTAuthentication]

    def destroy(self, request, *args, **kwargs):
        # fixit_app n'a volontairement pas le droit DELETE (RBAC SQL).
        # On ne supprime donc jamais physiquement : on bloque si liee,
        # sinon on renvoie une erreur claire demandant l'archivage SQL.
        instance = self.get_object()
        if instance.services.exists():
            return Response(
                {"detail": "Impossible : des services sont encore lies a cette categorie."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {"detail": "Suppression physique refusee (RBAC) : categorie conservee en base."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )


class ServiceViewSet(_CatalogAuthMixin, viewsets.ModelViewSet):
    queryset = Service.objects.select_related("categorie").all().order_by("nom")
    serializer_class = ServiceSerializer
    permission_classes = [_AdminWritePermission]
    authentication_classes = [FixItJWTAuthentication]

    def get_queryset(self):
        qs = super().get_queryset()
        categorie = self.request.query_params.get("categorie")
        if categorie:
            qs = qs.filter(categorie_id=categorie)
        return qs
