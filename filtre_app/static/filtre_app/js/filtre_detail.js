// filtre_app/static/filtre_app/js/filtre_detail.js - VERSION SIMPLIFIÉE
console.log('Page détail initialisée');

let chartTempHum;
let pollingInterval;
const FILTER_ID = JSON.parse(document.getElementById('filter-data').textContent).id;
const initialCapteurs = JSON.parse(document.getElementById('capteurs-data').textContent);

function getCSRFToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
    return cookieValue || '';
}

function initChart() {
    const ctx = document.getElementById('chartTempHum');
    if (!ctx) {
        console.error('Canvas chartTempHum non trouvé');
        return;
    }
    
    console.log('Initialisation graphique avec', initialCapteurs.length, 'points');
    
    const labels = initialCapteurs.map(c => new Date(c.date_lecture).toLocaleTimeString());
    const temperatures = initialCapteurs.map(c => c.temperature);
    const humidites = initialCapteurs.map(c => c.humidite);
    
    chartTempHum = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Température (°C)',
                    data: temperatures,
                    borderColor: 'red',
                    backgroundColor: 'rgba(255, 0, 0, 0.1)',
                    borderWidth: 2
                },
                {
                    label: 'Humidité (%)',
                    data: humidites,
                    borderColor: 'blue',
                    backgroundColor: 'rgba(0, 0, 255, 0.1)',
                    borderWidth: 2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
    
    console.log('Graphique initialisé');
}

async function sendCommandToESP(action, data = {}) {
    try {
        const response = await fetch(`/api/filtres/${FILTER_ID}/send_command/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({
                action: action,
                vitesse: data.vitesse
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            console.log('Commande ESP envoyée:', result);
            return true;
        }
    } catch (error) {
        console.log('ESP non accessible, continuation sans ESP');
    }
    return false;
}

async function pollData() {
    try {
        const response = await fetch(`/api/filtres/${FILTER_ID}/`);
        if (response.ok) {
            const data = await response.json();
            updateInterface(data);
        }
    } catch (error) {
        console.log('Polling paused');
    }
}

function updateInterface(data) {
    // Bouton ON/OFF
    const btnEtat = document.getElementById('btnEtat');
    if (btnEtat && data.etat !== undefined) {
        btnEtat.textContent = data.etat ? 'ON' : 'OFF';
        btnEtat.className = `btn ${data.etat ? 'btn-success' : 'btn-danger'} btn-lg`;
    }
    
    // Vitesse
    const valVitesse = document.getElementById('valVitesse');
    const valVitesseDisplay = document.getElementById('valVitesseDisplay');
    const sliderVitesse = document.getElementById('sliderVitesse');
    
    if (valVitesse) valVitesse.textContent = data.vitesse || 0;
    if (valVitesseDisplay) valVitesseDisplay.textContent = data.vitesse || 0;
    if (sliderVitesse) sliderVitesse.value = data.vitesse || 0;
}

async function sendCommand(action, data = {}) {
    try {
        let body = {};
        
        if (action === 'toggle') {
            const btn = document.getElementById('btnEtat');
            const newState = !btn.classList.contains('btn-success');
            body = { etat: newState };
        } else if (action === 'set') {
            body = { vitesse: data.vitesse };
        }
        
        // 1. Envoyer à Django
        const response = await fetch(`/api/filtres/${FILTER_ID}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify(body)
        });
        
        if (response.ok) {
            const result = await response.json();
            console.log('Commande réussie:', result);
            updateInterface(result);
            
            // 2. Envoyer aussi à l'ESP si configuré
            await sendCommandToESP(action, data);
            
        } else {
            throw new Error(`HTTP ${response.status}`);
        }
    } catch (error) {
        console.error('Erreur commande:', error);
    }
}

// INITIALISATION
document.addEventListener('DOMContentLoaded', function() {
    console.log('Démarrage page détail - Filtre ID:', FILTER_ID);
    
    // 1. Graphique
    initChart();
    
    // 2. Polling
    pollingInterval = setInterval(pollData, 3000);
    
    // 3. Événements
    document.getElementById('btnEtat').addEventListener('click', function() {
        sendCommand('toggle');
    });
    
    let debounceTimer;
    document.getElementById('sliderVitesse').addEventListener('input', function(e) {
        const vitesse = parseInt(e.target.value);
        document.getElementById('valVitesseDisplay').textContent = vitesse;
        
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            sendCommand('set', { vitesse: vitesse });
        }, 500);
    });
});