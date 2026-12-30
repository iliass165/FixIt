from rest_framework import serializers
from accounts.models import Professionnel
from catalog.serializers import ServiceSerializer
from .models import Disponibilite, ProfessionnelService
from services import mongo_service

class ProServiceSerializer(serializers.Serializer):
    service = serializers.IntegerField()
    service_detail = serializers.DictField()
    tarif_specifique = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)

class DisponibiliteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disponibilite
        fields = ["id", "professionnel", "date", "heure_debut", "heure_fin", "est_libre"]
        read_only_fields = ["id", "professionnel"]

class ProfessionnelSerializer(serializers.ModelSerializer):
    nom = serializers.CharField(source="utilisateur.nom", read_only=True)
    email = serializers.CharField(source="utilisateur.email", read_only=True)
    ville = serializers.CharField(source="utilisateur.ville", read_only=True)
    telephone = serializers.CharField(source="utilisateur.telephone", read_only=True)
    services = serializers.SerializerMethodField()

    def get_services(self, obj):
        # SQL brut : ProfessionnelService n'a pas de colonne id (PK composite).
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ps.service_id, ps.tarif_specifique,
                       s.id, s.categorie_id, s.nom AS service_nom, s.prix_base, s.duree_estimee_minutes,
                       c.id AS cat_id, c.nom AS cat_nom
                FROM ProfessionnelService ps
                JOIN Service s ON s.id = ps.service_id
                JOIN CategorieService c ON c.id = s.categorie_id
                WHERE ps.professionnel_id = %s
                ORDER BY s.nom
                """,
                [obj.id],
            )
            rows = cursor.fetchall()
        result = []
        for r in rows:
            result.append(
                {
                    "service": r[0],
                    "tarif_specifique": str(r[1]) if r[1] is not None else None,
                    "service_detail": {
                        "id": r[2],
                        "categorie": r[3],
                        "categorie_nom": r[8],
                        "nom": r[4],
                        "prix_base": str(r[5]),
                        "duree_estimee_minutes": r[6],
                    },
                }
            )
        return result
    profil_detail = serializers.SerializerMethodField()
    class Meta:
        model = Professionnel
        fields = ["id", "utilisateur", "nom", "email", "ville", "telephone", "tarif_horaire", "annees_experience", "rayon_intervention_km", "note_moyenne", "nb_avis", "disponible", "services", "profil_detail"]
    def get_profil_detail(self, obj):
        return mongo_service.get_professional_detail(obj.id)
