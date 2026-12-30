from rest_framework import serializers
from .models import Evaluation

class ReviewCreateSerializer(serializers.Serializer):
    reservation_id = serializers.IntegerField()
    note = serializers.IntegerField(min_value=1, max_value=5)
    commentaire = serializers.CharField(required=False, allow_blank=True, default="")

class EvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evaluation
        fields = ["id", "reservation", "client", "professionnel", "note", "commentaire", "date_evaluation"]
