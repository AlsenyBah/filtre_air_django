from django.contrib import admin
from .models import ESP32Device, FiltreAir, CapteurLecture

# Configuration pour FiltreAir
class FiltreAirAdmin(admin.ModelAdmin):
    list_display = ('nom', 'marque', 'type_filtre', 'emplacement', 'etat', 'vitesse', 'esp_ip', 'created_by', 'created_at')
    list_filter = ('etat', 'marque', 'type_filtre', 'emplacement', 'created_at')
    search_fields = ('nom', 'marque', 'emplacement', 'esp_ip')
    readonly_fields = ('created_at', 'updated_at')
    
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
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

# CORRECTION : ESP32DeviceAdmin avec le bon champ 'filtre'
class ESP32DeviceAdmin(admin.ModelAdmin):
    list_display = ['filtre', 'name', 'device_token_short', 'is_active', 'created_at', 'last_seen']
    readonly_fields = ['device_token', 'created_at', 'last_seen', 'access_count']
    list_filter = ['is_active', 'created_at']
    search_fields = ['filtre__nom', 'name', 'device_token']
    
    def device_token_short(self, obj):
        return f"{obj.device_token[:15]}..." if obj.device_token else "N/A"
    device_token_short.short_description = 'Token Device'
    
    # Actions personnalisées
    actions = ['regenerate_tokens', 'deactivate_devices']
    
    def regenerate_tokens(self, request, queryset):
        for device in queryset:
            device.device_token = None  # Sera regénéré au save()
            device.session_token = ""
            device.save()
        self.message_user(request, f"{queryset.count()} tokens régénérés")
    regenerate_tokens.short_description = "Régénérer les tokens sélectionnés"
    
    def deactivate_devices(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} devices désactivés")
    deactivate_devices.short_description = "Désactiver les devices sélectionnés"

# Enregistrement des models dans l'admin
admin.site.register(FiltreAir, FiltreAirAdmin)
admin.site.register(CapteurLecture, CapteurLectureAdmin)
admin.site.register(ESP32Device, ESP32DeviceAdmin)

# Personnalisation du titre de l'admin
admin.site.site_header = "Administration Filtre Air"
admin.site.site_title = "Filtre Air Admin"
admin.site.index_title = "Gestion des Filtres et Capteurs"