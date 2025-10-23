# filtre_app/serializers.py
from rest_framework import serializers
from .models import FiltreAir, CapteurLecture

class FiltreAirSerializer(serializers.ModelSerializer):
    class Meta:
        model = FiltreAir
        fields = '__all__'

class CapteurLectureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CapteurLecture
        fields = '__all__'
