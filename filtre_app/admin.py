from django.contrib import admin
from .models import FiltreAir, Capteur

class FiltreAirAdmin(admin.ModelAdmin):
    list_display = ("nom", "marque", "type_filtre", "capacite", "date_installation") 
    search_fields = ("nom", "marque", "type_filtre")
    list_filter = ("marque", "type_filtre", "date_installation")
class CapteurAdmin(admin.ModelAdmin):
    list_display = ("filtre", "temperature", "humidite", "date_lecture")
    search_fields = ("filtre__nom",)
    list_filter = ("date_lecture",)





# Register your models here.
admin.site.register(FiltreAir, FiltreAirAdmin)
admin.site.register(Capteur, CapteurAdmin)
