from django.urls import path, include
from rest_framework import routers
from .views import (
    FiltreAirViewSet, CapteurViewSet,
    home, dashboard, gestion_filtres, filtre_detail
)

# -------------------------
# Route API pour DRF
# -------------------------
router = routers.DefaultRouter()
router.register(r'filtres', FiltreAirViewSet)
router.register(r'capteurs', CapteurViewSet)

# -------------------------
# Routes front-end
# -------------------------
urlpatterns = [
    path('', home, name='home'),  # Accueil
    path('dashboard/', dashboard, name='dashboard'),
    path('gestion/', gestion_filtres, name='gestion_filtres'),
    path('filtre/<int:filtre_id>/', filtre_detail, name='filtre_detail'),
    path('api/', include(router.urls)),  # API
]
