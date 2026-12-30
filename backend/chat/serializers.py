from rest_framework import serializers

class MessageCreateSerializer(serializers.Serializer):
    reservation_id = serializers.IntegerField()
    contenu = serializers.CharField(min_length=1)
