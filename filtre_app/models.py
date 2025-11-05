# from django.db import models
# from django.utils import timezone
# from django.contrib.auth.models import User

# class FiltreAir(models.Model):
#     nom = models.CharField(max_length=100)
#     marque = models.CharField(max_length=100, blank=True)
#     type_filtre = models.CharField(max_length=50, blank=True)
#     emplacement = models.CharField(max_length=100, default="Non défini")
#     date_installation = models.DateField(default=timezone.now)
#     etat = models.BooleanField(default=False)
#     vitesse = models.PositiveIntegerField(default=0)
#     capacite = models.IntegerField(default=100)
#     unite_capacite = models.CharField(max_length=10, default='m³/h')
#     esp_ip = models.CharField(max_length=100, blank=True)
#     created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='filtres')
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.nom} ({self.marque})"

#     class Meta:
#         ordering = ['-created_at']

# class CapteurLecture(models.Model):
#     filtre = models.ForeignKey(FiltreAir, on_delete=models.CASCADE, related_name='capteurs')
#     date_lecture = models.DateTimeField(default=timezone.now)
#     temperature = models.FloatField(default=0.0)
#     humidite = models.FloatField(default=0.0)

#     class Meta:
#         ordering = ["-date_lecture"]

#     def __str__(self):
#         return f"{self.filtre.nom} - {self.date_lecture.strftime('%Y-%m-%d %H:%M:%S')}"


from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import secrets
from django.db.models.signals import post_save
from django.dispatch import receiver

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

# NOUVEAU MODÈLE: ESP32Device
class ESP32Device(models.Model):
    name = models.CharField(max_length=100, default="ESP32 Device")
    device_token = models.CharField(max_length=100, unique=True, default=secrets.token_urlsafe)
    session_token = models.CharField(max_length=100, blank=True)
    session_expires = models.DateTimeField(null=True)
    filtre = models.OneToOneField('FiltreAir', on_delete=models.CASCADE, related_name='esp_device')
    is_active = models.BooleanField(default=True)
    access_count = models.IntegerField(default=0)
    last_seen = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def generate_session_token(self, duration_hours=1):
        """Génère un nouveau token de session aléatoire"""
        if not self.is_active:
            raise ValueError("Device désactivé")
        
        self.session_token = secrets.token_urlsafe(32)
        self.session_expires = timezone.now() + timezone.timedelta(hours=duration_hours)
        self.save()
        return self.session_token
    
    def verify_session_token(self, token_to_verify):
        """Vérifie un token de session"""
        if not self.is_active:
            return False
        
        self.access_count += 1
        self.last_seen = timezone.now()
        self.save()
        
        return (
            self.session_token == token_to_verify and 
            self.session_expires > timezone.now()
        )
    
    def revoke(self):
        """Révoque le device"""
        self.is_active = False
        self.session_token = ""
        self.save()
    
    def save(self, *args, **kwargs):
        if not self.device_token:
            self.device_token = secrets.token_urlsafe(32)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} - {self.filtre.nom}"

# SIGNAL: Création automatique d'ESP32Device
@receiver(post_save, sender=FiltreAir)
def create_esp32_device(sender, instance, created, **kwargs):
    if created and not hasattr(instance, 'esp_device'):
        ESP32Device.objects.create(
            name=f"ESP32 - {instance.nom}",
            filtre=instance
        )