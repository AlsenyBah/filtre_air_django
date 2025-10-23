// filtre_app/static/filtre_app/js/filtre.js

let ws;

function initWebSocket() {
    // Adapter l'adresse si nécessaire (IP serveur Django)
    const loc = window.location;
    const wsStart = loc.protocol === "https:" ? "wss://" : "ws://";
    const endpoint = wsStart + loc.host + "/ws/esp/";
    ws = new WebSocket(endpoint);

    ws.onopen = () => {
        console.log("WebSocket connecté au serveur ESP/Django");
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log("Reçu:", data);

        // Met à jour l'affichage si id filtre est défini dans data
        if(data.vitesse !== undefined && data.etat !== undefined){
            // Mettre à jour tous les filtres affichés
            document.querySelectorAll(".filtre-vitesse").forEach(span => {
                const id = span.dataset.id;
                if(id == data.id || !data.id) span.textContent = data.vitesse;
            });
            document.querySelectorAll(".toggle-etat").forEach(btn => {
                const id = btn.dataset.id;
                if(id == data.id || !data.id){
                    btn.textContent = data.etat ? "ON" : "OFF";
                    btn.classList.toggle("btn-success", data.etat);
                    btn.classList.toggle("btn-danger", !data.etat);
                }
            });
        }
    };

    ws.onclose = () => {
        console.log("WebSocket fermé, tentative de reconnexion dans 5s");
        setTimeout(initWebSocket, 5000);
    };

    ws.onerror = (err) => {
        console.error("Erreur WebSocket:", err);
        ws.close();
    };
}

// ----------------------
// Contrôle sliders et boutons
// ----------------------
document.addEventListener("DOMContentLoaded", () => {
    initWebSocket();

    // Sliders vitesse
    document.querySelectorAll(".vitesse-slider").forEach(slider => {
        slider.addEventListener("input", (e) => {
            const id = e.target.dataset.id;
            const val = e.target.value;
            document.querySelector(`.filtre-vitesse[data-id='${id}']`).textContent = val;

            // Envoie via WebSocket
            if(ws.readyState === WebSocket.OPEN){
                ws.send(JSON.stringify({
                    action: "set",
                    vitesse: parseInt(val),
                    id: id
                }));
            }
        });
    });

    // Boutons ON/OFF
    document.querySelectorAll(".toggle-etat").forEach(btn => {
        btn.addEventListener("click", (e) => {
            const id = e.target.dataset.id;
            const etat = !e.target.classList.contains("btn-success"); // toggler

            e.target.classList.toggle("btn-success", etat);
            e.target.classList.toggle("btn-danger", !etat);
            e.target.textContent = etat ? "ON" : "OFF";

            // Envoie via WebSocket
            if(ws.readyState === WebSocket.OPEN){
                ws.send(JSON.stringify({
                    action: "toggle",
                    id: id
                }));
            }
        });
    });
});
