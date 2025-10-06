from django.db import models

# -------------------------
# Model côté ONE : FiltreAir (entité FiltreAir)
# Chaque filtre peut avoir plusieurs capteurs (relation One-to-Many)
# -------------------------
class FiltreAir(models.Model):
    nom = models.CharField(max_length=100)  # Nom du filtre (ex: "HEPA-2000")
    marque = models.CharField(max_length=100)  # Marque du filtre (ex: "Dyson")
    type_filtre = models.CharField(max_length=100)  # Type de filtre (HEPA, charbon actif, etc.)
    capacite = models.IntegerField(help_text="Capacité en m3/h")  # Capacité de traitement d'air
    date_installation = models.DateField()  # Date d'installation du filtre

    def __str__(self):
        # Affichage lisible dans l'admin ou le shell
        return f"{self.nom} ({self.marque})"


# -------------------------
# Model côté MANY : Capteur (entité Capteur)
# Chaque capteur appartient à un seul filtre
# -------------------------
class Capteur(models.Model):
    filtre = models.ForeignKey(
        FiltreAir, 
        on_delete=models.CASCADE,   # Si le filtre est supprimé, tous ses capteurs le sont aussi
        related_name="capteurs"    # Permet d'accéder aux capteurs depuis l'objet FiltreAir
    )
    temperature = models.FloatField()  # Température mesurée par le capteur en °C
    humidite = models.FloatField()     # Humidité mesurée par le capteur en %
    date_lecture = models.DateTimeField()  # Date et heure de la lecture du capteur

    def __str__(self):
        # Affichage lisible dans l'admin ou le shell
        return f"{self.temperature}°C - {self.humidite}%"


# Create your models here.
