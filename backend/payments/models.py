from bookings.models import Reservation
from django.db import models


class Paiement(models.Model):
    id = models.AutoField(primary_key=True)
    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name="paiement",
        db_column="reservation_id",
    )
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    methode = models.CharField(max_length=30)
    statut = models.CharField(max_length=20, default="en_attente")
    date_paiement = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "Paiement"
