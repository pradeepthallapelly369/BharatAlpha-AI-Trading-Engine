# 👁️ GOD'S EYE: Autonomous OSINT & Unified Intelligence Reconnaissance Portal

> **Classification:** DEFENSIVE RECONNAISSANCE & AUTHORIZED INVESTIGATION SYSTEM  
> **Engine:** Unified Multimodal Intelligence Convergence (Visual + Digital + Geospatial + Encyclopedic)  
> **AI Core:** OpenAI GPT-6 Astra (1.05M Context reasoning model via OmniRoute)  
> **Signature Catalog:** 692 Integrated Platforms (WhatsMyName DB)  
> **Local Portal URL:** `http://localhost:8090`

---

## 🌟 Capabilities Overview

God's Eye is engineered to take minimal initial seed data (a single photo, a person's name, a username/handle, or a location/geotag) and execute autonomous, multi-vector open-source intelligence convergence across the public internet:

1. **Omniscience Multimodal Fusion**:
   - Ingests any combination of Image, Name, Handle, and Location.
   - Concurrently executes forensic visual analysis, identity probing, geospatial resolution, and investigative dorking.
   - Resolves all fragments into an interactive **Synapse Knowledge Graph** (Vis.js).
   - Generates an executive-grade **Intelligence Dossier** synthesized by **ChatGPT Astra**.

2. **Visual & Facial Reconnaissance (Mode 2)**:
   - Drag-and-drop image upload and public image URL ingestion.
   - Extracts complete EXIF metadata (Camera make, model, lens, exposure, software, dates, serial numbers).
   - EXIF GPS Coordinate Extraction & automated OpenStreetMap reverse geocoding.
   - Perceptual visual hashing (dHash, aHash, SHA-256, MD5) for duplicate/variant detection.
   - 1-Click Multi-Engine Reverse Image Search launcher:
     - Google Lens
     - Yandex Visual Search
     - Bing Visual Search
     - TinEye
     - Baidu Image
     - FaceCheck.ID
     - PimEyes

3. **Identity & 600+ Platform Digital Footprint (Mode 3)**:
   - High-concurrency async scanner probing over 600+ platforms (WhatsMyName open-source signatures).
   - Category filtering: Coding, Social Media, Business/Career, Media, Messaging, Gaming.
   - Enriched profile extraction: GitHub API (real name, company, bio, public repos, followers, avatar), Gravatar hash detection.

4. **Geospatial & Solar Chronolocation (Mode 4)**:
   - OpenStreetMap Nominatim forward & reverse geocoding.
   - Overpass API query for critical nearby infrastructure (police stations, hospitals, government offices, transport hubs).
   - **Bellingcat Chronolocation Engine**: Calculates Sun Altitude, Sun Azimuth, and Shadow Multiplier (`length / height = 1 / tan(altitude)`) to scientifically verify photo timestamps and sun orientation from shadows.
   - Direct Satellite & Street View pivots: Google Maps, Google Satellite, Street View, Google Earth 3D, Sentinel Hub Copernicus, OpenStreetMap.

5. **Investigative Google Dorking & Wikipedia Entity Intel (Mode 5)**:
   - Targeted Google Dorks across 6 categories: Social & Profiles, Documents/Resumes/PDFs, Leaks & Pastes, Government & Legal Gazettes, Direct Contact Footprints.
   - Live Wikipedia Search API entity resolution for biographical and historical context.

---

## 🚀 How to Launch & Access

The server runs locally as a persistent service on **port 8090**:

```bash
# To start the portal manually
cd /home/upc/every_thing_claude/src/apps/gods-eye
./start_gods_eye.sh
```

Open your browser to:
**`http://localhost:8090`**

---

## 🛠️ Technology Stack
- **Backend:** FastAPI, Uvicorn, Pillow, ExifRead, Geopy, aiohttp, BeautifulSoup4
- **Frontend:** Vanilla HTML5, High-Precision CSS3 (HUD Dark Glassmorphism), JavaScript (ES6+), Web Audio API
- **Visualizations:** Vis.js Network (Knowledge Graph), Leaflet.js (Tactical & Satellite Geocoding)
- **AI Core:** ChatGPT Astra (OpenAI GPT-6 Astra) via local OmniRoute gateway (`http://127.0.0.1:20128/api/v1/chat/completions`)
