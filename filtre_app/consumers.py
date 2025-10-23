# filtre_app/consumers.py
import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from .models import FiltreAir
import requests

class DashboardConsumer(WebsocketConsumer):
    def connect(self):
        self.accept()
        # Tous les clients rejoignent le groupe "dashboard"
        async_to_sync(self.channel_layer.group_add)("dashboard", self.channel_name)

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)("dashboard", self.channel_name)

    def receive(self, text_data=None, bytes_data=None):
        """
        Messages entrants du client (frontend) :
        - toggle: {action: "toggle", id: <filtre_id>}
        - set: {action: "set", id: <filtre_id>, vitesse: <0-100>}
        """
        try:
            data = json.loads(text_data)
        except:
            return

        action = data.get('action')
        fid = data.get('id')
        if fid is None:
            return

        try:
            filtre = FiltreAir.objects.get(pk=int(fid))
        except FiltreAir.DoesNotExist:
            return

        # Appliquer commande côté serveur (mise à jour DB)
        if action == 'toggle':
            filtre.etat = not filtre.etat
            filtre.save()
        elif action == 'set':
            v = int(data.get('vitesse', filtre.vitesse))
            filtre.vitesse = max(0, min(100, v))
            filtre.save()

        # Optionnel : envoyer commande à l'ESP si esp_ip configuré
        if filtre.esp_ip:
            try:
                url = filtre.esp_ip.rstrip('/') + '/command'
                payload = data
                requests.post(url, json=payload, timeout=3)
            except Exception as e:
                # on ignore l'erreur mais on pourrait renvoyer un message d'erreur au front
                pass

        # Broadcast mise à jour à tous les clients
        payload = {
            'id': filtre.id,
            'etat': filtre.etat,
            'vitesse': filtre.vitesse
        }
        async_to_sync(self.channel_layer.group_send)(
            "dashboard", {"type": "filtre.update", "data": payload}
        )

    def filtre_update(self, event):
        # méthode appelée par group_send
        data = event.get('data', {})
        self.send(text_data=json.dumps(data))
