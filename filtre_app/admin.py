from django.contrib import admin
from .models import FiltreAir, CapteurLecture

# Configuration pour FiltreAir
class FiltreAirAdmin(admin.ModelAdmin):
    list_display = ('nom', 'marque', 'type_filtre', 'emplacement', 'etat', 'vitesse', 'esp_ip', 'created_by', 'created_at')
    list_filter = ('etat', 'marque', 'type_filtre', 'emplacement', 'created_at')
    search_fields = ('nom', 'marque', 'emplacement', 'esp_ip')
    readonly_fields = ('created_at', 'updated_at')
    
    # Groupement des champs dans l'admin
    fieldsets = (
        ('Informations générales', {
            'fields': ('nom', 'marque', 'type_filtre', 'emplacement')
        }),
        ('Configuration technique', {
            'fields': ('capacite', 'unite_capacite', 'date_installation')
        }),
        ('Contrôle en temps réel', {
            'fields': ('etat', 'vitesse', 'esp_ip')
        }),
        ('Métadonnées', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

# Configuration pour CapteurLecture
class CapteurLectureAdmin(admin.ModelAdmin):
    list_display = ('filtre', 'temperature', 'humidite', 'date_lecture')
    list_filter = ('filtre', 'date_lecture')
    search_fields = ('filtre__nom',)
    readonly_fields = ('date_lecture',)
    date_hierarchy = 'date_lecture'
    
    # Désactiver l'ajout manuel (les lectures viennent seulement de l'ESP)
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

# Enregistrement des models dans l'admin
admin.site.register(FiltreAir, FiltreAirAdmin)
admin.site.register(CapteurLecture, CapteurLectureAdmin)

# Personnalisation du titre de l'admin
admin.site.site_header = "Administration Filtre Air"
admin.site.site_title = "Filtre Air Admin"
admin.site.index_title = "Gestion des Filtres et Capteurs"