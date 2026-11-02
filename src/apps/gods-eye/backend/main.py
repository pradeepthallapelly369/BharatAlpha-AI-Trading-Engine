"""
God's Eye - Autonomous OSINT & Unified Intelligence Reconnaissance Portal
FastAPI Application Entrypoint
"""

import os
import sys
import io
import time
import asyncio
import urllib.request
from typing import Optional, Dict, Any

from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import internal engines
from .image_engine import analyze_image_bytes
from .identity_engine import scan_username, load_site_signatures
from .geo_engine import geocode_location, reverse_geocode, query_overpass_pois
from .dork_engine import generate_investigative_dorks
from .correlation_engine import build_synapse_graph
from .ai_dossier import generate_ai_dossier

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(APP_DIR, "frontend")
UPLOADS_DIR = os.path.join(APP_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

app = FastAPI(
    title="God's Eye Intelligence Portal",
    description="Unified Multimodal OSINT & Autonomous Reconnaissance Engine",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Mount static files
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

@app.get("/", response_class=HTMLResponse)
async def serve_portal():
    """Serve the primary God's Eye intelligence interface."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>God's Eye Intelligence Engine Initializing...</h1>")

@app.get("/api/health")
async def health_check():
    """Health check and engine telemetry."""
    signatures = load_site_signatures()
    return {
        "status": "OPERATIONAL",
        "engine": "God's Eye v1.0",
        "ai_model": "openrouter/openai/gpt-6-astra",
        "signatures_loaded": len(signatures),
        "timestamp": time.time()
    }

# 1. Visual Reconnaissance Endpoint
@app.post("/api/recon/image")
async def recon_image(
    file: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None)
):
    """Analyze image file or remote URL for EXIF, GPS, hashes, and reverse search pivots."""
    try:
        image_bytes = None
        filename = "target.jpg"
        public_url = image_url

        if file and file.filename:
            image_bytes = await file.read()
            filename = file.filename
            # Save copy in uploads
            save_path = os.path.join(UPLOADS_DIR, filename)
            with open(save_path, "wb") as f:
                f.write(image_bytes)
        elif image_url:
            req = urllib.request.Request(image_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                image_bytes = resp.read()
                filename = os.path.basename(image_url.split("?")[0]) or "remote_target.jpg"
        else:
            return JSONResponse(status_code=400, content={"error": "Must provide either an uploaded file or an image_url"})

        res = analyze_image_bytes(image_bytes, filename=filename, public_url=public_url)
        return JSONResponse(content=res)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Image reconnaissance error: {str(e)}"})

# 2. Identity Reconnaissance Endpoint
class IdentityRequest(BaseModel):
    username: str
    category: Optional[str] = "all"
    core_only: Optional[bool] = False

@app.post("/api/recon/identity")
async def recon_identity(req: IdentityRequest):
    """Scan username across 600+ platforms with category filtering."""
    try:
        target = req.username.strip().lstrip("@")
        if not target:
            return JSONResponse(status_code=400, content={"error": "Username is required"})

        res = await scan_username(
            username=target,
            core_only=req.core_only,
            category_filter=req.category
        )
        return JSONResponse(content=res)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Identity reconnaissance error: {str(e)}"})

# 3. Geospatial Reconnaissance Endpoint
class GeoRequest(BaseModel):
    query: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    fetch_pois: Optional[bool] = True

@app.post("/api/recon/geo")
async def recon_geo(req: GeoRequest):
    """Geocode address or coordinates, analyze shadow chronolocation, and query POIs."""
    try:
        if req.lat is not None and req.lon is not None:
            res = reverse_geocode(req.lat, req.lon)
        elif req.query:
            res = geocode_location(req.query.strip())
        else:
            return JSONResponse(status_code=400, content={"error": "Provide either 'query' or ('lat', 'lon')"})

        # Fetch Overpass POIs if coordinates exist
        if req.fetch_pois and "latitude" in res and "longitude" in res:
            pois = query_overpass_pois(res["latitude"], res["longitude"], radius_meters=2000)
            res["nearby_critical_pois"] = pois

        return JSONResponse(content=res)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Geospatial reconnaissance error: {str(e)}"})

# 4. Dorks & Entity Resolution Endpoint
class DorkRequest(BaseModel):
    name: str
    handle: Optional[str] = ""
    location: Optional[str] = ""

@app.post("/api/recon/dorks")
async def recon_dorks(req: DorkRequest):
    """Generate categorized OSINT Google dorks and query Wikipedia entity records."""
    try:
        res = generate_investigative_dorks(
            name=req.name,
            handle=req.handle or "",
            location=req.location or ""
        )
        return JSONResponse(content=res)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Dork reconnaissance error: {str(e)}"})

# 5. Master Multi-Vector "Omniscience" Reconnaissance Endpoint
@app.post("/api/recon/omniscience")
async def recon_omniscience(
    target_name: Optional[str] = Form(""),
    username: Optional[str] = Form(""),
    location: Optional[str] = Form(""),
    image_file: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None)
):
    """
    God's Eye Omniscience: Correlates ALL available seeds (Image, Name, Handle, Place)
    concurrently, builds the Synapse Knowledge Graph, and triggers the ChatGPT Astra Dossier.
    """
    try:
        primary_name = (target_name or username or location or "Unidentified Target").strip()

        # Concurrent task execution
        image_intel = None
        identity_intel = None
        geo_intel = None
        dork_intel = None

        # 1. Image Task
        image_bytes = None
        filename = "seed.jpg"
        if image_file and image_file.filename:
            image_bytes = await image_file.read()
            filename = image_file.filename
        elif image_url:
            try:
                req = urllib.request.Request(image_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    image_bytes = resp.read()
            except Exception:
                pass

        if image_bytes:
            image_intel = analyze_image_bytes(image_bytes, filename=filename, public_url=image_url)
            # If image has GPS and location was empty, use image GPS for geo recon!
            if not location and image_intel.get("gps_intel", {}).get("latitude"):
                g_lat = image_intel["gps_intel"]["latitude"]
                g_lon = image_intel["gps_intel"]["longitude"]
                geo_intel = reverse_geocode(g_lat, g_lon)

        # 2. Identity Task
        handle_to_scan = (username or target_name or "").strip().lstrip("@").replace(" ", "")
        if handle_to_scan:
            identity_intel = await scan_username(handle_to_scan, core_only=True)

        # 3. Geo Task (if location provided)
        if location and not geo_intel:
            geo_intel = geocode_location(location.strip())

        # 4. Dorks & Wikipedia Task
        dork_intel = generate_investigative_dorks(
            name=target_name or username or "",
            handle=username or "",
            location=location or ""
        )

        # 5. Correlation & Knowledge Graph
        graph_data = build_synapse_graph(
            target_name=primary_name,
            image_intel=image_intel,
            identity_intel=identity_intel,
            geo_intel=geo_intel,
            dork_intel=dork_intel
        )

        # 6. ChatGPT Astra AI Dossier Synthesis
        ai_dossier_res = generate_ai_dossier(
            target_name=primary_name,
            image_intel=image_intel,
            identity_intel=identity_intel,
            geo_intel=geo_intel,
            dork_intel=dork_intel,
            correlation_data=graph_data
        )

        return JSONResponse(content={
            "target": primary_name,
            "status": "CONVERGED",
            "correlation": graph_data,
            "image_recon": image_intel,
            "identity_recon": identity_intel,
            "geospatial_recon": geo_intel,
            "dorks_recon": dork_intel,
            "ai_dossier": ai_dossier_res
        })
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Omniscience correlation failure: {str(e)}"})

# 6. Generate AI Dossier on demand
class DossierRequest(BaseModel):
    target_name: str
    image_intel: Optional[Dict[str, Any]] = None
    identity_intel: Optional[Dict[str, Any]] = None
    geo_intel: Optional[Dict[str, Any]] = None
    dork_intel: Optional[Dict[str, Any]] = None
    correlation_data: Optional[Dict[str, Any]] = None

@app.post("/api/recon/ai-dossier")
async def trigger_ai_dossier(req: DossierRequest):
    """Trigger or regenerate the ChatGPT Astra Executive Intelligence Dossier."""
    try:
        res = generate_ai_dossier(
            target_name=req.target_name,
            image_intel=req.image_intel,
            identity_intel=req.identity_intel,
            geo_intel=req.geo_intel,
            dork_intel=req.dork_intel,
            correlation_data=req.correlation_data
        )
        return JSONResponse(content=res)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"AI Dossier generation failure: {str(e)}"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8090, reload=True)
