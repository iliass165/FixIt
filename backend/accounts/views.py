from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from services import neo4j_service

from .authentication import FixItJWTAuthentication, authenticate_utilisateur
from .models import Utilisateur
from .permissions import IsAdminRole
from .serializers import RegisterSerializer, UtilisateurSerializer, create_user_with_profile


def _tokens_for(utilisateur):
    refresh = RefreshToken()
    refresh["user_id"] = utilisateur.id
    refresh["email"] = utilisateur.email
    refresh["role"] = utilisateur.role
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilisateur = create_user_with_profile(serializer.validated_data)

        if utilisateur.role == "professionnel":
            pro = getattr(utilisateur, "professionnel", None)
            if pro:
                neo4j_service.sync_professional(
                    pro.id, utilisateur.nom, utilisateur.ville, pro.note_moyenne, []
                )

        data = UtilisateurSerializer(utilisateur).data
        data.update(_tokens_for(utilisateur))
        return Response(data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        email = (request.data.get("email") or "").strip()
        mot_de_passe = request.data.get("mot_de_passe") or ""
        utilisateur = authenticate_utilisateur(email, mot_de_passe)
        if utilisateur is None:
            return Response(
                {"detail": "Email ou mot de passe incorrect."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        data = UtilisateurSerializer(utilisateur).data
        data.update(_tokens_for(utilisateur))
        return Response(data)


class AdminUsersView(APIView):
    """Liste + activation/desactivation des comptes (role admin uniquement)."""

    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get(self, request):
        users = Utilisateur.objects.all().order_by("id")
        return Response(UtilisateurSerializer(users, many=True).data)

    def patch(self, request):
        user_id = request.data.get("utilisateur_id")
        actif = request.data.get("actif")
        if user_id is None or actif is None:
            return Response(
                {"detail": "utilisateur_id et actif requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            user = Utilisateur.objects.get(id=user_id)
        except Utilisateur.DoesNotExist:
            return Response(
                {"detail": "Utilisateur introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if user.id == request.user.utilisateur.id:
            return Response(
                {"detail": "Tu ne peux pas désactiver ton propre compte."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.actif = bool(actif)
        user.save(update_fields=["actif"])
        return Response(UtilisateurSerializer(user).data)


class MeView(APIView):
    authentication_classes = [FixItJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        utilisateur = request.user.utilisateur
        return Response(UtilisateurSerializer(utilisateur).data)

    def patch(self, request):
        utilisateur = request.user.utilisateur
        allowed = ["nom", "telephone", "ville"]
        changed = False
        for field in allowed:
            if field in request.data:
                setattr(utilisateur, field, request.data[field])
                changed = True
        if changed:
            utilisateur.save(update_fields=allowed)
        return Response(UtilisateurSerializer(utilisateur).data)
