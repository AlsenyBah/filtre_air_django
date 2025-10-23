# filtre_app/urls.py
from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'filtres', views.FiltreAirViewSet)
router.register(r'capteurs', views.CapteurLectureViewSet)

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('gestion-filtres/', views.gestion_filtres, name='gestion_filtres'),
    path('filtre/<int:pk>/', views.filtre_detail, name='filtre_detail'),
    path('wifi/', views.wifi_config_page, name='wifi_config'),
    path('api/filtres/<int:pk>/esp_update/', views.esp_update, name='esp_update'),
    path('api/filtres/<int:pk>/send_command/', views.send_command_to_esp, name='send_command_to_esp'),
    path('api/wifi/scan/', views.scan_wifi, name='scan_wifi'),
    path('api/wifi/connect/', views.connect_wifi, name='connect_wifi'),
    path('api/wifi/disconnect/', views.disconnect_wifi, name='disconnect_wifi'),
    path('api/', include(router.urls)),
]
