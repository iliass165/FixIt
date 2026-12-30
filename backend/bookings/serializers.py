from rest_framework import serializers
from services import mongo_service
from .models import Reservation

class BookingCreateSerializer(serializers.Serializer):
    professionnel_id = serializers.IntegerField()
    service_id = serializers.IntegerField()
    date_souhaitee = serializers.DateField()
    heure_souhaitee = serializers.TimeField()
    adresse_intervention = serializers.CharField(required=False, allow_blank=True)
    prix_estime = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    description_probleme = serializers.CharField(required=False, allow_blank=True, default="")
    photos_probleme = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    equipements_concernes = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    acces_logement = serializers.CharField(required=False, allow_blank=True, default="")

class ReservationSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source="client.utilisateur.nom", read_only=True)
    pro_nom = serializers.CharField(source="professionnel.utilisateur.nom", read_only=True)
    service_nom = serializers.CharField(source="service.nom", read_only=True)
    detail = serializers.SerializerMethodField()
    class Meta:
        model = Reservation
        fields = ["id", "client", "client_nom", "professionnel", "pro_nom", "service", "service_nom", "statut", "date_souhaitee", "heure_souhaitee", "adresse_intervention", "prix_estime", "date_creation", "detail"]
    def get_detail(self, obj):
        return mongo_service.get_booking_detail(obj.id)

class StatutSerializer(serializers.Serializer):
    statut = serializers.ChoiceField(choices=["acceptee", "refusee", "en_cours", "terminee", "annulee"])
