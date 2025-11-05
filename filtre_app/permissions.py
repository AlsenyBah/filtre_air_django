# from rest_framework import permissions

# class IsOwner(permissions.BasePermission):
#     def has_object_permission(self, request, view, obj):
#         return obj.created_by == request.user


from rest_framework import permissions
from .models import ESP32Device

class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user

# NOUVELLES PERMISSIONS: Pour ESP32
class ESP32StrictPermission(permissions.BasePermission):
    """
    Permission STRICTE : Token de session OBLIGATOIRE
    """
    def has_permission(self, request, view):
        session_token = request.headers.get('X-ESP32-Token')
        if not session_token:
            return False
        
        try:
            esp_device = ESP32Device.objects.get(
                session_token=session_token,
                is_active=True
            )
            if esp_device.verify_session_token(session_token):
                request.esp_device = esp_device
                return True
            return False
        except ESP32Device.DoesNotExist:
            return False

class ESP32DevicePermission(permissions.BasePermission):
    """Permission pour création de session seulement"""
    def has_permission(self, request, view):
        device_token = request.headers.get('X-ESP32-Device-Token')
        if not device_token:
            return False
            
        try:
            esp_device = ESP32Device.objects.get(
                device_token=device_token,
                is_active=True,
                filtre__isnull=False
            )
            request.esp_device = esp_device
            return True
        except ESP32Device.DoesNotExist:
            return False