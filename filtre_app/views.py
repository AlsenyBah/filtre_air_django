# filtre_app/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import viewsets
from rest_framework import status
from .models import FiltreAir, CapteurLecture
from .serializers import FiltreAirSerializer, CapteurLectureSerializer
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import requests

# -------------------------
# Vues templates
# -------------------------
def dashboard(request):
    filtres = FiltreAir.objects.all()
    return render(request, 'filtre_app/dashboard.html', {'filtres': filtres})

def gestion_filtres(request):
    filtres = FiltreAir.objects.all()
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            FiltreAir.objects.create(
                nom=request.POST.get('nom'),
                marque=request.POST.get('marque', ''),
                type_filtre=request.POST.get('type_filtre', ''),
                emplacement=request.POST.get('emplacement', ''),
                capacite=request.POST.get('capacite') or 100,
            )
            return redirect('gestion_filtres')
        elif action == 'update':
            pk = request.POST.get('id')
            f = get_object_or_404(FiltreAir, pk=pk)
            f.nom = request.POST.get('nom', f.nom)
            f.marque = request.POST.get('marque', f.marque)
            f.type_filtre = request.POST.get('type_filtre', f.type_filtre)
            f.emplacement = request.POST.get('emplacement', f.emplacement)
            f.capacite = request.POST.get('capacite', f.capacite)
            f.esp_ip = request.POST.get('esp_ip', f.esp_ip)
            f.save()
            return redirect('gestion_filtres')
        elif action == 'delete':
            pk = request.POST.get('id')
            get_object_or_404(FiltreAir, pk=pk).delete()
            return redirect('gestion_filtres')
    return render(request, 'filtre_app/gestion_filtres.html', {'filtres': filtres})

def filtre_detail(request, pk):
    filtre = get_object_or_404(FiltreAir, pk=pk)
    capteurs = filtre.capteurs.all()[:5]  # dernières 5 lectures
    serializer = CapteurLectureSerializer(capteurs, many=True)
    capteurs = serializer.data  # c'est déjà une liste de dicts
    return render(request, 'filtre_app/filtre_detail.html', {'filtre': filtre, 'capteurs': capteurs})


def wifi_config_page(request):
    return render(request, 'filtre_app/wifi_config.html')

# -------------------------
# API ViewSets (CRUD)
# -------------------------
class FiltreAirViewSet(viewsets.ModelViewSet):
    queryset = FiltreAir.objects.all()
    serializer_class = FiltreAirSerializer

class CapteurLectureViewSet(viewsets.ModelViewSet):
    queryset = CapteurLecture.objects.all()
    serializer_class = CapteurLectureSerializer

# -------------------------
# Endpoint pour que l'ESP envoie ses données (POST)
# URL: /api/filtres/<pk>/esp_update/
# -------------------------
@api_view(['POST'])
def esp_update(request, pk):
    """
    Payload attendu:
    {
      "etat": true,
      "vitesse": 50,
      "temperature": 24.5,
      "humidite": 55.1
    }
    """
    filtre = get_object_or_404(FiltreAir, pk=pk)
    data = request.data

    # Sauvegarde lecture capteur
    try:
        cap = CapteurLecture.objects.create(
            filtre=filtre,
            temperature=float(data.get('temperature', 0.0)),
            humidite=float(data.get('humidite', 0.0)),
            date_lecture=timezone.now()
        )
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # Mettre à jour état/vitesse si fournis
    filtre.etat = bool(data.get('etat', filtre.etat))
    filtre.vitesse = int(data.get('vitesse', filtre.vitesse))
    filtre.save()

    # Broadcast via Channels pour mettre à jour les frontends en temps réel
    channel_layer = get_channel_layer()
    payload = {
        'id': filtre.id,
        'etat': filtre.etat,
        'vitesse': filtre.vitesse,
        'temperature': cap.temperature,
        'humidite': cap.humidite,
        'date_lecture': cap.date_lecture.isoformat()
    }
    async_to_sync(channel_layer.group_send)(
        "dashboard", {"type": "filtre.update", "data": payload}
    )

    return Response({"success": True, "data": payload})

# -------------------------
# Endpoint pour envoyer commande au ESP (optionnel)
# On essaye de poster vers l'ESP (si esp_ip renseigné); sinon on retourne erreur.
# -------------------------
@api_view(['POST'])
def send_command_to_esp(request, pk):
    filtre = get_object_or_404(FiltreAir, pk=pk)
    cmd = request.data  # ex: {"action":"set","vitesse":40} ou {"action":"toggle"}
    if not filtre.esp_ip:
        return Response({"success": False, "message": "esp_ip non configuré"}, status=400)
    url = filtre.esp_ip.rstrip('/') + "/command"  # convention: ESP exposes /command
    try:
        r = requests.post(url, json=cmd, timeout=5)
        r.raise_for_status()
        return Response({"success": True, "esp_response": r.json()})
    except Exception as e:
        return Response({"success": False, "message": str(e)}, status=500)

# -------------------------
# Endpoints Wi-Fi proxys (optionnel) - ils appellent l'ESP en AP (192.168.4.1)
# -------------------------
ESP_BASE_URL = "http://192.168.4.1"  # AP par défaut si l'ESP est en mode configuration

@api_view(['GET'])
def scan_wifi(request):
    try:
        r = requests.get(f"{ESP_BASE_URL}/scan", timeout=5)
        r.raise_for_status()
        return JsonResponse(r.json(), safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@api_view(['POST'])
def connect_wifi(request):
    try:
        r = requests.post(f"{ESP_BASE_URL}/connect", json=request.data, timeout=8)
        r.raise_for_status()
        return JsonResponse({"success": True, "message": "Connexion en cours"})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)

@api_view(['GET'])
def disconnect_wifi(request):
    try:
        r = requests.get(f"{ESP_BASE_URL}/disconnect", timeout=5)
        r.raise_for_status()
        return JsonResponse({"success": True, "message": "Déconnecté"})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)
