from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from accounts.authentication import FixItJWTAuthentication
from accounts.models import Professionnel
from accounts.permissions import IsProfessionnel
from services import neo4j_service
from .models import Disponibilite
from .serializers import DisponibiliteSerializer, ProfessionnelSerializer

class ProfessionnelViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProfessionnelSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    queryset = Professionnel.objects.select_related("utilisateur").all()

    def get_queryset(self):
        qs = super().get_queryset()
        # Pas de prefetch sur ProfessionnelService (table sans colonne id,
        # PK composite) : les services sont charges par le serializer.
        params = self.request.query_params
        categorie = params.get("categorie")
        ville = params.get("ville")
        note_min = params.get("note_min")
        disponible = params.get("disponible")
        if categorie:
            qs = qs.filter(services__service__categorie_id=categorie)
        if ville:
            qs = qs.filter(utilisateur__ville__iexact=ville)
        if note_min:
            try:
                qs = qs.filter(note_moyenne__gte=float(note_min))
            except ValueError:
                pass
        if disponible is not None:
            qs = qs.filter(disponible=(disponible.lower() in ("1", "true", "yes")))
        return qs.distinct().order_by("-note_moyenne", "-nb_avis")

    @action(detail=True, methods=["get"], permission_classes=[AllowAny], authentication_classes=[], url_path="availability")
    def availability(self, request, pk=None):
        date = request.query_params.get("date")
        qs = Disponibilite.objects.filter(professionnel_id=pk, est_libre=True)
        if date:
            qs = qs.filter(date=date)
        return Response(DisponibiliteSerializer(qs.order_by("date", "heure_debut"), many=True).data)

    @action(detail=True, methods=["get"], permission_classes=[AllowAny], authentication_classes=[], url_path="similar")
    def similar(self, request, pk=None):
        return Response(neo4j_service.similar_professionals(pk))

class MyDisponibiliteViewSet(viewsets.ModelViewSet):
    serializer_class = DisponibiliteSerializer
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated, IsProfessionnel]
    def get_queryset(self):
        pro = getattr(request_user_pro(self.request), "id", None)
        return Disponibilite.objects.filter(professionnel_id=pro).order_by("-date", "heure_debut") if pro else Disponibilite.objects.none()
    def perform_create(self, serializer):
        serializer.save(professionnel_id=request_user_pro(self.request).id)

def request_user_pro(request):
    user = getattr(request, "user", None)
    if user and hasattr(user, "utilisateur"):
        return getattr(user.utilisateur, "professionnel", None)
    return None
