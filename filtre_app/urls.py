# from django.urls import path, include
# from rest_framework import routers
# from . import views

# router = routers.DefaultRouter()
# router.register(r'filtres', views.FiltreAirViewSet, basename='filtre')
# router.register(r'capteurs', views.CapteurLectureViewSet, basename='capteur')

# urlpatterns = [
#     # Authentification
#     path('login/', views.login_view, name='login'),
#     path('register/', views.register_view, name='register'),
#     path('logout/', views.logout_view, name='logout'),
    
#     # Templates protégés
#     path('', views.dashboard, name='dashboard'),
#     path('gestion-filtres/', views.gestion_filtres, name='gestion_filtres'),
#     path('filtre/<int:pk>/', views.filtre_detail, name='filtre_detail'),
    
#     # API endpoints
#     path('api/filtres/<int:pk>/esp_update_public/', views.esp_update_public, name='esp_update_public'),
#     path('api/filtres/<int:pk>/esp_get_state/', views.esp_get_state, name='esp_get_state'),
#     path('api/filtres/<int:pk>/send_command/', views.send_command_to_esp, name='send_command_to_esp'),
#     path('api/', include(router.urls)),

#     # Wi-Fi configuration
#     path('wifi/', views.wifi_config_page, name='wifi_config'),
#     path('api/wifi/scan/', views.scan_wifi, name='scan_wifi'),
#     path('api/wifi/connect/', views.connect_wifi, name='connect_wifi'),
#     path('api/wifi/disconnect/', views.disconnect_wifi, name='disconnect_wifi'),
# ]



from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'filtres', views.FiltreAirViewSet, basename='filtre')
router.register(r'capteurs', views.CapteurLectureViewSet, basename='capteur')

urlpatterns = [
    # Authentification
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Templates protégés
    path('', views.dashboard, name='dashboard'),
    path('gestion-filtres/', views.gestion_filtres, name='gestion_filtres'),
    path('filtre/<int:pk>/', views.filtre_detail, name='filtre_detail'),
    
    # MODIFICATION: Endpoints ESP32 sécurisés
    path('api/filtres/<int:pk>/esp_update_public/', views.esp_update_public, name='esp_update_public'),
    path('api/filtres/<int:pk>/esp_get_state/', views.esp_get_state, name='esp_get_state'),
    path('api/filtres/<int:pk>/send_command/', views.send_command_to_esp, name='send_command_to_esp'),
    
    # NOUVELLES URLs: Gestion des tokens
    path('api/esp/session/', views.create_esp32_session, name='create_esp32_session'),
    path('api/filtres/<int:pk>/esp_config/', views.get_esp32_config, name='get_esp32_config'),
    
    # API REST
    path('api/', include(router.urls)),

    # Wi-Fi configuration
    path('wifi/', views.wifi_config_page, name='wifi_config'),
    path('api/wifi/scan/', views.scan_wifi, name='scan_wifi'),
    path('api/wifi/connect/', views.connect_wifi, name='connect_wifi'),
    path('api/wifi/disconnect/', views.disconnect_wifi, name='disconnect_wifi'),
]