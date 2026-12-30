from django.db import connection
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from accounts.authentication import FixItJWTAuthentication
from accounts.models import Professionnel
from accounts.permissions import IsProfessionnel
from catalog.models import Service
from services import mongo_service, neo4j_service
from .models import Disponibilite, ProfessionnelService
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


class MyProfileViewSet(viewsets.ViewSet):
    """Profil du professionnel connecte : lecture/maj SQL + bio MongoDB + services."""

    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated, IsProfessionnel]

    def _pro(self, request):
        return request_user_pro(request)

    def list(self, request):
        pro = self._pro(request)
        if not pro:
            return Response({"detail": "Profil professionnel introuvable."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProfessionnelSerializer(pro).data)

    def retrieve(self, request, pk=None):
        pro = self._pro(request)
        if not pro:
            return Response({"detail": "Profil professionnel introuvable."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProfessionnelSerializer(pro).data)

    def partial_update(self, request, pk=None):
        pro = self._pro(request)
        if not pro:
            return Response({"detail": "Profil professionnel introuvable."}, status=status.HTTP_404_NOT_FOUND)
        # Champs SQL Server (Professionnel + Utilisateur)
        changed = []
        for field in ("tarif_horaire", "annees_experience", "rayon_intervention_km", "disponible"):
            if field in request.data:
                setattr(pro, field, request.data[field])
                changed.append(field)
        if changed:
            pro.save(update_fields=changed)
        user = pro.utilisateur
        user_changed = []
        for field in ("nom", "telephone", "ville"):
            if field in request.data:
                setattr(user, field, request.data[field])
                user_changed.append(field)
        if user_changed:
            user.save(update_fields=user_changed)
        # Champs MongoDB (bio, competences...)
        mongo_fields = ("bio", "competences", "experiences", "certifications", "langues", "photos_portfolio")
        if any(f in request.data for f in mongo_fields):
            current = mongo_service.get_professional_detail(pro.id) or {}
            payload = {f: request.data.get(f, current.get(f)) for f in mongo_fields}
            mongo_service.upsert_professional_detail(pro.id, payload)
        # Resynchronisation graphe Neo4j
        neo4j_service.sync_professional(
            pro.id, user.nom, user.ville, pro.note_moyenne,
            [{"id": s.id, "nom": s.nom} for s in Service.objects.filter(professionnels__professionnel=pro)],
        )
        pro.refresh_from_db()
        return Response(ProfessionnelSerializer(pro).data)

    @action(detail=False, methods=["post"], url_path="services")
    def add_service(self, request):
        pro = self._pro(request)
        if not pro:
            return Response({"detail": "Profil professionnel introuvable."}, status=status.HTTP_404_NOT_FOUND)
        service_id = request.data.get("service_id")
        if not service_id:
            return Response({"detail": "service_id requis."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            service = Service.objects.get(id=service_id)
        except Service.DoesNotExist:
            return Response({"detail": "Service introuvable."}, status=status.HTTP_404_NOT_FOUND)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM ProfessionnelService WHERE professionnel_id=%s AND service_id=%s",
                [pro.id, service.id],
            )
            exists = cursor.fetchone()[0]
            if not exists:
                cursor.execute(
                    "INSERT INTO ProfessionnelService (professionnel_id, service_id, tarif_specifique) VALUES (%s,%s,%s)",
                    [pro.id, service.id, request.data.get("tarif_specifique") or request.data.get("tarif_horaire") or pro.tarif_horaire],
                )
        neo4j_service.sync_professional(
            pro.id, pro.utilisateur.nom, pro.utilisateur.ville, pro.note_moyenne,
            [{"id": service.id, "nom": service.nom}],
        )
        pro.refresh_from_db()
        return Response(ProfessionnelSerializer(pro).data, status=status.HTTP_201_CREATED)


def request_user_pro(request):
    user = getattr(request, "user", None)
    if user and hasattr(user, "utilisateur"):
        return getattr(user.utilisateur, "professionnel", None)
    return None
