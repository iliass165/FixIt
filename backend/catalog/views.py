from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import CategorieService, Service
from .serializers import CategorieServiceSerializer, ServiceSerializer

class CategorieViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CategorieService.objects.all().order_by("nom")
    serializer_class = CategorieServiceSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.select_related("categorie").all().order_by("nom")
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    def get_queryset(self):
        qs = super().get_queryset()
        categorie = self.request.query_params.get("categorie")
        if categorie:
            qs = qs.filter(categorie_id=categorie)
        return qs
