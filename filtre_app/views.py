from django.shortcuts import render
from .models import FiltreAir

# -------------------------
# Vue principale pour afficher la page d'accueil
# -------------------------
def index(request):
    # On récupère tous les filtres avec leurs capteurs associés
    filtres = FiltreAir.objects.all()

    # On envoie les filtres et leurs capteurs au template HTML
    return render(request, "filtre_app/index.html", {"filtres": filtres})
   

# Create your views here.
