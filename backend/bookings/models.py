from accounts.models import Client, Professionnel
from catalog.models import Service
from django.db import models


class Reservation(models.Model):
    id = models.AutoField(primary_key=True)
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="reservations", db_column="client_id"
    )
    professionnel = models.ForeignKey(
        Professionnel,
        on_delete=models.PROTECT,
        related_name="reservations",
        db_column="professionnel_id",
    )
    service = models.ForeignKey(
        Service, on_delete=models.PROTECT, related_name="reservations", db_column="service_id"
    )
    statut = models.CharField(max_length=20, default="en_attente")
    date_souhaitee = models.DateField()
    heure_souhaitee = models.TimeField()
    adresse_intervention = models.CharField(max_length=200, blank=True, null=True)
    prix_estime = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    date_creation = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "Reservation"
