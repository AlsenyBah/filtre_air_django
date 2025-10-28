// filtre_app/static/filtre_app/js/filtre.js - VERSION CORRIGÉE
console.log('Dashboard Polling HTTP activé');

let pollingIntervals = new Map();

function getCSRFToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
    return cookieValue || '';
}

async function pollFiltreData(filtreId) {
    try {
        const response = await fetch(`/api/filtres/${filtreId}/`);
        if (response.ok) {
            const data = await response.json();
            updateFiltreInterface(filtreId, data);
        }
    } catch (error) {
        console.log(`Polling paused for filtre ${filtreId}`);
    }
}

function startDashboardPolling() {
    console.log('Dashboard polling started (3s interval)');
    
    document.querySelectorAll('[data-id]').forEach(element => {
        const filtreId = element.dataset.id;
        pollFiltreData(filtreId);
        const interval = setInterval(() => pollFiltreData(filtreId), 3000);
        pollingIntervals.set(filtreId, interval);
    });
}

function updateFiltreInterface(filtreId, data) {
    // Bouton ON/OFF
    const toggleBtn = document.getElementById(`toggle-${filtreId}`);
    if (toggleBtn && data.etat !== undefined) {
        toggleBtn.textContent = data.etat ? 'ON' : 'OFF';
        toggleBtn.classList.toggle('btn-success', data.etat);
        toggleBtn.classList.toggle('btn-danger', !data.etat);
    }
    
    // Vitesse
    const vitesseSpan = document.getElementById(`vitesse-${filtreId}`);
    const vitesseSlider = document.getElementById(`slider-${filtreId}`);
    
    if (vitesseSpan && data.vitesse !== undefined) {
        vitesseSpan.textContent = data.vitesse;
    }
    if (vitesseSlider && data.vitesse !== undefined) {
        if (parseInt(vitesseSlider.value) !== data.vitesse) {
            vitesseSlider.value = data.vitesse;
        }
    }
}

async function sendCommandToESP(filtreId, action, data = {}) {
    try {
        const response = await fetch(`/api/filtres/${filtreId}/send_command/`, {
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

async function sendDashboardCommand(filtreId, action, data = {}) {
    console.log(`Dashboard commande ${action} pour filtre ${filtreId}`);
    
    try {
        let body = {};
        
        if (action === 'toggle') {
            const btn = document.getElementById(`toggle-${filtreId}`);
            const newState = !btn.classList.contains('btn-success');
            body = { etat: newState };
        } else if (action === 'set') {
            body = { vitesse: data.vitesse };
        }
        
        // 1. Envoyer à Django
        const response = await fetch(`/api/filtres/${filtreId}/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify(body)
        });
        
        if (response.ok) {
            const result = await response.json();
            console.log('Commande Django réussie:', result);
            updateFiltreInterface(filtreId, result);
            
            // 2. Envoyer aussi à l'ESP si configuré
            await sendCommandToESP(filtreId, action, data);
            
        } else {
            throw new Error(`HTTP ${response.status}`);
        }
    } catch (error) {
        console.error('Erreur commande:', error);
    }
}

// INITIALISATION
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initialisation');
    startDashboardPolling();
    
    // Boutons toggle
    document.querySelectorAll('.toggle-etat').forEach(btn => {
        btn.addEventListener('click', function() {
            const filtreId = this.dataset.id;
            sendDashboardCommand(filtreId, 'toggle');
        });
    });
    
    // Sliders
    document.querySelectorAll('.vitesse-slider').forEach(slider => {
        let debounceTimer;
        slider.addEventListener('input', function(e) {
            const filtreId = this.dataset.id;
            const vitesse = parseInt(e.target.value);
            document.getElementById(`vitesse-${filtreId}`).textContent = vitesse;
            
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                sendDashboardCommand(filtreId, 'set', { vitesse: vitesse });
            }, 500);
        });
    });
});