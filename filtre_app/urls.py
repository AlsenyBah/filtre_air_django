from django.urls import path
from . import views

app_name = "filtre_app"

urlpatterns = [
    # UI
    path("", views.dashboard, name="dashboard"),
    path("wifi/", views.wifi_config_page, name="wifi_config"),

    # API filtres
    path("api/filtres/", views.filtre_list_create, name="filtre_list_create"),
    path("api/filtres/<int:pk>/", views.filtre_detail, name="filtre_detail"),
    path("api/filtres/<int:pk>/simulated_data/", views.simulated_data, name="simulated_data"),

    # ESP
    path("api/filtres/<int:pk>/esp_update/", views.esp_update, name="esp_update"),

    # Wi-Fi proxy
    path("api/scan_wifi/", views.scan_wifi, name="scan_wifi"),
    path("api/connect_wifi/", views.connect_wifi, name="connect_wifi"),
    path("api/disconnect_wifi/", views.disconnect_wifi, name="disconnect_wifi"),
]
