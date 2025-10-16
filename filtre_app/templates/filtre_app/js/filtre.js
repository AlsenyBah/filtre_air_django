// Simple JS to drive the frontend (AJAX)
const API_FILTRES = "/api/filtres/";

async function apiJSON(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error("HTTP " + res.status);
  return await res.json();
}

async function chargerFiltres() {
  const container = document.getElementById("filtres-container");
  container.innerHTML = "<p>Chargement…</p>";
  try {
    const data = await apiJSON(API_FILTRES);
    container.innerHTML = "";
    if (!data.length) { container.innerHTML = "<div class='alert alert-warning'>Aucun filtre</div>"; return; }
    data.forEach(f => {
      const col = document.createElement("div"); col.className = "col-md-4 mb-3";
      col.innerHTML = `<div class="card p-3">
        <h5>${f.nom}</h5>
        <div class="text-muted">${f.marque||""} • ${f.type_filtre||""}</div>
        <div class="mt-2">Etat: ${f.etat ? "ON":"OFF"} • Vitesse: ${f.vitesse}%</div>
        <div class="mt-3">
          <a class="btn btn-sm btn-outline-primary" href="/filtre/${f.id}/">Détails</a>
          <button class="btn btn-sm btn-outline-danger ms-1" onclick="supprimer(${f.id})">Suppr</button>
        </div></div>`;
      container.appendChild(col);
    });
  } catch (e) { container.innerHTML = "<div class='alert alert-danger'>Erreur</div>"; console.error(e); }
}

async function supprimer(id) {
  if (!confirm("Supprimer?")) return;
  try {
    await fetch(API_FILTRES + id + "/", {method:"DELETE"});
    chargerFiltres();
  } catch (e) { alert("Erreur suppression"); }
}

document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("filtres-container")) {
    chargerFiltres();
    const form = document.getElementById("form-ajout-filtre");
    form && form.addEventListener("submit", async (e)=> {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      await fetch(API_FILTRES, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
      bootstrap.Modal.getInstance(document.getElementById("modalFiltre")).hide();
      chargerFiltres();
    });
  }

  // Wi-Fi page hooks
  if (document.getElementById("wifi-form")) {
    document.getElementById("btn-scan").addEventListener("click", async ()=> {
      const select = document.getElementById("ssid"); select.innerHTML = "Scan…";
      try {
        const list = await apiJSON("/api/scan_wifi/");
        select.innerHTML = "";
        if (Array.isArray(list)) list.forEach(n => { const o=document.createElement("option"); o.value = n.ssid||n.SSID||n; o.textContent = o.value; select.appendChild(o); });
        else select.innerHTML = "<option>Aucun</option>";
      } catch (e) { document.getElementById("wifi-message").textContent = "Erreur scan"; }
    });

    document.getElementById("wifi-form").addEventListener("submit", async (e)=> {
      e.preventDefault();
      const ssid = document.getElementById("ssid").value;
      const pwd = document.getElementById("pwd").value;
      document.getElementById("wifi-message").textContent = "Envoi…";
      try {
        const res = await apiJSON("/api/connect_wifi/", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({ssid, pwd})});
        document.getElementById("wifi-message").textContent = "Commande envoyée";
      } catch (err) { document.getElementById("wifi-message").textContent = "Erreur envoi"; }
    });

    document.getElementById("btn-disconnect").addEventListener("click", async ()=> {
      try {
        const res = await apiJSON("/api/disconnect_wifi/");
        document.getElementById("wifi-message").textContent = "Déconnecté";
      } catch { document.getElementById("wifi-message").textContent = "Erreur"; }
    });
  }

  // Filtre detail page (simple fetch + graph from simulated_data)
  if (document.getElementById("filtre-detail-container")) {
    const match = window.location.pathname.match(/filtre\/(\d+)/);
    if (match) {
      const id = match[1];
      async function load() {
        const d = await apiJSON(API_FILTRES + id + "/");
        document.getElementById("filtre-nom").textContent = d.nom;
        document.getElementById("filtre-info").textContent = (d.marque||"") + " • " + (d.type_filtre||"");
        const cap = await apiJSON(API_FILTRES + id + "/simulated_data/");
        const ctx = document.getElementById("graph-capteur").getContext("2d");
        new Chart(ctx, {type:"bar", data:{labels:["Temp","Hum"], datasets:[{label:"Valeurs",data:[cap.temperature, cap.humidite]}]}});
      }
      load();
      document.getElementById("btn-refresh").addEventListener("click", load);
    }
  }
});
