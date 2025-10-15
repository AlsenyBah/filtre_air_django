from django.db import models

# -------------------------
# Modèle FiltreAir
# -------------------------
class FiltreAir(models.Model):
    """
    Représente un filtre d'air dans le système
    """
    nom = models.CharField(max_length=100, help_text="Nom du filtre")
    marque = models.CharField(max_length=100, help_text="Marque du filtre")
    type_filtre = models.CharField(max_length=50, help_text="Type du filtre (HEPA, charbon, etc.)")
    emplacement = models.CharField(max_length=100, blank=True, null=True, help_text="Emplacement du filtre")
    date_installation = models.DateField(blank=True, null=True, help_text="Date d'installation du filtre")
    etat = models.BooleanField(default=False, help_text="État du ventilateur (ON/OFF)")
    vitesse = models.IntegerField(default=0, help_text="Vitesse du ventilateur (0-100%)")

    def __str__(self):
        return f"{self.nom} ({self.marque})"


# -------------------------
# Modèle Capteur
# -------------------------
class Capteur(models.Model):
    """
    Représente un capteur associé à un filtre
    """
    filtre = models.ForeignKey(FiltreAir, on_delete=models.CASCADE, related_name="capteurs")
    date_lecture = models.DateTimeField(auto_now_add=True, help_text="Date et heure de lecture")
    temperature = models.FloatField(help_text="Température mesurée en °C")
    humidite = models.FloatField(help_text="Humidité mesurée en %")

    def __str__(self):
        return f"Capteur du filtre {self.filtre.nom} le {self.date_lecture}"
