from rest_framework import serializers
from .models import FiltreAir, Capteur

class FiltreAirSerializer(serializers.ModelSerializer):
    class Meta:
        model = FiltreAir
        fields = '__all__'

class CapteurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Capteur
        fields = '__all__'
