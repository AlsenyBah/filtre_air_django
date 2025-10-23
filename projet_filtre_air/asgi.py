# projet_filtre_air/asgi.py
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
import filtre_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projet_filtre_air.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": URLRouter(
        filtre_app.routing.websocket_urlpatterns
    )
})
