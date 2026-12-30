from accounts.models import Professionnel
from catalog.models import Service
from django.db import models


class ProfessionnelService(models.Model):
    # Table de liaison sans colonne id (PK composite en SQL).
    # Django 5.0 n'a pas de CompositePrimaryKey : on masque la PK auto.
    professionnel = models.ForeignKey(
        Professionnel,
        on_delete=models.CASCADE,
        related_name="services",
        db_column="professionnel_id",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="professionnels",
        db_column="service_id",
    )
    tarif_specifique = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )

    class Meta:
        managed = False
        db_table = "ProfessionnelService"
        unique_together = (("professionnel", "service"),)


class Disponibilite(models.Model):
    id = models.AutoField(primary_key=True)
    professionnel = models.ForeignKey(
        Professionnel,
        on_delete=models.CASCADE,
        related_name="disponibilites",
        db_column="professionnel_id",
    )
    date = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    est_libre = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "Disponibilite"
