// filtre_app/static/filtre_app/js/filtre.js

let ws;
let chartTempHum;

function initWebSocket(){
    const loc = window.location;
    const wsStart = loc.protocol === "https:" ? "wss://" : "ws://";
    const endpoint = wsStart + loc.host + "/ws/esp/";
    ws = new WebSocket(endpoint);

    ws.onopen = () => console.log("WS connecté");
    ws.onmessage = (ev) => {
        const data = JSON.parse(ev.data);

        if(data.id && data.id.toString() === FILTER_ID.toString()){
            // Update vitesse et état
            document.getElementById('sliderVitesse').value = data.vitesse;
            document.getElementById('valVitesse').textContent = data.vitesse;

            const btnEtat = document.getElementById('btnEtat');
            btnEtat.textContent = data.etat ? "ON" : "OFF";
            btnEtat.classList.toggle('btn-success', data.etat);
            btnEtat.classList.toggle('btn-danger', !data.etat);

            // Update graphique
            if(chartTempHum){
                chartTempHum.data.labels.push(new Date(data.date_lecture).toLocaleTimeString());
                chartTempHum.data.datasets[0].data.push(data.temperature);
                chartTempHum.data.datasets[1].data.push(data.humidite);

                // Limiter à 10 derniers points
                if(chartTempHum.data.labels.length > 10){
                    chartTempHum.data.labels.shift();
                    chartTempHum.data.datasets.forEach(ds => ds.data.shift());
                }
                chartTempHum.update();
            }
        }
    };

    ws.onclose = () => setTimeout(initWebSocket, 3000);
    ws.onerror = (e) => { console.error("WS erreur", e); ws.close(); };
}

function initChart(){
    const ctx = document.getElementById('chartTempHum').getContext('2d');

    const labels = CAPTEURS_DATA.map(c => new Date(c.date_lecture).toLocaleTimeString());
    const dataTemp = CAPTEURS_DATA.map(c => c.temperature);
    const dataHum = CAPTEURS_DATA.map(c => c.humidite);

    chartTempHum = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Temp (°C)',
                    data: dataTemp,
                    borderColor: 'rgba(255, 99, 132, 1)',
                    backgroundColor: 'rgba(255, 99, 132, 0.2)',
                    fill: true,
                    tension: 0.3
                },
                {
                    label: 'Humidité (%)',
                    data: dataHum,
                    borderColor: 'rgba(54, 162, 235, 1)',
                    backgroundColor: 'rgba(54, 162, 235, 0.2)',
                    fill: true,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero:true },
                x: { title: { display:true, text:'Heure' } }
            },
            plugins: {
                legend: { position: 'top' },
                title: { display:true, text:'Température & Humidité' }
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initWebSocket();
    initChart();

    // Slider
    const sliderV = document.getElementById('sliderVitesse');
    if(sliderV){
        sliderV.addEventListener('input', e => {
            const v = parseInt(e.target.value);
            document.getElementById('valVitesse').textContent = v;
            if(ws && ws.readyState === WebSocket.OPEN){
                ws.send(JSON.stringify({action:"set", id:FILTER_ID, vitesse:v}));
            } else {
                fetch(`/api/filtres/${FILTER_ID}/`, {
                    method:'PATCH',
                    headers:{'Content-Type':'application/json'},
                    body: JSON.stringify({vitesse:v})
                });
            }
        });
    }

    // Bouton ON/OFF
    const btnEtat = document.getElementById('btnEtat');
    if(btnEtat){
        btnEtat.addEventListener('click', () => {
            const willBeOn = !btnEtat.classList.contains('btn-success');
            btnEtat.classList.toggle('btn-success', willBeOn);
            btnEtat.classList.toggle('btn-danger', !willBeOn);
            btnEtat.textContent = willBeOn ? "ON" : "OFF";

            if(ws && ws.readyState === WebSocket.OPEN){
                ws.send(JSON.stringify({action:"toggle", id:FILTER_ID}));
            } else {
                fetch(`/api/filtres/${FILTER_ID}/`, {
                    method:'PATCH',
                    headers:{'Content-Type':'application/json'},
                    body: JSON.stringify({etat:willBeOn})
                });
            }
        });
    }
});
