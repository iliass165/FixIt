from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.authentication import FixItJWTAuthentication
from bookings.models import Reservation
from services import mongo_service
from .serializers import MessageCreateSerializer

def _reservation_for(request, reservation_id):
    try:
        reservation = Reservation.objects.select_related("client__utilisateur", "professionnel__utilisateur").get(id=reservation_id)
    except Reservation.DoesNotExist:
        return None, Response({"detail": "Réservation introuvable."}, status=status.HTTP_404_NOT_FOUND)
    user_id = request.user.utilisateur.id
    if reservation.client.utilisateur_id != user_id and reservation.professionnel.utilisateur_id != user_id and request.user.utilisateur.role != "admin":
        return None, Response({"detail": "Accès refusé à cette conversation."}, status=status.HTTP_403_FORBIDDEN)
    return reservation, None

class MessagesView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        reservation_id = request.query_params.get("reservation_id")
        if not reservation_id:
            return Response({"detail": "reservation_id requis."}, status=status.HTTP_400_BAD_REQUEST)
        reservation, error = _reservation_for(request, reservation_id)
        if error:
            return error
        mongo_service.ensure_conversation(reservation.id, reservation.client_id, reservation.professionnel_id)
        return Response(mongo_service.list_messages(reservation.id))
    def post(self, request):
        serializer = MessageCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        reservation, error = _reservation_for(request, d["reservation_id"])
        if error:
            return error
        mongo_service.ensure_conversation(reservation.id, reservation.client_id, reservation.professionnel_id)
        message = mongo_service.add_message(reservation.id, request.user.utilisateur.id, d["contenu"])
        if message is None:
            return Response({"detail": "MongoDB indisponible."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response(message, status=status.HTTP_201_CREATED)

class NotificationsView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response(mongo_service.list_notifications(request.user.utilisateur.id))
