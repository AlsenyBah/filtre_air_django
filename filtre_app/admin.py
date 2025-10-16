from django.contrib import admin
from .models import FiltreAir, Capteur

@admin.register(FiltreAir)
class FiltreAirAdmin(admin.ModelAdmin):
    list_display = ("nom","marque","type_filtre","etat","vitesse")
    list_filter = ("etat","type_filtre")
    search_fields = ("nom","marque")

@admin.register(Capteur)
class CapteurAdmin(admin.ModelAdmin):
    list_display = ("filtre","date_lecture","temperature","humidite")
    list_filter = ("filtre",)
    date_hierarchy = "date_lecture"
    search_fields = ("filtre__nom","filtre__marque")