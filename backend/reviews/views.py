from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.authentication import FixItJWTAuthentication
from bookings.models import Reservation
from services import mongo_service, neo4j_service
from .models import Evaluation
from .serializers import EvaluationSerializer, ReviewCreateSerializer

class ReviewCreateView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def post(self, request):
        if getattr(request.user.utilisateur, "role", None) != "client":
            return Response({"detail": "Seul le client peut évaluer."}, status=status.HTTP_403_FORBIDDEN)
        serializer = ReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        try:
            reservation = Reservation.objects.select_related("client", "professionnel").get(id=d["reservation_id"])
        except Reservation.DoesNotExist:
            return Response({"detail": "Réservation introuvable."}, status=status.HTTP_404_NOT_FOUND)
        if reservation.client.utilisateur_id != request.user.utilisateur.id:
            return Response({"detail": "Cette réservation ne vous appartient pas."}, status=status.HTTP_403_FORBIDDEN)
        if reservation.statut != "terminee":
            return Response({"detail": "Avis possible uniquement après intervention terminée."}, status=status.HTTP_400_BAD_REQUEST)
        if Evaluation.objects.filter(reservation=reservation).exists():
            return Response({"detail": "Vous avez déjà évalué cette intervention."}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            evaluation = Evaluation.objects.create(reservation=reservation, client=reservation.client, professionnel=reservation.professionnel, note=d["note"], commentaire=d["commentaire"], date_evaluation=timezone.now())
            pro = reservation.professionnel
            total = (pro.note_moyenne * pro.nb_avis + d["note"]) / (pro.nb_avis + 1) if pro.nb_avis else d["note"]
            pro.note_moyenne = round(float(total), 2)
            pro.nb_avis += 1
            pro.save(update_fields=["note_moyenne", "nb_avis"])
        mongo_service.create_review(reservation.id, reservation.client_id, reservation.professionnel_id, d["note"], d["commentaire"])
        neo4j_service.sync_review(reservation.client_id, reservation.professionnel_id, d["note"])
        return Response(EvaluationSerializer(evaluation).data, status=status.HTTP_201_CREATED)
