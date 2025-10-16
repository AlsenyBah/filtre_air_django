from rest_framework import serializers
from .models import FiltreAir, Capteur

class CapteurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Capteur
        fields = ["id", "filtre", "date_lecture", "temperature", "humidite"]
        read_only_fields = ["id", "date_lecture"]

class FiltreAirSerializer(serializers.ModelSerializer):
    derniere_lecture = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = FiltreAir
        fields = ["id","nom","marque","type_filtre","emplacement","date_installation","etat","vitesse","capacite","derniere_lecture"]

    def get_derniere_lecture(self, obj):
        last = obj.capteurs.first()
        if not last:
            return None
        return {"temperature": last.temperature, "humidite": last.humidite, "date_lecture": last.date_lecture}
