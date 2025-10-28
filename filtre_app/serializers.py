from rest_framework import serializers
from .models import FiltreAir, CapteurLecture

class FiltreAirSerializer(serializers.ModelSerializer):
    class Meta:
        model = FiltreAir
        fields = '__all__'
        read_only_fields = ('created_by', 'created_at', 'updated_at')

    def update(self, instance, validated_data):
        # Comportement intelligent : ON=50%, OFF=0%
        if 'etat' in validated_data:
            new_etat = validated_data['etat']
            if new_etat and not instance.etat:  # Passage de OFF à ON
                validated_data['vitesse'] = 50  # Vitesse à 50% quand on allume
            elif not new_etat and instance.etat:  # Passage de ON à OFF
                validated_data['vitesse'] = 0   # Vitesse à 0 quand on éteint
        
        # Si on change seulement la vitesse, mettre à jour l'état en conséquence
        if 'vitesse' in validated_data:
            new_vitesse = validated_data['vitesse']
            if new_vitesse > 0 and not instance.etat:
                validated_data['etat'] = True   # Allumer si vitesse > 0
            elif new_vitesse == 0 and instance.etat:
                validated_data['etat'] = False  # Éteindre si vitesse = 0
        
        return super().update(instance, validated_data)

class CapteurLectureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CapteurLecture
        fields = '__all__'