from django.contrib.auth.hashers import make_password
from rest_framework import serializers

from .models import Client, Professionnel, Utilisateur


class RegisterSerializer(serializers.Serializer):
    nom = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    mot_de_passe = serializers.CharField(write_only=True, min_length=6)
    telephone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=["client", "professionnel"])
    ville = serializers.CharField(max_length=80, required=False, allow_blank=True)
    tarif_horaire = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False
    )
    annees_experience = serializers.IntegerField(required=False, default=0)
    adresse = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def validate_email(self, value):
        if Utilisateur.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email déjà utilisé.")
        return value


class UtilisateurSerializer(serializers.ModelSerializer):
    client_id = serializers.SerializerMethodField()
    professionnel_id = serializers.SerializerMethodField()

    class Meta:
        model = Utilisateur
        fields = [
            "id",
            "nom",
            "email",
            "telephone",
            "role",
            "ville",
            "date_creation",
            "actif",
            "client_id",
            "professionnel_id",
        ]
        read_only_fields = fields

    def get_client_id(self, obj):
        client = getattr(obj, "client", None)
        return client.id if client else None

    def get_professionnel_id(self, obj):
        pro = getattr(obj, "professionnel", None)
        return pro.id if pro else None


def create_user_with_profile(data):
    from django.utils import timezone

    user = Utilisateur.objects.create(
        nom=data["nom"],
        email=data["email"],
        mot_de_passe=make_password(data["mot_de_passe"]),
        telephone=data.get("telephone") or None,
        role=data["role"],
        ville=data.get("ville") or None,
        date_creation=timezone.now(),
        actif=True,
    )
    if data["role"] == "client":
        Client.objects.create(
            utilisateur=user, adresse=data.get("adresse") or None
        )
    elif data["role"] == "professionnel":
        Professionnel.objects.create(
            utilisateur=user,
            tarif_horaire=data.get("tarif_horaire") or 0,
            annees_experience=data.get("annees_experience") or 0,
            note_moyenne=0,
            nb_avis=0,
            disponible=True,
        )
    # Refresh related objects for serializer
    user.refresh_from_db()
    return user
