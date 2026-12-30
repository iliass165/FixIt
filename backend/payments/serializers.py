from rest_framework import serializers
from .models import Paiement

class PaiementCreateSerializer(serializers.Serializer):
    reservation_id = serializers.IntegerField()
    montant = serializers.DecimalField(max_digits=10, decimal_places=2)
    methode = serializers.CharField(max_length=30, default="carte")

class PaiementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paiement
        fields = ["id", "reservation", "montant", "methode", "statut", "date_paiement"]
