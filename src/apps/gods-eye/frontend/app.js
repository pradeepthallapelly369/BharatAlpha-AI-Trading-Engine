/**
 * GOD'S EYE: Unified OSINT & Autonomous Intelligence Reconnaissance Portal
 * Client Controller & Visualization Core
 */

// Sound Engine using Web Audio API (No external sound files required)
class AudioHUD {
  constructor() {
    this.enabled = true;
    this.ctx = null;
  }

  _init() {
    if (!this.ctx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioContext();
    }
  }

  playBeep(freq = 800, duration = 0.08, type = 'sine') {
    if (!this.enabled) return;
    try {
      this._init();
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, this.ctx.currentTime);
      gain.gain.setValueAtTime(0.08, this.ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + duration);
      osc.connect(gain);
      gain.connect(this.ctx.destination);
      osc.start();
      osc.stop(this.ctx.currentTime + duration);
    } catch (e) {}
  }

  playTargetLock() {
    if (!this.enabled) return;
    this.playBeep(950, 0.1, 'triangle');
    setTimeout(() => this.playBeep(1200, 0.15, 'triangle'), 120);
  }

  toggle() {
    this.enabled = !this.enabled;
    return this.enabled;
  }
}

const soundHUD = new AudioHUD();
let currentDossierMarkdown = "";
let visNetworkInstance = null;
let leafletMapInstance = null;
let mapMarker = null;

// Terminal Logger
function logTerminal(message, type = "info") {
  const terminal = document.getElementById("terminal-logs");
  if (!terminal) return;
  const now = new Date();
  const timeStr = now.toTimeString().split(" ")[0];
  const line = document.createElement("div");
  line.className = "terminal-line";
  
  let color = "#00ff88";
  if (type === "warn") color = "#ffb700";
  if (type === "error") color = "#ff2a55";
  if (type === "cyan") color = "#00e5ff";

  line.innerHTML = `<span class="terminal-time">[${timeStr}]</span> <span style="color: ${color}">${message}</span>`;
  terminal.appendChild(line);
  terminal.scrollTop = terminal.scrollHeight;
}

// Initialize Leaflet Map
function initMap(lat = 20.5937, lon = 78.9629, zoom = 4) {
  const mapContainer = document.getElementById("geo-map-canvas");
  if (!mapContainer || leafletMapInstance) return;

  leafletMapInstance = L.map('geo-map-canvas').setView([lat, lon], zoom);
  
  // Tactical Dark Tile Layer
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; CartoDB & OpenStreetMap',
    maxZoom: 19
  }).addTo(leafletMapInstance);
}

function updateMapCoordinates(lat, lon, title = "Recon Target") {
  if (!leafletMapInstance) initMap(lat, lon, 13);
  leafletMapInstance.setView([lat, lon], 14);

  if (mapMarker) leafletMapInstance.removeLayer(mapMarker);

  const customIcon = L.divIcon({
    className: 'custom-radar-pin',
    html: `<div style="width:20px;height:20px;border-radius:50%;background:#00e5ff;box-shadow:0 0 15px #00e5ff;border:2px solid #fff;"></div>`,
    iconSize: [20, 20]
  });

  mapMarker = L.marker([lat, lon], { icon: customIcon }).addTo(leafletMapInstance)
    .bindPopup(`<b>${title}</b><br>Lat: ${lat.toFixed(5)}<br>Lon: ${lon.toFixed(5)}`).openPopup();
}

// Initialize Vis.js Synapse Network Graph
function renderSynapseGraph(graphData) {
  const container = document.getElementById('synapse-graph-canvas');
  if (!container || !graphData || !graphData.nodes) return;

  const data = {
    nodes: new vis.DataSet(graphData.nodes),
    edges: new vis.DataSet(graphData.edges)
  };

  const options = {
    nodes: {
      font: { color: '#ffffff', face: 'Rajdhani', size: 14 },
      borderWidth: 2,
      shadow: true
    },
    groups: {
      target: { color: { background: '#ff2a55', border: '#ff88aa' } },
      account: { color: { background: '#00e5ff', border: '#88f4ff' } },
      location: { color: { background: '#00f090', border: '#77ffc2' } },
      media: { color: { background: '#a855f7', border: '#d8b4fe' } },
      entity: { color: { background: '#ffb700', border: '#ffe082' } }
    },
    edges: {
      color: { color: 'rgba(0, 229, 255, 0.4)', highlight: '#00e5ff' },
      arrows: { to: { enabled: true, scaleFactor: 0.6 } },
      smooth: { type: 'continuous' }
    },
    physics: {
      stabilization: false,
      barnesHut: { gravitationalConstant: -3000, springLength: 95 }
    }
  };

  if (visNetworkInstance) visNetworkInstance.destroy();
  visNetworkInstance = new vis.Network(container, data, options);

  visNetworkInstance.on("click", function (params) {
    if (params.nodes.length > 0) {
      soundHUD.playBeep(900, 0.05);
      const nodeId = params.nodes[0];
      const clickedNode = graphData.nodes.find(n => n.id === nodeId);
      if (clickedNode) {
        logTerminal(`[SYNAPSE INSPECTOR] Node selected: ${clickedNode.label} (${clickedNode.group})`, "cyan");
      }
    }
  });
}

// Tab Switching
function switchTab(tabId) {
  soundHUD.playBeep(650, 0.05);
  document.querySelectorAll(".hud-tab-btn").forEach(btn => btn.classList.remove("active"));
  document.querySelectorAll(".tab-view-content").forEach(view => view.style.display = "none");

  const activeBtn = document.querySelector(`[data-tab="${tabId}"]`);
  const activeView = document.getElementById(tabId);
  if (activeBtn) activeBtn.classList.add("active");
  if (activeView) activeView.style.display = "block";

  logTerminal(`Switched HUD mode to: ${tabId.toUpperCase()}`);

  if (tabId === "view-geo" || tabId === "view-omni") {
    setTimeout(() => {
      if (leafletMapInstance) leafletMapInstance.invalidateSize();
    }, 200);
  }
}

// Master Omniscience Recon Launcher
async function launchOmniscienceRecon() {
  soundHUD.playTargetLock();
  const name = document.getElementById("omni-name").value.trim();
  const handle = document.getElementById("omni-handle").value.trim();
  const location = document.getElementById("omni-loc").value.trim();
  const imgUrl = document.getElementById("omni-img-url").value.trim();
  const fileInput = document.getElementById("omni-file");

  if (!name && !handle && !location && !imgUrl && (!fileInput || !fileInput.files.length)) {
    alert("Please provide at least one seed: Target Name, Handle, Location, or Image.");
    return;
  }

  const launchBtn = document.getElementById("btn-launch-omni");
  launchBtn.innerHTML = `<span>⚡ CONVERGING MULTIMODAL SENSORS...</span>`;
  launchBtn.disabled = true;

  logTerminal(`=== INITIALIZING GOD'S EYE OMNISCIENCE CORRELATION ===`, "cyan");
  logTerminal(`Seed: Name='${name}' | Handle='${handle}' | Location='${location}'`);

  const formData = new FormData();
  formData.append("target_name", name);
  formData.append("username", handle);
  formData.append("location", location);
  formData.append("image_url", imgUrl);
  if (fileInput && fileInput.files[0]) {
    formData.append("image_file", fileInput.files[0]);
  }

  try {
    const resp = await fetch("/api/recon/omniscience", {
      method: "POST",
      body: formData
    });
    const data = await resp.json();

    if (data.error) {
      logTerminal(`Error: ${data.error}`, "error");
      alert(data.error);
      return;
    }

    logTerminal(`Reconnaissance Converged! Confidence: ${data.correlation?.confidence_score}% (${data.correlation?.confidence_level})`, "emerald");

    // Render Knowledge Graph
    if (data.correlation?.graph_data) {
      renderSynapseGraph(data.correlation.graph_data);
    }

    // Update Map
    const geo = data.geospatial_recon || data.image_recon?.gps_intel;
    if (geo && geo.latitude && geo.longitude) {
      updateMapCoordinates(geo.latitude, geo.longitude, data.target);
      logTerminal(`Geospatial anchor pinpointed: ${geo.latitude.toFixed(4)}, ${geo.longitude.toFixed(4)}`, "cyan");
    }

    // Render Discovered Profiles
    const profileContainer = document.getElementById("omni-discovered-profiles");
    if (profileContainer && data.identity_recon?.profiles) {
      profileContainer.innerHTML = data.identity_recon.profiles.map(p => `
        <div class="profile-card">
          <div>
            <div class="profile-name">${p.platform}</div>
            <div class="profile-cat">${p.category}</div>
          </div>
          <a href="${p.url}" target="_blank" class="badge-hud cyan" style="text-decoration:none;">VISIT &nearr;</a>
        </div>
      `).join("");
    }

    // Show AI Dossier
    if (data.ai_dossier?.dossier_markdown) {
      currentDossierMarkdown = data.ai_dossier.dossier_markdown;
      openDossierModal(currentDossierMarkdown);
    }

  } catch (err) {
    logTerminal(`Connection failure: ${err}`, "error");
  } finally {
    launchBtn.innerHTML = `<span>👁️ INITIALIZE GOD'S EYE RECONNAISSANCE</span>`;
    launchBtn.disabled = false;
  }
}

// Single Vector: Image Recon
async function launchImageRecon() {
  soundHUD.playTargetLock();
  const imgUrl = document.getElementById("img-url-input").value.trim();
  const fileInput = document.getElementById("img-file-input");

  if (!imgUrl && (!fileInput || !fileInput.files.length)) {
    alert("Provide an Image file or URL.");
    return;
  }

  logTerminal(`[IMAGE RECON] Extracting forensic hashes, EXIF and GPS tags...`);
  const formData = new FormData();
  if (fileInput && fileInput.files[0]) {
    formData.append("file", fileInput.files[0]);
  } else {
    formData.append("image_url", imgUrl);
  }

  try {
    const resp = await fetch("/api/recon/image", { method: "POST", body: formData });
    const data = await resp.json();

    if (data.error) {
      logTerminal(`Error: ${data.error}`, "error");
      return;
    }

    logTerminal(`Image processed: ${data.format} (${data.dimensions.width}x${data.dimensions.height}), dHash: ${data.hashes.dhash}`, "cyan");

    // Populate Results
    document.getElementById("img-results-box").style.display = "block";
    document.getElementById("img-hashes-display").innerHTML = `
      <div class="badge-hud cyan">dHash: ${data.hashes.dhash}</div>
      <div class="badge-hud emerald">SHA256: ${data.hashes.sha256.substring(0, 16)}...</div>
      <div class="badge-hud amber">Megapixels: ${data.dimensions.megapixels} MP</div>
      <div class="badge-hud ${data.forensic_flags.tampering_risk === 'HIGH' ? 'crimson' : 'cyan'}">Tampering Risk: ${data.forensic_flags.tampering_risk}</div>
    `;

    // EXIF
    const exifBox = document.getElementById("img-exif-table");
    if (exifBox) {
      const rows = Object.entries(data.exif_metadata || {}).map(([k, v]) => `<tr><td><b>${k}</b></td><td>${v}</td></tr>`).join("");
      exifBox.innerHTML = rows || "<tr><td colspan='2'>No Camera EXIF tags (Stripped or Web source)</td></tr>";
    }

    // Pivots
    const pivotsBox = document.getElementById("img-reverse-pivots");
    if (pivotsBox && data.reverse_image_engines) {
      pivotsBox.innerHTML = Object.entries(data.reverse_image_engines).map(([name, url]) => `
        <a href="${url}" target="_blank" class="btn-pivot">
          <span>${name.replace("_", " ").toUpperCase()}</span>
          <span>&nearr;</span>
        </a>
      `).join("");
    }

    // GPS if available
    if (data.gps_intel && data.gps_intel.latitude) {
      logTerminal(`EXIF GPS Discovered: ${data.gps_intel.latitude}, ${data.gps_intel.longitude}`, "emerald");
      updateMapCoordinates(data.gps_intel.latitude, data.gps_intel.longitude, "EXIF Photo Location");
    }

  } catch (err) {
    logTerminal(`Image recon failed: ${err}`, "error");
  }
}

// Single Vector: Identity Recon
async function launchIdentityRecon() {
  soundHUD.playTargetLock();
  const username = document.getElementById("ident-username").value.trim().lstrip ? document.getElementById("ident-username").value.trim().lstrip("@") : document.getElementById("ident-username").value.trim().replace(/^@/, '');
  const category = document.getElementById("ident-category").value;

  if (!username) {
    alert("Please enter a username or handle.");
    return;
  }

  logTerminal(`[IDENTITY RECON] Probing database for '${username}' across category '${category}'...`);
  const resultsGrid = document.getElementById("ident-results-grid");
  resultsGrid.innerHTML = `<div style="color:var(--accent-cyan)">Searching 600+ platforms in real-time...</div>`;

  try {
    const resp = await fetch("/api/recon/identity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, category, core_only: false })
    });
    const data = await resp.json();

    logTerminal(`Identity Scan Complete: Found ${data.found_count} accounts on ${data.scanned_count} platforms.`, "emerald");

    if (data.profiles && data.profiles.length > 0) {
      resultsGrid.innerHTML = data.profiles.map(p => `
        <div class="profile-card">
          <div>
            <div class="profile-name">${p.platform}</div>
            <div class="profile-cat">${p.category} &bull; ${p.response_time_ms}ms</div>
          </div>
          <a href="${p.url}" target="_blank" class="badge-hud cyan" style="text-decoration:none;">VISIT &nearr;</a>
        </div>
      `).join("");
    } else {
      resultsGrid.innerHTML = `<div style="color:var(--text-dim)">No active accounts found on probed platforms.</div>`;
    }

    if (data.enriched?.github) {
      const gh = data.enriched.github;
      logTerminal(`GitHub Enriched Profile: ${gh.real_name || username} (${gh.company || 'Independent'}) - ${gh.public_repos} repos`, "cyan");
    }

  } catch (err) {
    logTerminal(`Identity recon error: ${err}`, "error");
  }
}

// Single Vector: Geospatial Recon
async function launchGeoRecon() {
  soundHUD.playTargetLock();
  const query = document.getElementById("geo-query-input").value.trim();
  if (!query) return;

  logTerminal(`[GEO RECON] Querying Nominatim & Overpass for '${query}'...`);

  try {
    const resp = await fetch("/api/recon/geo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, fetch_pois: true })
    });
    const data = await resp.json();

    if (data.error) {
      logTerminal(`Location error: ${data.error}`, "error");
      return;
    }

    logTerminal(`Resolved: ${data.display_name}`, "emerald");
    updateMapCoordinates(data.latitude, data.longitude, data.display_name);

    // Solar Shadow
    const sol = data.solar_chronolocation;
    if (sol) {
      document.getElementById("geo-solar-box").innerHTML = `
        <div class="badge-hud cyan">Sun Altitude: ${sol.sun_altitude_degrees}°</div>
        <div class="badge-hud emerald">Azimuth: ${sol.sun_azimuth_degrees}°</div>
        <div class="badge-hud amber">Shadow Multiplier: ${sol.shadow_multiplier || 'N/A'}x</div>
        <div style="margin-top:8px;font-size:0.85rem;color:var(--text-muted);">${sol.explanation}</div>
      `;
    }

    // Critical POIs
    const poiBox = document.getElementById("geo-pois-list");
    if (poiBox && data.nearby_critical_pois) {
      poiBox.innerHTML = data.nearby_critical_pois.map(p => `
        <div class="profile-card">
          <div>
            <div class="profile-name">${p.name}</div>
            <div class="profile-cat">${p.type} &bull; ${p.distance_approx}m away</div>
          </div>
          <span class="badge-hud emerald">POI</span>
        </div>
      `).join("");
    }

  } catch (err) {
    logTerminal(`Geo recon error: ${err}`, "error");
  }
}

// Single Vector: Dork Recon
async function launchDorkRecon() {
  soundHUD.playTargetLock();
  const name = document.getElementById("dork-name-input").value.trim();
  if (!name) return;

  logTerminal(`[DORK ENGINE] Synthesizing Google Dorks & Wikipedia entity lookup for '${name}'...`);

  try {
    const resp = await fetch("/api/recon/dorks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name })
    });
    const data = await resp.json();

    // Wikipedia
    const wikiContainer = document.getElementById("dork-wiki-box");
    if (wikiContainer && data.wikipedia_entity_intel?.length > 0) {
      const top = data.wikipedia_entity_intel[0];
      wikiContainer.innerHTML = `
        <div class="glass-panel" style="border-color:var(--accent-emerald);">
          <div style="font-weight:700;color:var(--accent-emerald);margin-bottom:6px;">📖 Wikipedia Match: ${top.title}</div>
          <p style="font-size:0.9rem;color:#cbd5e1;">${top.snippet}...</p>
          <a href="${top.url}" target="_blank" class="badge-hud emerald" style="margin-top:10px;text-decoration:none;">VIEW WIKIPEDIA ARTICLE &nearr;</a>
        </div>
      `;
    }

    // Dorks Categories
    const dorksContainer = document.getElementById("dork-categories-container");
    if (dorksContainer && data.dork_categories) {
      dorksContainer.innerHTML = data.dork_categories.map(cat => `
        <div class="glass-panel" style="margin-bottom:16px;">
          <div class="panel-title">${cat.category}</div>
          <p style="font-size:0.85rem;color:var(--text-dim);margin-bottom:12px;">${cat.description}</p>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${cat.dorks.map(d => `
              <div style="background:rgba(6,9,15,0.7);padding:10px;border-radius:4px;display:flex;align-items:center;justify-content:space-between;">
                <div>
                  <div style="font-size:0.85rem;color:#fff;font-weight:600;">${d.label}</div>
                  <div style="font-family:var(--font-mono);font-size:0.75rem;color:var(--accent-cyan);">${d.query}</div>
                </div>
                <div style="display:flex;gap:6px;">
                  <a href="${d.google_url}" target="_blank" class="badge-hud cyan" style="text-decoration:none;">Google &nearr;</a>
                  <a href="${d.bing_url}" target="_blank" class="badge-hud emerald" style="text-decoration:none;">Bing &nearr;</a>
                  <a href="${d.duckduckgo_url}" target="_blank" class="badge-hud amber" style="text-decoration:none;">DDG &nearr;</a>
                </div>
              </div>
            `).join("")}
          </div>
        </div>
      `).join("");
    }

  } catch (err) {
    logTerminal(`Dork error: ${err}`, "error");
  }
}

// Dossier Modal
function openDossierModal(markdownText) {
  const modal = document.getElementById("dossier-modal");
  const content = document.getElementById("dossier-markdown-body");
  if (!modal || !content) return;

  // Simple Markdown to HTML converter
  content.innerHTML = renderMarkdown(markdownText);
  modal.classList.add("open");
  soundHUD.playTargetLock();
}

function closeDossierModal() {
  const modal = document.getElementById("dossier-modal");
  if (modal) modal.classList.remove("open");
}

function copyDossier() {
  navigator.clipboard.writeText(currentDossierMarkdown).then(() => {
    alert("Dossier copied to clipboard!");
  });
}

function downloadDossier() {
  const blob = new Blob([currentDossierMarkdown], { type: "text/markdown" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `GODS_EYE_DOSSIER_${Date.now()}.md`;
  a.click();
}

function renderMarkdown(md) {
  if (!md) return "<p>No dossier content generated.</p>";
  return md
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/\*\*(.*?)\*\*/gim, '<b>$1</b>')
    .replace(/\*(.*?)\*/gim, '<i>$1</i>')
    .replace(/`([^`]+)`/gim, '<code style="background:rgba(0,229,255,0.1);padding:2px 6px;border-radius:4px;color:#00e5ff;">$1</code>')
    .replace(/\n\n/gim, '<br><br>')
    .replace(/\| (.*) \|/gim, (match) => {
      // Table handling
      const cols = match.split('|').filter(c => c.trim().length > 0).map(c => `<td>${c.trim()}</td>`).join('');
      return `<tr>${cols}</tr>`;
    });
}

// Preset Target Quick-Loader
function loadPresetDemo(targetType) {
  soundHUD.playBeep(700, 0.05);
  if (targetType === "pradeep") {
    document.getElementById("omni-name").value = "Pradeep Thallapelly";
    document.getElementById("omni-handle").value = "pradeepthallapelly";
    document.getElementById("omni-loc").value = "Hyderabad, India";
    logTerminal("Preset loaded: Pradeep Thallapelly (Hyderabad, India)", "cyan");
  } else if (targetType === "osint_landmark") {
    document.getElementById("omni-name").value = "Charminar Monument";
    document.getElementById("omni-loc").value = "Charminar, Hyderabad";
    logTerminal("Preset loaded: Charminar Landmark Investigation", "cyan");
  }
}

// Setup Event Listeners
document.addEventListener("DOMContentLoaded", () => {
  logTerminal("Initializing God's Eye Autonomous OSINT Platform...", "emerald");
  initMap();

  // Tab Listeners
  document.querySelectorAll(".hud-tab-btn").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  // Sound Toggle
  const soundBtn = document.getElementById("btn-sound-toggle");
  if (soundBtn) {
    soundBtn.addEventListener("click", () => {
      const active = soundHUD.toggle();
      soundBtn.innerHTML = active ? `<span>🔊 AUDIO HUD [ON]</span>` : `<span>🔇 AUDIO HUD [MUTED]</span>`;
      logTerminal(`Audio feedback ${active ? 'enabled' : 'disabled'}`);
    });
  }

  // File Dropzone Handling
  const dropzone = document.getElementById("img-dropzone");
  const fileInput = document.getElementById("img-file-input");
  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files.length > 0) {
        fileInput.files = e.dataTransfer.files;
        handleFilePreview(e.dataTransfer.files[0]);
      }
    });
    fileInput.addEventListener("change", () => {
      if (fileInput.files.length > 0) handleFilePreview(fileInput.files[0]);
    });
  }

  function handleFilePreview(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
      const preview = document.getElementById("img-preview-tag");
      if (preview) {
        preview.src = e.target.result;
        preview.style.display = "block";
      }
    };
    reader.readAsDataURL(file);
    logTerminal(`Image loaded: ${file.name} (${Math.round(file.size / 1024)} KB)`);
  }

  logTerminal("Orbital Grid Locked. 692 Site Signatures Active. Ready for Recon.", "cyan");
});
