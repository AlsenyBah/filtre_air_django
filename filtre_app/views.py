from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from .models import FiltreAir, Capteur
from .serializers import FiltreAirSerializer, CapteurSerializer
import requests
import random

# Adresse locale AP de l'ESP (utilisée par les endpoints proxy)
ESP_BASE_URL = "http://192.168.4.1"

# ----------------------
# Dashboard (template)
# ----------------------
def dashboard(request):
    # page HTML qui contient le frontend JS ; on peut aussi injecter filtres via context si besoin
    return render(request, "filtre_app/dashboard.html")

# ----------------------
# CRUD FiltreAir (API simple)
# ----------------------
@api_view(["GET","POST"])
def filtre_list_create(request):
    if request.method == "GET":
        qs = FiltreAir.objects.all()
        serializer = FiltreAirSerializer(qs, many=True)
        return Response(serializer.data)
    serializer = FiltreAirSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(["GET","PUT","DELETE"])
def filtre_detail(request, pk):
    filtre = get_object_or_404(FiltreAir, pk=pk)
    if request.method == "GET":
        return Response(FiltreAirSerializer(filtre).data)
    if request.method == "PUT":
        serializer = FiltreAirSerializer(filtre, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    filtre.delete()
    return Response(status=204)

# ----------------------
# Simulated data (tests)
# ----------------------
@api_view(["GET"])
def simulated_data(request, pk):
    filtre = get_object_or_404(FiltreAir, pk=pk)
    temperature = round(random.uniform(20.0,30.0),2)
    humidite = round(random.uniform(40.0,70.0),2)
    cap = Capteur.objects.create(filtre=filtre, temperature=temperature, humidite=humidite, date_lecture=timezone.now())
    return Response(CapteurSerializer(cap).data)

# ----------------------
# ESP update endpoint (l'ESP POSTe ici)
# ----------------------
@api_view(["POST"])
def esp_update(request, pk):
    """
    L'ESP doit POSTer JSON:
    {
      "filtre_id": pk,          # facultatif si l'URL contient pk
      "etat": true,
      "vitesse": 50,
      "temperature": 25.4,
      "humidite": 55.0
    }
    """
    filtre = get_object_or_404(FiltreAir, pk=pk)
    data = request.data

    # update filtre
    if "etat" in data:
        filtre.etat = bool(data.get("etat"))
    if "vitesse" in data:
        try:
            filtre.vitesse = max(0, min(100, int(data.get("vitesse", filtre.vitesse))))
        except:
            pass
    filtre.save()

    # create capteur if data provided
    cap = None
    if "temperature" in data or "humidite" in data:
        try:
            temp = float(data.get("temperature", 0.0))
            hum = float(data.get("humidite", 0.0))
            cap = Capteur.objects.create(filtre=filtre, temperature=temp, humidite=hum, date_lecture=timezone.now())
        except:
            cap = None

    return Response({
        "filtre": FiltreAirSerializer(filtre).data,
        "capteur": CapteurSerializer(cap).data if cap else None
    })

# ----------------------
# Wi-Fi proxy endpoints (appelle l'ESP en mode AP)
# ----------------------
@api_view(["GET"])
def scan_wifi(request):
    try:
        r = requests.get(f"{ESP_BASE_URL}/scan", timeout=5)
        r.raise_for_status()
        return JsonResponse(r.json(), safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@api_view(["POST"])
def connect_wifi(request):
    try:
        r = requests.post(f"{ESP_BASE_URL}/connect", json=request.data, timeout=8)
        r.raise_for_status()
        return JsonResponse({"success": True, "message": "Commande envoyée"})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)

@api_view(["GET"])
def disconnect_wifi(request):
    try:
        r = requests.get(f"{ESP_BASE_URL}/disconnect", timeout=5)
        r.raise_for_status()
        return JsonResponse({"success": True, "message": "Déconnecté"})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)

# ----------------------
# Page Wi-Fi (template)
# ----------------------
def wifi_config_page(request):
    return render(request, "filtre_app/wifi_config.html")
