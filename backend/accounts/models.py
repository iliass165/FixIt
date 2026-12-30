from django.db import models


class Utilisateur(models.Model):
    id = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    email = models.CharField(max_length=150, unique=True)
    mot_de_passe = models.CharField(max_length=255)
    telephone = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(max_length=20)
    ville = models.CharField(max_length=80, blank=True, null=True)
    date_creation = models.DateTimeField()
    actif = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "Utilisateur"

    def __str__(self):
        return f"{self.nom} <{self.email}>"


class Client(models.Model):
    id = models.AutoField(primary_key=True)
    utilisateur = models.OneToOneField(
        Utilisateur, on_delete=models.CASCADE, related_name="client", db_column="utilisateur_id"
    )
    adresse = models.CharField(max_length=200, blank=True, null=True)
    photo = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "Client"


class Professionnel(models.Model):
    id = models.AutoField(primary_key=True)
    utilisateur = models.OneToOneField(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name="professionnel",
        db_column="utilisateur_id",
    )
    tarif_horaire = models.DecimalField(max_digits=10, decimal_places=2)
    annees_experience = models.IntegerField(default=0)
    rayon_intervention_km = models.IntegerField(blank=True, null=True)
    note_moyenne = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    nb_avis = models.IntegerField(default=0)
    disponible = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "Professionnel"
