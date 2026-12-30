from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed

from .models import Utilisateur


class FixItUser:
    """Wrapper minimal pour brancher Utilisateur (SQL Server) sur SimpleJWT."""

    is_authenticated = True
    is_anonymous = False
    is_active = True

    def __init__(self, utilisateur):
        self.utilisateur = utilisateur
        self.id = utilisateur.id
        self.pk = utilisateur.id

    @property
    def nom(self):
        return self.utilisateur.nom

    @property
    def email(self):
        return self.utilisateur.email

    @property
    def role(self):
        return self.utilisateur.role

    @property
    def ville(self):
        return self.utilisateur.ville

    def get_username(self):
        return self.utilisateur.email


class FixItJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user_id = validated_token.get("user_id")
        try:
            utilisateur = Utilisateur.objects.get(id=user_id)
        except Utilisateur.DoesNotExist as exc:
            raise AuthenticationFailed("Utilisateur introuvable.") from exc
        if not utilisateur.actif:
            raise AuthenticationFailed("Compte désactivé.")
        return FixItUser(utilisateur)


def authenticate_utilisateur(email, mot_de_passe):
    if not email or not mot_de_passe:
        return None
    try:
        utilisateur = Utilisateur.objects.get(email=email)
    except Utilisateur.DoesNotExist:
        return None
    if not utilisateur.actif:
        return None
    if not check_password(mot_de_passe, utilisateur.mot_de_passe):
        return None
    return utilisateur
