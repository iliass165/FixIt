from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.authentication import FixItJWTAuthentication
from bookings.models import Reservation
from services import mongo_service
from .models import Paiement
from .serializers import PaiementCreateSerializer, PaiementSerializer

class PaymentCreateView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def post(self, request):
        if getattr(request.user.utilisateur, "role", None) != "client":
            return Response({"detail": "Seul le client peut payer."}, status=status.HTTP_403_FORBIDDEN)
        serializer = PaiementCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        try:
            reservation = Reservation.objects.select_related("client__utilisateur", "professionnel__utilisateur").get(id=d["reservation_id"])
        except Reservation.DoesNotExist:
            return Response({"detail": "Réservation introuvable."}, status=status.HTTP_404_NOT_FOUND)
        if reservation.client.utilisateur_id != request.user.utilisateur.id:
            return Response({"detail": "Cette réservation ne vous appartient pas."}, status=status.HTTP_403_FORBIDDEN)
        if reservation.statut not in ("acceptee", "en_cours", "terminee"):
            return Response({"detail": "Paiement impossible : réservation non acceptée."}, status=status.HTTP_400_BAD_REQUEST)
        if Paiement.objects.filter(reservation=reservation).exists():
            return Response({"detail": "Cette réservation est déjà payée."}, status=status.HTTP_400_BAD_REQUEST)
        paiement = Paiement.objects.create(reservation=reservation, montant=d["montant"], methode=d["methode"], statut="paye", date_paiement=timezone.now())
        mongo_service.create_notification(reservation.professionnel.utilisateur_id, "paiement", f"Paiement reçu pour la réservation #{reservation.id}.")
        return Response(PaiementSerializer(paiement).data, status=status.HTTP_201_CREATED)
