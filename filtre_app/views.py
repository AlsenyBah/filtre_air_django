from django.shortcuts import render, get_object_or_404
from rest_framework import viewsets
from .models import FiltreAir, Capteur
from .serializers import FiltreAirSerializer, CapteurSerializer

# -------------------------
# API ViewSets pour DRF
# -------------------------
class FiltreAirViewSet(viewsets.ModelViewSet):
    """
    Vue API pour gérer les filtres via REST (GET, POST, PATCH, DELETE)
    """
    queryset = FiltreAir.objects.all()
    serializer_class = FiltreAirSerializer

class CapteurViewSet(viewsets.ModelViewSet):
    """
    Vue API pour gérer les capteurs via REST
    """
    queryset = Capteur.objects.all()
    serializer_class = CapteurSerializer

# -------------------------
# Vues côté front-end
# -------------------------
def home(request):
    """
    Vue de la page d'accueil
    """
    return render(request, "filtre_app/home.html")


def dashboard(request):
    """
    Vue du dashboard affichant tous les filtres
    """
    filtres = FiltreAir.objects.all()
    return render(request, "filtre_app/dashboard.html", {"filtres": filtres})


def gestion_filtres(request):
    """
    Vue de gestion des filtres (ajout simple)
    """
    if request.method == "POST":
        nom = request.POST.get("nom")
        marque = request.POST.get("marque")
        type_filtre = request.POST.get("type_filtre")
        if nom and marque and type_filtre:
            FiltreAir.objects.create(nom=nom, marque=marque, type_filtre=type_filtre)
    filtres = FiltreAir.objects.all()
    return render(request, "filtre_app/gestion_filtres.html", {"filtres": filtres})


def filtre_detail(request, filtre_id):
    """
    Vue affichant les détails d'un filtre et les données de ses capteurs
    """
    filtre = get_object_or_404(FiltreAir, id=filtre_id)
    capteurs = Capteur.objects.filter(filtre=filtre).order_by('-date_lecture')
    return render(request, "filtre_app/filtre_detail.html", {
        "filtre": filtre,
        "capteurs": capteurs
    })
