from accounts.models import Client, Professionnel
from bookings.models import Reservation
from django.db import models


class Evaluation(models.Model):
    id = models.AutoField(primary_key=True)
    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.CASCADE,
        related_name="evaluation",
        db_column="reservation_id",
    )
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="evaluations", db_column="client_id"
    )
    professionnel = models.ForeignKey(
        Professionnel,
        on_delete=models.PROTECT,
        related_name="evaluations",
        db_column="professionnel_id",
    )
    note = models.IntegerField()
    commentaire = models.TextField(blank=True, null=True)
    date_evaluation = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "Evaluation"
