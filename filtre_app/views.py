# from django.shortcuts import render, get_object_or_404, redirect
# from django.http import JsonResponse
# from django.utils import timezone
# from django.contrib.auth import login, logout, authenticate
# from django.contrib.auth.decorators import login_required
# from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# from django.contrib import messages
# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.response import Response
# from rest_framework import viewsets, status, permissions
# from rest_framework.permissions import IsAuthenticated, AllowAny
# from .models import FiltreAir, CapteurLecture
# from .serializers import FiltreAirSerializer, CapteurLectureSerializer
# from .permissions import IsOwner
# import requests

# # VIEWSETS API
# class FiltreAirViewSet(viewsets.ModelViewSet):
#     serializer_class = FiltreAirSerializer
#     permission_classes = [IsAuthenticated, IsOwner]
    
#     def get_queryset(self):
#         return FiltreAir.objects.filter(created_by=self.request.user)
    
#     def perform_create(self, serializer):
#         serializer.save(created_by=self.request.user)

# class CapteurLectureViewSet(viewsets.ModelViewSet):
#     serializer_class = CapteurLectureSerializer
#     permission_classes = [IsAuthenticated, IsOwner]
    
#     def get_queryset(self):
#         return CapteurLecture.objects.filter(filtre__created_by=self.request.user)

# # VUES D'AUTHENTIFICATION
# def login_view(request):
#     if request.user.is_authenticated:
#         return redirect('dashboard')
    
#     if request.method == 'POST':
#         form = AuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             username = form.cleaned_data.get('username')
#             password = form.cleaned_data.get('password')
#             user = authenticate(username=username, password=password)
#             if user is not None:
#                 login(request, user)
#                 messages.success(request, f'Bienvenue {username}!')
#                 return redirect('dashboard')
#         messages.error(request, 'Nom d utilisateur ou mot de passe incorrect.')
#     else:
#         form = AuthenticationForm()
    
#     return render(request, 'filtre_app/login.html', {'form': form})

# def register_view(request):
#     if request.user.is_authenticated:
#         return redirect('dashboard')
    
#     if request.method == 'POST':
#         form = UserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)
#             messages.success(request, 'Compte créé avec succès!')
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Erreur lors de la création du compte.')
#     else:
#         form = UserCreationForm()
    
#     return render(request, 'filtre_app/register.html', {'form': form})

# @login_required
# def logout_view(request):
#     logout(request)
#     messages.success(request, 'Vous avez été déconnecté.')
#     return redirect('login')

# # VUES TEMPLATES
# @login_required
# def dashboard(request):
#     filtres = FiltreAir.objects.filter(created_by=request.user)
#     return render(request, 'filtre_app/dashboard.html', {
#         'filtres': filtres,
#         'user': request.user
#     })

# @login_required
# def gestion_filtres(request):
#     filtres = FiltreAir.objects.filter(created_by=request.user)
    
#     if request.method == 'POST':
#         action = request.POST.get('action')
        
#         if action == 'add':
#             filtre = FiltreAir.objects.create(
#                 nom=request.POST.get('nom'),
#                 marque=request.POST.get('marque', ''),
#                 type_filtre=request.POST.get('type_filtre', ''),
#                 emplacement=request.POST.get('emplacement', ''),
#                 capacite=request.POST.get('capacite') or 100,
#                 created_by=request.user
#             )
#             messages.success(request, f'Filtre {filtre.nom} créé avec succès!')
#             return redirect('gestion_filtres')
            
#         elif action == 'update':
#             pk = request.POST.get('id')
#             filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
#             filtre.nom = request.POST.get('nom', filtre.nom)
#             filtre.marque = request.POST.get('marque', filtre.marque)
#             filtre.type_filtre = request.POST.get('type_filtre', filtre.type_filtre)
#             filtre.emplacement = request.POST.get('emplacement', filtre.emplacement)
#             filtre.capacite = request.POST.get('capacite', filtre.capacite)
#             filtre.esp_ip = request.POST.get('esp_ip', filtre.esp_ip)
#             filtre.save()
#             messages.success(request, f'Filtre {filtre.nom} mis à jour!')
#             return redirect('gestion_filtres')
            
#         elif action == 'delete':
#             pk = request.POST.get('id')
#             filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
#             filtre_nom = filtre.nom
#             filtre.delete()
#             messages.success(request, f'Filtre {filtre_nom} supprimé!')
#             return redirect('gestion_filtres')
    
#     return render(request, 'filtre_app/gestion_filtres.html', {
#         'filtres': filtres,
#         'user': request.user
#     })

# @login_required
# def filtre_detail(request, pk):
#     filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
#     capteurs = filtre.capteurs.all().order_by('-date_lecture')[:10]
    
#     # Préparer les données pour le template
#     capteurs_data = [
#         {
#             'temperature': c.temperature,
#             'humidite': c.humidite,
#             'date_lecture': c.date_lecture.isoformat()
#         }
#         for c in capteurs
#     ]
    
#     filtre_data = {
#         'id': filtre.id,
#         'etat': filtre.etat,
#         'vitesse': filtre.vitesse
#     }
    
#     return render(request, 'filtre_app/filtre_detail.html', {
#         'filtre': filtre, 
#         'capteurs': capteurs,
#         'capteurs_data': capteurs_data,
#         'filtre_data': filtre_data,
#         'user': request.user
#     })

# # ENDPOINT PUBLIC POUR ESP32 - ÉCRITURE CAPTEURS
# @api_view(['POST'])
# @permission_classes([AllowAny])
# def esp_update_public(request, pk):
#     """
#     Endpoint PUBLIC pour ESP - Ne met à jour QUE les capteurs
#     """
#     try:
#         filtre = FiltreAir.objects.get(pk=pk)
#     except FiltreAir.DoesNotExist:
#         return Response({"error": "Filtre non trouvé"}, status=404)
    
#     data = request.data
#     print(f"Donnees ESP reçues pour filtre {pk}: {data}")

#     # SAUVEGARDER SEULEMENT les lectures capteurs
#     try:
#         CapteurLecture.objects.create(
#             filtre=filtre,
#             temperature=float(data.get('temperature', 0.0)),
#             humidite=float(data.get('humidite', 0.0)),
#         )
#     except Exception as e:
#         return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

#     # NE PAS METTRE À JOUR l'état/vitesse depuis l'ESP
#     return Response({
#         "success": True, 
#         "message": "Donnees capteurs reçues",
#         "filtre_id": filtre.id,
#         "filtre_nom": filtre.nom
#     })

# # ENDPOINT PUBLIC POUR ESP32 - LECTURE ÉTAT
# @api_view(['GET'])
# @permission_classes([AllowAny])
# def esp_get_state(request, pk):
#     """Endpoint PUBLIC pour que l'ESP récupère l'état"""
#     try:
#         filtre = FiltreAir.objects.get(pk=pk)
#         return Response({
#             "etat": filtre.etat,
#             "vitesse": filtre.vitesse,
#             "filtre_id": filtre.id,
#             "filtre_nom": filtre.nom
#         })
#     except FiltreAir.DoesNotExist:
#         return Response({"error": "Filtre non trouvé"}, status=404)

# # ENDPOINT POUR ENVOYER COMMANDE À ESP
# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def send_command_to_esp(request, pk):
#     """Envoyer une commande à l'ESP depuis l'interface web"""
#     filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
    
#     if not filtre.esp_ip:
#         return Response(
#             {"success": False, "message": "Adresse IP ESP non configurée"}, 
#             status=400
#         )
    
#     # Préparer la commande pour l'ESP
#     command_data = request.data
    
#     try:
#         # Envoyer la commande à l'ESP
#         url = f"{filtre.esp_ip.rstrip('/')}/command"
#         response = requests.post(url, json=command_data, timeout=5)
#         response.raise_for_status()
        
#         return Response({
#             "success": True, 
#             "esp_response": response.json(),
#             "message": "Commande envoyée à l'ESP"
#         })
#     except Exception as e:
#         return Response({
#             "success": False, 
#             "message": f"Erreur communication ESP: {str(e)}"
#         }, status=500)
    

# @login_required
# def wifi_config_page(request):
#     """Page de configuration Wi-Fi pour l'ESP"""
#     return render(request, 'filtre_app/wifi_config.html', {
#         'user': request.user
#     })

# # ENDPOINTS WI-FI POUR L'ESP
# ESP_BASE_URL = "http://192.168.4.1"  # IP par défaut de l'ESP en mode AP

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def scan_wifi(request):
#     """Scanner les réseaux Wi-Fi via l'ESP"""
#     try:
#         response = requests.get(f"{ESP_BASE_URL}/scan", timeout=10)
#         response.raise_for_status()
#         return JsonResponse(response.json(), safe=False)
#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=500)

# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def connect_wifi(request):
#     """Connecter l'ESP à un réseau Wi-Fi"""
#     try:
#         response = requests.post(
#             f"{ESP_BASE_URL}/connect", 
#             json=request.data, 
#             timeout=15
#         )
#         response.raise_for_status()
#         return JsonResponse({
#             "success": True, 
#             "message": "Connexion Wi-Fi en cours",
#             "response": response.json()
#         })
#     except Exception as e:
#         return JsonResponse({
#             "success": False, 
#             "message": str(e)
#         }, status=500)

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def disconnect_wifi(request):
#     """Déconnecter l'ESP du Wi-Fi"""
#     try:
#         response = requests.get(f"{ESP_BASE_URL}/disconnect", timeout=5)
#         response.raise_for_status()
#         return JsonResponse({
#             "success": True, 
#             "message": "Déconnecté",
#             "response": response.json()
#         })
#     except Exception as e:
#         return JsonResponse({
#             "success": False, 
#             "message": str(e)
#         }, status=500)    



from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import viewsets, status, permissions
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import FiltreAir, CapteurLecture, ESP32Device
from .serializers import FiltreAirSerializer, CapteurLectureSerializer
from .permissions import IsOwner, ESP32StrictPermission, ESP32DevicePermission
import requests
import secrets

# VIEWSETS API
class FiltreAirViewSet(viewsets.ModelViewSet):
    serializer_class = FiltreAirSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return FiltreAir.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class CapteurLectureViewSet(viewsets.ModelViewSet):
    serializer_class = CapteurLectureSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return CapteurLecture.objects.filter(filtre__created_by=self.request.user)

# VUES D'AUTHENTIFICATION (EXISTANTES)
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {username}!')
                return redirect('dashboard')
        messages.error(request, 'Nom d utilisateur ou mot de passe incorrect.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'filtre_app/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Erreur lors de la création du compte.')
    else:
        form = UserCreationForm()
    
    return render(request, 'filtre_app/register.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('login')

# VUES TEMPLATES (EXISTANTES)
@login_required
def dashboard(request):
    filtres = FiltreAir.objects.filter(created_by=request.user)
    return render(request, 'filtre_app/dashboard.html', {
        'filtres': filtres,
        'user': request.user
    })

@login_required
def gestion_filtres(request):
    filtres = FiltreAir.objects.filter(created_by=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            filtre = FiltreAir.objects.create(
                nom=request.POST.get('nom'),
                marque=request.POST.get('marque', ''),
                type_filtre=request.POST.get('type_filtre', ''),
                emplacement=request.POST.get('emplacement', ''),
                capacite=request.POST.get('capacite') or 100,
                created_by=request.user
            )
            messages.success(request, f'Filtre {filtre.nom} créé avec succès!')
            return redirect('gestion_filtres')
            
        elif action == 'update':
            pk = request.POST.get('id')
            filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
            filtre.nom = request.POST.get('nom', filtre.nom)
            filtre.marque = request.POST.get('marque', filtre.marque)
            filtre.type_filtre = request.POST.get('type_filtre', filtre.type_filtre)
            filtre.emplacement = request.POST.get('emplacement', filtre.emplacement)
            filtre.capacite = request.POST.get('capacite', filtre.capacite)
            filtre.esp_ip = request.POST.get('esp_ip', filtre.esp_ip)
            filtre.save()
            messages.success(request, f'Filtre {filtre.nom} mis à jour!')
            return redirect('gestion_filtres')
            
        elif action == 'delete':
            pk = request.POST.get('id')
            filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
            filtre_nom = filtre.nom
            filtre.delete()
            messages.success(request, f'Filtre {filtre_nom} supprimé!')
            return redirect('gestion_filtres')
    
    return render(request, 'filtre_app/gestion_filtres.html', {
        'filtres': filtres,
        'user': request.user
    })

@login_required
def filtre_detail(request, pk):
    filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
    capteurs = filtre.capteurs.all().order_by('-date_lecture')[:10]
    
    # Préparer les données pour le template
    capteurs_data = [
        {
            'temperature': c.temperature,
            'humidite': c.humidite,
            'date_lecture': c.date_lecture.isoformat()
        }
        for c in capteurs
    ]
    
    filtre_data = {
        'id': filtre.id,
        'etat': filtre.etat,
        'vitesse': filtre.vitesse
    }
    
    return render(request, 'filtre_app/filtre_detail.html', {
        'filtre': filtre, 
        'capteurs': capteurs,
        'capteurs_data': capteurs_data,
        'filtre_data': filtre_data,
        'user': request.user
    })

# ✅ NOUVELLES VUES: Gestion des tokens ESP32
@api_view(['POST'])
@permission_classes([ESP32DevicePermission])
def create_esp32_session(request):
    """Créer une nouvelle session pour l'ESP32"""
    esp_device = request.esp_device
    session_token = esp_device.generate_session_token()
    
    return Response({
        "success": True,
        "session_token": session_token,
        "expires_in": 3600,
        "filtre_nom": esp_device.filtre.nom,
        "device_name": esp_device.name
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsOwner])
def get_esp32_config(request, pk):
    """Récupérer la configuration ESP32 pour l'interface web"""
    filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
    
    if not hasattr(filtre, 'esp_device'):
        esp_device = ESP32Device.objects.create(
            name=f"ESP32 - {filtre.nom}",
            filtre=filtre
        )
    else:
        esp_device = filtre.esp_device
    
    return Response({
        "device_token": esp_device.device_token,
        "device_name": esp_device.name,
        "filtre_nom": filtre.nom,
        "is_active": esp_device.is_active,
        "last_seen": esp_device.last_seen,
        "instructions": "Utilisez ce device_token dans l'ESP32"
    })

# ENDPOINTS ESP32 SÉCURISÉS (MODIFIÉS)
@api_view(['POST'])
@permission_classes([ESP32StrictPermission])
def esp_update_public(request, pk):
    """Endpoint STRICT pour ESP - Token de session OBLIGATOIRE"""
    if request.esp_device.filtre.id != pk:
        return Response({"error": "Token non autorisé pour ce filtre"}, status=403)
    
    filtre = request.esp_device.filtre
    data = request.data

    try:
        CapteurLecture.objects.create(
            filtre=filtre,
            temperature=float(data.get('temperature', 0.0)),
            humidite=float(data.get('humidite', 0.0)),
        )
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    return Response({
        "success": True, 
        "message": "Donnees capteurs reçues",
        "filtre_nom": filtre.nom
    })

@api_view(['GET'])
@permission_classes([ESP32StrictPermission])
def esp_get_state(request, pk):
    """Endpoint STRICT - Token de session OBLIGATOIRE"""
    if request.esp_device.filtre.id != pk:
        return Response({"error": "Token non autorisé pour ce filtre"}, status=403)
    
    filtre = request.esp_device.filtre
    return Response({
        "etat": filtre.etat,
        "vitesse": filtre.vitesse,
        "filtre_nom": filtre.nom
    })

# VUES EXISTANTES (INCHANGÉES)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_command_to_esp(request, pk):
    """Envoyer une commande à l'ESP depuis l'interface web"""
    filtre = get_object_or_404(FiltreAir, pk=pk, created_by=request.user)
    
    if not filtre.esp_ip:
        return Response(
            {"success": False, "message": "Adresse IP ESP non configurée"}, 
            status=400
        )
    
    # Préparer la commande pour l'ESP
    command_data = request.data
    
    try:
        # Envoyer la commande à l'ESP
        url = f"{filtre.esp_ip.rstrip('/')}/command"
        response = requests.post(url, json=command_data, timeout=5)
        response.raise_for_status()
        
        return Response({
            "success": True, 
            "esp_response": response.json(),
            "message": "Commande envoyée à l'ESP"
        })
    except Exception as e:
        return Response({
            "success": False, 
            "message": f"Erreur communication ESP: {str(e)}"
        }, status=500)

@login_required
def wifi_config_page(request):
    """Page de configuration Wi-Fi pour l'ESP"""
    return render(request, 'filtre_app/wifi_config.html', {
        'user': request.user
    })

# ENDPOINTS WI-FI POUR L'ESP (EXISTANTS)
ESP_BASE_URL = "http://192.168.4.1"

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def scan_wifi(request):
    """Scanner les réseaux Wi-Fi via l'ESP"""
    try:
        response = requests.get(f"{ESP_BASE_URL}/scan", timeout=10)
        response.raise_for_status()
        return JsonResponse(response.json(), safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def connect_wifi(request):
    """Connecter l'ESP à un réseau Wi-Fi"""
    try:
        response = requests.post(
            f"{ESP_BASE_URL}/connect", 
            json=request.data, 
            timeout=15
        )
        response.raise_for_status()
        return JsonResponse({
            "success": True, 
            "message": "Connexion Wi-Fi en cours",
            "response": response.json()
        })
    except Exception as e:
        return JsonResponse({
            "success": False, 
            "message": str(e)
        }, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def disconnect_wifi(request):
    """Déconnecter l'ESP du Wi-Fi"""
    try:
        response = requests.get(f"{ESP_BASE_URL}/disconnect", timeout=5)
        response.raise_for_status()
        return JsonResponse({
            "success": True, 
            "message": "Déconnecté",
            "response": response.json()
        })
    except Exception as e:
        return JsonResponse({
            "success": False, 
            "message": str(e)
        }, status=500)