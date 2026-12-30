from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from accounts.authentication import FixItJWTAuthentication
from accounts.models import Client, Professionnel
from accounts.permissions import IsClient
from catalog.models import Service
from professionals.models import ProfessionnelService
from services import mongo_service, neo4j_service
from .models import Reservation
from .serializers import BookingCreateSerializer, ReservationSerializer, StatutSerializer

TRANSITIONS = {
    "en_attente": {"acceptee", "refusee", "annulee"},
    "acceptee": {"en_cours", "annulee"},
    "en_cours": {"terminee"},
}

class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user.utilisateur
        qs = Reservation.objects.select_related("client__utilisateur", "professionnel__utilisateur", "service").all()
        if user.role == "client":
            client = getattr(user, "client", None)
            return qs.filter(client=client) if client else qs.none()
        if user.role == "professionnel":
            pro = getattr(user, "professionnel", None)
            return qs.filter(professionnel=pro) if pro else qs.none()
        return qs

    def get_object(self):
        obj = super().get_object()
        user = self.request.user.utilisateur
        if user.role == "client" and obj.client.utilisateur_id != user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Réservation d'un autre client.")
        if user.role == "professionnel" and obj.professionnel.utilisateur_id != user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Réservation d'un autre professionnel.")
        return obj

    def create(self, request, *args, **kwargs):
        if getattr(request.user.utilisateur, "role", None) != "client":
            return Response({"detail": "Seul un client peut créer une réservation."}, status=status.HTTP_403_FORBIDDEN)
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        user = request.user.utilisateur
        client = getattr(user, "client", None)
        if not client:
            return Response({"detail": "Profil client introuvable."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            pro = Professionnel.objects.get(id=d["professionnel_id"])
            service = Service.objects.get(id=d["service_id"])
        except (Professionnel.DoesNotExist, Service.DoesNotExist):
            return Response({"detail": "Professionnel ou service introuvable."}, status=status.HTTP_404_NOT_FOUND)
        if not ProfessionnelService.objects.filter(professionnel=pro, service=service).exists():
            return Response({"detail": "Ce professionnel ne propose pas ce service."}, status=status.HTTP_400_BAD_REQUEST)
        reservation = Reservation.objects.create(
            client=client, professionnel=pro, service=service, statut="en_attente",
            date_souhaitee=d["date_souhaitee"], heure_souhaitee=d["heure_souhaitee"],
            adresse_intervention=d.get("adresse_intervention") or None,
            prix_estime=d.get("prix_estime"), date_creation=timezone.now(),
        )
        mongo_service.create_booking_detail(reservation.id, client.id, pro.id, d)
        mongo_service.ensure_conversation(reservation.id, client.id, pro.id)
        mongo_service.create_notification(pro.utilisateur_id, "nouvelle_reservation", f"Nouvelle demande #{reservation.id} pour {service.nom}.")
        neo4j_service.sync_booking(client.id, user.nom, user.ville, pro.id, service.id, service.nom)
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"], url_path="statut")
    def statut(self, request, pk=None):
        reservation = self.get_object()
        serializer = StatutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        nouveau = serializer.validated_data["statut"]
        user = request.user.utilisateur
        if nouveau in ("acceptee", "refusee", "en_cours", "terminee") and user.role != "professionnel":
            return Response({"detail": "Seul le professionnel peut changer ce statut."}, status=status.HTTP_403_FORBIDDEN)
        if nouveau == "annulee" and user.role not in ("client", "professionnel", "admin"):
            return Response({"detail": "Permission refusée."}, status=status.HTTP_403_FORBIDDEN)
        if nouveau not in TRANSITIONS.get(reservation.statut, set()):
            return Response({"detail": f"Transition {reservation.statut} -> {nouveau} interdite."}, status=status.HTTP_400_BAD_REQUEST)
        reservation.statut = nouveau
        reservation.save(update_fields=["statut"])
        dest = reservation.client.utilisateur_id if user.role == "professionnel" else reservation.professionnel.utilisateur_id
        mongo_service.create_notification(dest, "statut_reservation", f"Réservation #{reservation.id} : {nouveau}.")
        return Response(ReservationSerializer(reservation).data)
