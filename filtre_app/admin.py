# filtre_app/admin.py
from django.contrib import admin
from .models import FiltreAir, CapteurLecture

@admin.register(FiltreAir)
class FiltreAirAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'marque', 'type_filtre', 'etat', 'vitesse', 'capacite', 'unite_capacite', 'esp_ip')
    list_editable = ('etat', 'vitesse')
    search_fields = ('nom', 'marque', 'emplacement', 'esp_ip')

@admin.register(CapteurLecture)
class CapteurLectureAdmin(admin.ModelAdmin):
    list_display = ('id', 'filtre', 'date_lecture', 'temperature', 'humidite')
    list_filter = ('filtre',)
    readonly_fields = ('date_lecture',)
