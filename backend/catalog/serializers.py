from rest_framework import serializers
from .models import CategorieService, Service

class CategorieServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategorieService
        fields = ["id", "nom", "icone", "description"]

class ServiceSerializer(serializers.ModelSerializer):
    categorie_nom = serializers.CharField(source="categorie.nom", read_only=True)
    class Meta:
        model = Service
        fields = ["id", "categorie", "categorie_nom", "nom", "prix_base", "duree_estimee_minutes"]
