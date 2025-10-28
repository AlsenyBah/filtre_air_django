from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class FiltreAir(models.Model):
    nom = models.CharField(max_length=100)
    marque = models.CharField(max_length=100, blank=True)
    type_filtre = models.CharField(max_length=50, blank=True)
    emplacement = models.CharField(max_length=100, default="Non défini")
    date_installation = models.DateField(default=timezone.now)
    etat = models.BooleanField(default=False)
    vitesse = models.PositiveIntegerField(default=0)
    capacite = models.IntegerField(default=100)
    unite_capacite = models.CharField(max_length=10, default='m³/h')
    esp_ip = models.CharField(max_length=100, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='filtres')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nom} ({self.marque})"

    class Meta:
        ordering = ['-created_at']

class CapteurLecture(models.Model):
    filtre = models.ForeignKey(FiltreAir, on_delete=models.CASCADE, related_name='capteurs')
    date_lecture = models.DateTimeField(default=timezone.now)
    temperature = models.FloatField(default=0.0)
    humidite = models.FloatField(default=0.0)

    class Meta:
        ordering = ["-date_lecture"]

    def __str__(self):
        return f"{self.filtre.nom} - {self.date_lecture.strftime('%Y-%m-%d %H:%M:%S')}"