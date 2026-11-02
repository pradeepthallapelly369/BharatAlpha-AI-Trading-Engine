"""
God's Eye - Identity & Digital Footprint Reconnaissance Engine
Leverages the WhatsMyName 600+ signature catalog with high-speed async probing,
category filtering, and profile metadata extraction (GitHub, Reddit, Gravatar).
"""

import os
import json
import asyncio
import aiohttp
import hashlib
from typing import List, Dict, Any, Optional

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "wmn-data.json")

# High priority core platforms for rapid initial scan
CORE_PLATFORMS = {
    "GitHub", "Twitter", "Instagram", "Reddit", "LinkedIn", "Telegram",
    "YouTube", "Pinterest", "Spotify", "GitLab", "Medium", "Twitch",
    "Steam", "TikTok", "Dev.to", "Kaggle", "Docker Hub", "Gravatar",
    "HackerNews", "Keybase", "Pastebin", "SoundCloud", "Vimeo", "Behance",
    "Dribbble", "About.me", "Disqus", "Patreon", "Substack"
}

def load_site_signatures(data_path: str = DEFAULT_DATA_PATH) -> List[Dict[str, Any]]:
    """Load signature database from JSON."""
    if not os.path.exists(data_path):
        return []
    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get("sites", [])

async def _probe_single_site(session: aiohttp.ClientSession, site: Dict[str, Any], username: str, timeout_sec: float = 6.0) -> Optional[Dict[str, Any]]:
    """Probe a single site according to WhatsMyName spec."""
    uri_check = site.get("uri_check", "").replace("{account}", username)
    uri_pretty = site.get("uri_pretty", uri_check).replace("{account}", username)
    name = site.get("name", "Unknown")
    cat = site.get("category", "general")
    e_code = site.get("e_code", 200)
    m_code = site.get("m_code", 404)
    e_string = site.get("e_string")
    m_string = site.get("m_string")

    if not uri_check:
        return None

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    try:
        start_time = asyncio.get_event_loop().time()
        async with session.get(uri_check, headers=headers, timeout=aiohttp.ClientTimeout(total=timeout_sec), allow_redirects=True, ssl=False) as resp:
            elapsed = round((asyncio.get_event_loop().time() - start_time) * 1000, 1)
            status = resp.status

            # If status matches missing code
            if m_code and status == m_code:
                return None

            # Read text if string validation is required
            text = ""
            if e_string or m_string:
                try:
                    text = await resp.text(errors="ignore")
                except Exception:
                    pass

            # Missing string test
            if m_string and m_string in text:
                return None

            # Expected string test
            if e_string:
                if e_string not in text:
                    return None
            else:
                # If no e_string, check expected status code
                if e_code and status != e_code:
                    return None

            # User found!
            return {
                "platform": name,
                "category": cat,
                "url": uri_pretty,
                "check_url": uri_check,
                "status_code": status,
                "response_time_ms": elapsed,
                "confidence": "HIGH" if (e_string or status == 200) else "MEDIUM"
            }
    except Exception:
        return None

async def _fetch_github_details(session: aiohttp.ClientSession, username: str) -> Optional[Dict[str, Any]]:
    """Enrich with GitHub public user details."""
    url = f"https://api.github.com/users/{username}"
    headers = {"User-Agent": "GodsEye-OSINT-Recon"}
    try:
        async with session.get(url, headers=headers, timeout=5) as resp:
            if resp.status == 200:
                data = await resp.json()
                return {
                    "real_name": data.get("name"),
                    "bio": data.get("bio"),
                    "company": data.get("company"),
                    "location": data.get("location"),
                    "blog": data.get("blog"),
                    "public_repos": data.get("public_repos"),
                    "followers": data.get("followers"),
                    "avatar_url": data.get("avatar_url"),
                    "created_at": data.get("created_at")
                }
    except Exception:
        pass
    return None

async def scan_username(username: str, core_only: bool = True, category_filter: Optional[str] = None, concurrency: int = 35) -> Dict[str, Any]:
    """Execute concurrent username recon across the signature database."""
    all_sites = load_site_signatures()
    target_sites = []

    for s in all_sites:
        name = s.get("name", "")
        cat = s.get("category", "")
        if category_filter and category_filter.lower() != "all" and cat.lower() != category_filter.lower():
            continue
        if core_only and name not in CORE_PLATFORMS:
            continue
        target_sites.append(s)

    # Fallback if no target sites matched
    if not target_sites:
        target_sites = all_sites[:50]

    semaphore = asyncio.Semaphore(concurrency)
    found_profiles: List[Dict[str, Any]] = []

    async def _worker(session, site):
        async with semaphore:
            res = await _probe_single_site(session, site, username)
            if res:
                found_profiles.append(res)

    async with aiohttp.ClientSession() as session:
        tasks = [_worker(session, s) for s in target_sites]
        await asyncio.gather(*tasks)

        # Enriched checks
        github_profile = await _fetch_github_details(session, username)

    # Sort profiles alphabetically
    found_profiles.sort(key=lambda x: x["platform"])

    return {
        "username": username,
        "scanned_count": len(target_sites),
        "found_count": len(found_profiles),
        "enriched": {
            "github": github_profile,
            "gravatar_hash": hashlib.md5(username.lower().strip().encode()).hexdigest()
        },
        "profiles": found_profiles
    }
