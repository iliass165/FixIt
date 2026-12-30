from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.authentication import FixItJWTAuthentication
from services import neo4j_service

class SimilarView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        return Response(neo4j_service.similar_professionals(pk))

class ForClientView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        user = request.user.utilisateur
        if str(pk) != str(getattr(user, "client_id", None)) and user.role != "admin":
            client = getattr(user, "client", None)
            if not client or str(client.id) != str(pk):
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Recommandations d'un autre client.")
        return Response(neo4j_service.recommendations_for_client(pk))
