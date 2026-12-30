from django.db import models


class CategorieService(models.Model):
    id = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100, unique=True)
    icone = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "CategorieService"


class Service(models.Model):
    id = models.AutoField(primary_key=True)
    categorie = models.ForeignKey(
        CategorieService,
        on_delete=models.PROTECT,
        related_name="services",
        db_column="categorie_id",
    )
    nom = models.CharField(max_length=150)
    prix_base = models.DecimalField(max_digits=10, decimal_places=2)
    duree_estimee_minutes = models.IntegerField(default=60)

    class Meta:
        managed = False
        db_table = "Service"
