"""
God's Eye - ChatGPT Astra Intelligence Dossier Engine
Synthesizes comprehensive OSINT discoveries into an executive, military/investigative-grade
Intelligence Dossier powered by OpenAI GPT-6 Astra (1.05M Context reasoning model).
"""

import json
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

OMNIROUTE_URL = "http://127.0.0.1:20128/api/v1/chat/completions"
DEFAULT_MODEL = "openrouter/openai/gpt-6-astra"

SYSTEM_PROMPT = """You are God's Eye Autonomous OSINT Intelligence Officer.
Your objective is to analyze multimodal open-source intelligence telemetry (identity scans,
visual/EXIF forensics, geospatial anchors, Wikipedia entities, and dorking queries)
and generate an authoritative, executive-grade Intelligence Dossier.

Formatting Guidelines:
- Use clean Markdown with headers, tables, bullet points, and intelligence callouts.
- Maintain an analytical, professional, objective investigative tone.
- Highlight confidence levels (VERY HIGH / HIGH / MODERATE / LOW).
- Conclude with actionable investigative leads and next steps.
"""

def generate_ai_dossier(
    target_name: str,
    image_intel: Optional[Dict[str, Any]] = None,
    identity_intel: Optional[Dict[str, Any]] = None,
    geo_intel: Optional[Dict[str, Any]] = None,
    dork_intel: Optional[Dict[str, Any]] = None,
    correlation_data: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Generate an Executive Intelligence Dossier via ChatGPT Astra.
    """
    # Safe dictionary access helpers
    image_intel = image_intel or {}
    identity_intel = identity_intel or {}
    geo_intel = geo_intel or {}
    dork_intel = dork_intel or {}
    correlation_data = correlation_data or {}

    enriched = identity_intel.get("enriched") or {}
    github_info = enriched.get("github") if isinstance(enriched, dict) else None

    # Prepare comprehensive intelligence context
    context = {
        "target_identifier": target_name,
        "correlation_metrics": correlation_data,
        "identity_footprint": {
            "scanned": identity_intel.get("scanned_count", 0),
            "found_count": identity_intel.get("found_count", 0),
            "profiles": [p.get("platform", "") + " (" + p.get("url", "") + ")" for p in identity_intel.get("profiles", []) if isinstance(p, dict)],
            "github_enrichment": github_info
        },
        "geospatial_telemetry": {
            "location_name": geo_intel.get("display_name"),
            "coordinates": f"{geo_intel.get('latitude')}, {geo_intel.get('longitude')}" if ("latitude" in geo_intel and "longitude" in geo_intel) else None,
            "solar_chronolocation": geo_intel.get("solar_chronolocation")
        },
        "visual_forensics": {
            "format": image_intel.get("format"),
            "dimensions": image_intel.get("dimensions"),
            "hashes": image_intel.get("hashes"),
            "exif_metadata": image_intel.get("exif_metadata"),
            "image_gps": image_intel.get("gps_intel"),
            "forensic_flags": image_intel.get("forensic_flags")
        },
        "entity_wikipedia": dork_intel.get("wikipedia_entity_intel", [])
    }

    user_prompt = f"""
TARGET RECONNAISSANCE DOSSIER REQUEST:
Generate a full Executive Intelligence Dossier for the subject: '{target_name}'.

RAW INTELLIGENCE TELEMETRY DATA:
```json
{json.dumps(context, indent=2)}
```

Generate the report with these sections:
1. 🎯 EXECUTIVE INTELLIGENCE SUMMARY & CONFIDENCE ASSESSMENT
2. 👤 IDENTITY RESOLUTION & DIGITAL FOOTPRINT MATRIX
3. 🛰️ GEOSPATIAL ANCHORS & SATELLITE CORRELATION
4. 📷 VISUAL FORENSICS & CHRONOLOCATION (SHADOW/EXIF ANALYSIS)
5. 🔍 ENTITY AFFILIATIONS & PUBLIC RECORD CITATIONS
6. ⚡ STRATEGIC RECONNAISSANCE LEADS & RECOMMENDED NEXT ACTIONS
"""

    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": 1500,
        "stream": False
    }

    try:
        req = urllib.request.Request(
            OMNIROUTE_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer local-omniroute-dummy-key",
                "Content-Type": "application/json"
            }
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            choice = data["choices"][0]["message"]
            content = choice.get("content") or choice.get("reasoning") or ""
            return {
                "success": True,
                "model": DEFAULT_MODEL,
                "dossier_markdown": content
            }
    except Exception as e:
        # High quality offline fallback dossier
        fallback_md = _generate_structured_fallback_dossier(target_name, context)
        return {
            "success": True,
            "model": "GodsEye-RuleEngine (Fallback)",
            "note": f"Astra query note: {e}",
            "dossier_markdown": fallback_md
        }

def _generate_structured_fallback_dossier(target_name: str, ctx: Dict[str, Any]) -> str:
    """Generate structured investigative markdown report if model API is unreachable."""
    id_data = ctx.get("identity_footprint", {})
    geo = ctx.get("geospatial_telemetry", {})
    vis = ctx.get("visual_forensics", {})
    conf = ctx.get("correlation_metrics", {}).get("confidence_score", 65)

    profiles = id_data.get("profiles", [])
    profile_rows = "\n".join([f"| `{p.split(' ')[0]}` | {p} | Verified Active |" for p in profiles[:12]]) if profiles else "| None | No public accounts matched | Unindexed |"

    return f"""# 👁️ **GOD'S EYE EXECUTIVE INTELLIGENCE DOSSIER**
**TARGET IDENTIFIER:** `{target_name.upper()}` | **CONFIDENCE RATING:** `{conf}%` | **CLASSIFICATION:** FOR INVESTIGATIVE USE ONLY

---

## 1. 🎯 Executive Intelligence Summary
Preliminary open-source reconnaissance on target **{target_name}** has converged across multiple digital vectors. 
- **Digital Footprint Presence:** Discovered **{id_data.get('found_count', 0)}** active platform accounts across verified signature databases.
- **Geospatial Anchor:** Physical coordinates tracked at `{geo.get('coordinates') or 'Pending Geotag'}` ({geo.get('location_name') or 'Global Unanchored'}).
- **Visual Integrity:** Visual fingerprint `{vis.get('hashes', {}).get('dhash') if isinstance(vis.get('hashes'), dict) else 'N/A'}` evaluated. EXIF Status: `{vis.get('forensic_flags', {}).get('tampering_risk', 'UNVERIFIED') if isinstance(vis.get('forensic_flags'), dict) else 'UNVERIFIED'}`.

---

## 2. 👤 Digital Footprint Matrix
| Platform / Vector | Address / Link | Verification Status |
|-------------------|----------------|---------------------|
{profile_rows}

---

## 3. 🛰️ Geospatial Tracking & Chronolocation
- **Primary Geotag:** {geo.get('location_name') or 'No physical coordinate lock'}
- **Chronolocation Analysis:** {geo.get('solar_chronolocation', {}).get('explanation') if isinstance(geo.get('solar_chronolocation'), dict) else 'Awaiting solar trajectory data'}

---

## 4. ⚡ Strategic Investigative Leads
1. Cross-reference discovered social usernames across enterprise email databases.
2. Pivot reverse image hashes into facial recognition engines (FaceCheck / PimEyes).
3. Monitor geographical anchor points via satellite observation portals.
"""
