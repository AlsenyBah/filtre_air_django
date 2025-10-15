from django.contrib import admin
from .models import FiltreAir, Capteur

# ---------------------------------------------
# Admin pour le modèle FiltreAir
# Permet de gérer les filtres dans l'interface admin
# ---------------------------------------------
class FiltreAirAdmin(admin.ModelAdmin):
    # Champs affichés dans la liste des filtres
    list_display = ('nom', 'marque', 'type_filtre', 'etat', 'vitesse')
    # Possibilité de filtrer les filtres par état ou type
    list_filter = ('etat', 'type_filtre', 'marque')
    # Champs sur lesquels on peut chercher
    search_fields = ('nom', 'marque', 'type_filtre')

# ---------------------------------------------
# Admin pour le modèle Capteur
# Permet de visualiser les relevés de capteurs
# ---------------------------------------------
class CapteurAdmin(admin.ModelAdmin):
    list_display = ('filtre', 'date_lecture', 'temperature', 'humidite')
    list_filter = ('filtre',)
    search_fields = ('filtre__nom',)

# ---------------------------------------------
# Enregistrement des modèles avec leurs Admin
# ---------------------------------------------
admin.site.register(FiltreAir, FiltreAirAdmin)
admin.site.register(Capteur, CapteurAdmin)
