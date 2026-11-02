"""
God's Eye - Image & Visual Reconnaissance Engine
Handles EXIF extraction, GPS coordinates parsing, reverse geocoding,
perceptual visual hashing (dHash/aHash), color profiling, and reverse image pivot link generation.
"""

import io
import os
import hashlib
import urllib.parse
from typing import Dict, Any, Optional, Tuple
from PIL import Image, ImageStat
import exifread
from geopy.geocoders import Nominatim

def _dms_to_decimal(dms_values, ref: str) -> Optional[float]:
    """Convert EXIF degrees, minutes, seconds ratio to decimal degrees."""
    try:
        def _to_float(v):
            if hasattr(v, 'num') and hasattr(v, 'den'):
                return float(v.num) / float(v.den) if v.den != 0 else 0.0
            return float(v)

        d = _to_float(dms_values[0])
        m = _to_float(dms_values[1])
        s = _to_float(dms_values[2])
        dec = d + (m / 60.0) + (s / 3600.0)
        if ref.upper() in ['S', 'W']:
            dec = -dec
        return round(dec, 6)
    except Exception:
        return None

def compute_dhash(img: Image.Image, hash_size: int = 8) -> str:
    """Calculate Difference Hash (dHash) for visual similarity matching."""
    try:
        resized = img.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(resized.getdata())
        diff = []
        for row in range(hash_size):
            for col in range(hash_size):
                left = pixels[row * (hash_size + 1) + col]
                right = pixels[row * (hash_size + 1) + col + 1]
                diff.append('1' if left > right else '0')
        decimal_val = int("".join(diff), 2)
        return f"{decimal_val:0{hash_size * hash_size // 4}x}"
    except Exception:
        return ""

def compute_ahash(img: Image.Image, hash_size: int = 8) -> str:
    """Calculate Average Hash (aHash)."""
    try:
        resized = img.convert('L').resize((hash_size, hash_size), Image.Resampling.LANCZOS)
        pixels = list(resized.getdata())
        avg = sum(pixels) / len(pixels)
        diff = ['1' if p > avg else '0' for p in pixels]
        decimal_val = int("".join(diff), 2)
        return f"{decimal_val:0{hash_size * hash_size // 4}x}"
    except Exception:
        return ""

def analyze_image_bytes(image_bytes: bytes, filename: str = "target_image.jpg", public_url: Optional[str] = None) -> Dict[str, Any]:
    """Complete image reconnaissance and forensic analysis."""
    sha256_hash = hashlib.sha256(image_bytes).hexdigest()
    md5_hash = hashlib.md5(image_bytes).hexdigest()
    file_size_kb = round(len(image_bytes) / 1024, 2)

    # 1. Open with Pillow
    img_stream = io.BytesIO(image_bytes)
    pil_img = Image.open(img_stream)
    width, height = pil_img.size
    mode = pil_img.mode
    format_name = pil_img.format or "JPEG"

    # Perceptual hashes
    dhash = compute_dhash(pil_img)
    ahash = compute_ahash(pil_img)

    # Dominant colors / stats
    stat = ImageStat.Stat(pil_img.convert('RGB'))
    mean_rgb = [round(x, 1) for x in stat.mean]
    brightness = round((mean_rgb[0] * 299 + mean_rgb[1] * 587 + mean_rgb[2] * 114) / 1000, 1)

    # 2. Extract EXIF tags
    img_stream.seek(0)
    tags = exifread.process_file(img_stream, details=True)

    metadata: Dict[str, Any] = {}
    gps_info: Dict[str, Any] = {}
    lat: Optional[float] = None
    lon: Optional[float] = None
    altitude: Optional[float] = None

    if tags:
        # Standard camera tags
        for tag_name in [
            'Image Make', 'Image Model', 'Image Software', 'Image DateTime',
            'EXIF DateTimeOriginal', 'EXIF DateTimeDigitized', 'EXIF LensModel',
            'EXIF FocalLength', 'EXIF ExposureTime', 'EXIF FNumber', 'EXIF ISOSpeedRatings',
            'Image Artist', 'Image Copyright'
        ]:
            if tag_name in tags:
                clean_name = tag_name.replace('Image ', '').replace('EXIF ', '')
                metadata[clean_name] = str(tags[tag_name])

        # GPS extraction
        if 'GPS GPSLatitude' in tags and 'GPS GPSLatitudeRef' in tags:
            lat = _dms_to_decimal(tags['GPS GPSLatitude'].values, str(tags['GPS GPSLatitudeRef'].values))
        if 'GPS GPSLongitude' in tags and 'GPS GPSLongitudeRef' in tags:
            lon = _dms_to_decimal(tags['GPS GPSLongitude'].values, str(tags['GPS GPSLongitudeRef'].values))
        if 'GPS GPSAltitude' in tags:
            try:
                alt_val = tags['GPS GPSAltitude'].values[0]
                if hasattr(alt_val, 'num') and hasattr(alt_val, 'den'):
                    altitude = round(float(alt_val.num) / float(alt_val.den), 2)
            except Exception:
                pass

        if lat is not None and lon is not None:
            gps_info = {
                "latitude": lat,
                "longitude": lon,
                "altitude_meters": altitude,
                "google_maps_url": f"https://www.google.com/maps?q={lat},{lon}",
                "osm_url": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}",
                "streetview_url": f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}"
            }

            # Reverse geocode via Nominatim
            try:
                geolocator = Nominatim(user_agent="gods_eye_osint_recon_portal/1.0", timeout=5)
                location = geolocator.reverse(f"{lat}, {lon}", language="en")
                if location and location.raw:
                    address = location.raw.get("address", {})
                    gps_info["reverse_geocoded"] = {
                        "display_name": location.address,
                        "road": address.get("road") or address.get("pedestrian"),
                        "suburb": address.get("suburb") or address.get("neighbourhood"),
                        "city": address.get("city") or address.get("town") or address.get("village"),
                        "state": address.get("state"),
                        "postcode": address.get("postcode"),
                        "country": address.get("country"),
                        "country_code": address.get("country_code", "").upper()
                    }
            except Exception as e:
                gps_info["reverse_geocode_error"] = str(e)

    # 3. Generate Reverse Image Search Links
    encoded_url = urllib.parse.quote(public_url or "") if public_url else ""
    
    reverse_engines = {
        "google_lens": f"https://lens.google.com/uploadbyurl?url={encoded_url}" if public_url else "https://lens.google.com/",
        "yandex_images": f"https://yandex.com/images/search?rpt=imageview&url={encoded_url}" if public_url else "https://yandex.com/images/",
        "bing_visual": f"https://www.bing.com/images/search?view=detailv2&iss=sbi&form=SBIIRP&sbisrc=UrlPaste&q=imgurl:{encoded_url}" if public_url else "https://www.bing.com/visualsearch",
        "tineye": f"https://tineye.com/search?url={encoded_url}" if public_url else "https://tineye.com/",
        "baidu_image": f"https://graph.baidu.com/details?isfromvs=1&sign={encoded_url}" if public_url else "https://image.baidu.com/",
        "facecheck_id": "https://facecheck.id/",
        "pimeyes": "https://pimeyes.com/"
    }

    software_tag = metadata.get('Software', '').lower()
    possible_tampering = any(tool in software_tag for tool in ['photoshop', 'gimp', 'lightroom', 'canva', 'picsart', 'snapseed'])

    return {
        "filename": filename,
        "format": format_name,
        "dimensions": {
            "width": width,
            "height": height,
            "aspect_ratio": round(width / height, 2) if height else 1.0,
            "megapixels": round((width * height) / 1_000_000, 2)
        },
        "file_size_kb": file_size_kb,
        "hashes": {
            "sha256": sha256_hash,
            "md5": md5_hash,
            "dhash": dhash,
            "ahash": ahash
        },
        "color_profile": {
            "mean_rgb": mean_rgb,
            "brightness_score": brightness,
            "is_dark": brightness < 80,
            "is_bright": brightness > 180
        },
        "exif_metadata": metadata,
        "gps_intel": gps_info,
        "forensic_flags": {
            "has_exif": bool(tags),
            "has_gps": bool(lat is not None and lon is not None),
            "detected_editing_software": metadata.get('Software') if possible_tampering else None,
            "tampering_risk": "HIGH" if possible_tampering else ("LOW" if tags else "UNKNOWN (Stripped EXIF)")
        },
        "reverse_image_engines": reverse_engines
    }
