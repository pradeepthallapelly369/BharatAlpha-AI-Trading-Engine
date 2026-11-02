"""
God's Eye - Geospatial & Chronolocation Intelligence Engine
Handles OpenStreetMap Nominatim geocoding, Overpass API POI discovery,
solar azimuth/altitude & shadow chronolocation (Bellingcat methodology),
and satellite observation pivot links.
"""

import math
import datetime
import urllib.request
import urllib.parse
import json
from typing import Dict, Any, List, Optional
from geopy.geocoders import Nominatim

NOMINATIM_AGENT = "gods_eye_geoint_recon/1.0"

def geocode_location(query: str) -> Dict[str, Any]:
    """Forward geocode a place name, address, or landmark."""
    try:
        geolocator = Nominatim(user_agent=NOMINATIM_AGENT, timeout=6)
        loc = geolocator.geocode(query, addressdetails=True, exactly_one=True)
        if not loc:
            return {"error": "Location not found", "query": query}

        raw = loc.raw
        address = raw.get("address", {})
        lat = float(loc.latitude)
        lon = float(loc.longitude)

        bbox = raw.get("boundingbox", [])
        return {
            "query": query,
            "display_name": loc.address,
            "latitude": lat,
            "longitude": lon,
            "osm_type": raw.get("osm_type"),
            "osm_id": raw.get("osm_id"),
            "category": raw.get("class"),
            "type": raw.get("type"),
            "importance": raw.get("importance"),
            "boundingbox": bbox,
            "address_breakdown": {
                "road": address.get("road") or address.get("pedestrian"),
                "suburb": address.get("suburb") or address.get("neighbourhood"),
                "city": address.get("city") or address.get("town") or address.get("village"),
                "state": address.get("state"),
                "postcode": address.get("postcode"),
                "country": address.get("country"),
                "country_code": address.get("country_code", "").upper()
            },
            "solar_chronolocation": calculate_solar_shadow(lat, lon),
            "pivots": generate_geo_pivots(lat, lon)
        }
    except Exception as e:
        return {"error": str(e), "query": query}

def reverse_geocode(lat: float, lon: float) -> Dict[str, Any]:
    """Reverse geocode latitude and longitude to physical address."""
    try:
        geolocator = Nominatim(user_agent=NOMINATIM_AGENT, timeout=6)
        loc = geolocator.reverse(f"{lat}, {lon}", addressdetails=True)
        if not loc:
            return {"error": "Coordinates not mapped", "latitude": lat, "longitude": lon}

        raw = loc.raw
        address = raw.get("address", {})
        return {
            "display_name": loc.address,
            "latitude": lat,
            "longitude": lon,
            "address_breakdown": {
                "road": address.get("road") or address.get("pedestrian"),
                "suburb": address.get("suburb"),
                "city": address.get("city") or address.get("town") or address.get("village"),
                "state": address.get("state"),
                "postcode": address.get("postcode"),
                "country": address.get("country"),
                "country_code": address.get("country_code", "").upper()
            },
            "solar_chronolocation": calculate_solar_shadow(lat, lon),
            "pivots": generate_geo_pivots(lat, lon)
        }
    except Exception as e:
        return {"error": str(e), "latitude": lat, "longitude": lon}

def calculate_solar_shadow(lat: float, lon: float, dt: Optional[datetime.datetime] = None) -> Dict[str, Any]:
    """
    Chronolocation: Calculates sun altitude, sun azimuth, and shadow multiplier
    for verifying photograph timestamps and orientation based on shadows.
    """
    if dt is None:
        dt = datetime.datetime.now(datetime.timezone.utc)
    elif dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)

    # Astronomical calculations
    day_of_year = dt.timetuple().tm_yday
    # Fractional year in radians
    gamma = 2 * math.pi / 365 * (day_of_year - 1 + (dt.hour - 12) / 24)
    # Equation of time in minutes
    eqtime = 229.18 * (0.000075 + 0.001868 * math.cos(gamma) - 0.032077 * math.sin(gamma)
                       - 0.014615 * math.cos(2 * gamma) - 0.040849 * math.sin(2 * gamma))
    # Solar declination angle in radians
    decl = (0.006918 - 0.399912 * math.cos(gamma) + 0.070257 * math.sin(gamma)
            - 0.006758 * math.cos(2 * gamma) + 0.000907 * math.sin(2 * gamma)
            - 0.002697 * math.cos(3 * gamma) + 0.00148 * math.sin(3 * gamma))

    # Time offset in minutes
    time_offset = eqtime + 4 * lon
    # True solar time in minutes
    tst = dt.hour * 60 + dt.minute + dt.second / 60 + time_offset
    # Solar hour angle in degrees
    ha = (tst / 4) - 180
    ha_rad = math.radians(ha)
    lat_rad = math.radians(lat)

    # Solar zenith angle
    cos_zenith = math.sin(lat_rad) * math.sin(decl) + math.cos(lat_rad) * math.cos(decl) * math.cos(ha_rad)
    cos_zenith = max(-1.0, min(1.0, cos_zenith))
    zenith_rad = math.acos(cos_zenith)
    elevation_deg = 90 - math.degrees(zenith_rad)

    # Solar azimuth angle
    cos_azimuth = (math.sin(decl) - math.sin(lat_rad) * math.cos(zenith_rad)) / (math.cos(lat_rad) * math.sin(zenith_rad) + 1e-9)
    cos_azimuth = max(-1.0, min(1.0, cos_azimuth))
    azimuth_deg = math.degrees(math.acos(cos_azimuth))
    if ha > 0:
        azimuth_deg = (360 - azimuth_deg) % 360

    # Shadow multiplier: length = height / tan(elevation)
    shadow_multiplier = None
    shadow_direction_deg = None
    if elevation_deg > 0:
        shadow_multiplier = round(1.0 / math.tan(math.radians(elevation_deg)), 2)
        shadow_direction_deg = round((azimuth_deg + 180) % 360, 1)

    return {
        "timestamp_utc": dt.isoformat(),
        "sun_altitude_degrees": round(elevation_deg, 2),
        "sun_azimuth_degrees": round(azimuth_deg, 2),
        "is_daylight": elevation_deg > 0,
        "shadow_direction_degrees": shadow_direction_deg,
        "shadow_multiplier": shadow_multiplier,
        "explanation": f"Shadows point at {shadow_direction_deg}° bearing with length {shadow_multiplier}x object height." if shadow_multiplier else "Nighttime / Sun below horizon (no visible solar shadows)."
    }

def query_overpass_pois(lat: float, lon: float, radius_meters: int = 2000) -> List[Dict[str, Any]]:
    """Query Overpass API for nearby critical infrastructure and points of interest."""
    overpass_url = "https://overpass-api.de/api/interpreter"
    query = f"""
    [out:json][timeout:10];
    (
      node["amenity"~"police|hospital|embassy|bank|fuel|fire_station|courthouse|townhall"](around:{radius_meters},{lat},{lon});
      node["aeroway"~"aerodrome|helipad"](around:{radius_meters},{lat},{lon});
      node["railway"="station"](around:{radius_meters},{lat},{lon});
    );
    out center 25;
    """
    try:
        data = urllib.parse.urlencode({"data": query}).encode()
        req = urllib.request.Request(overpass_url, data=data, headers={"User-Agent": "GodsEye-OSINT-Recon"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = json.loads(resp.read().decode())
            elements = raw.get("elements", [])
            results = []
            for el in elements[:20]:
                tags = el.get("tags", {})
                name = tags.get("name") or tags.get("name:en") or tags.get("amenity") or "Unnamed Facility"
                results.append({
                    "name": name,
                    "type": tags.get("amenity") or tags.get("aeroway") or tags.get("railway"),
                    "lat": el.get("lat"),
                    "lon": el.get("lon"),
                    "distance_approx": _haversine_meters(lat, lon, el.get("lat", lat), el.get("lon", lon))
                })
            results.sort(key=lambda x: x["distance_approx"])
            return results
    except Exception:
        return []

def _haversine_meters(lat1, lon1, lat2, lon2) -> int:
    """Calculate distance in meters between two coordinates."""
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return int(R * c)

def generate_geo_pivots(lat: float, lon: float) -> Dict[str, str]:
    """Generate high-utility OSINT satellite and geospatial pivot links."""
    return {
        "google_maps": f"https://www.google.com/maps?q={lat},{lon}",
        "google_satellite": f"https://www.google.com/maps?q={lat},{lon}&t=k",
        "google_street_view": f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}",
        "google_earth": f"https://earth.google.com/web/@{lat},{lon},100a,1000d,35y,0h,0t,0r",
        "openstreetmap": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}",
        "sentinel_hub": f"https://browser.dataspace.copernicus.eu/?zoom=14&lat={lat}&lng={lon}",
        "overpass_turbo": f"https://overpass-turbo.eu/?lat={lat}&lon={lon}&zoom=15",
        "windy_radar": f"https://www.windy.com/?{lat},{lon},11"
    }
