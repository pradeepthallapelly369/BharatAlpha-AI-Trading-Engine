"""
God's Eye - Intelligence Dorking & Entity Resolution Engine
Generates targeted OSINT Google/Bing/Yandex dorks across 6 specialized investigative vectors,
and performs live Wikipedia/Wikidata entity resolution for instant biographical and context intelligence.
"""

import urllib.parse
import urllib.request
import json
from typing import Dict, Any, List

def query_wikipedia_entity(query: str) -> List[Dict[str, Any]]:
    """Live entity resolution via Wikipedia Search API."""
    url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&utf8=&format=json&srlimit=5"
    headers = {"User-Agent": "GodsEye-OSINT-Recon/1.0"}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            results = []
            for item in data.get("query", {}).get("search", []):
                title = item.get("title", "")
                clean_snippet = item.get("snippet", "").replace('<span class="searchmatch">', '').replace('</span>', '')
                results.append({
                    "title": title,
                    "snippet": clean_snippet,
                    "page_id": item.get("pageid"),
                    "wordcount": item.get("wordcount"),
                    "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
                })
            return results
    except Exception:
        return []

def generate_investigative_dorks(name: str, handle: str = "", location: str = "", extra_kw: str = "") -> Dict[str, Any]:
    """
    Generate professional OSINT search dorks across 6 categories.
    """
    target = name.strip() or handle.strip()
    if not target:
        return {"error": "Target identifier required"}

    # Base query term
    quoted_target = f'"{target}"'
    loc_clause = f' "{location}"' if location else ""

    categories = [
        {
            "category": "Social & Professional Dossier",
            "icon": "user-check",
            "description": "Uncover hidden social accounts, professional bios, and public mentions",
            "dorks": [
                {
                    "label": "LinkedIn Profile & Posts",
                    "query": f'site:linkedin.com/in OR site:linkedin.com/pub {quoted_target}{loc_clause}'
                },
                {
                    "label": "Twitter/X Handles & Mentions",
                    "query": f'site:twitter.com OR site:x.com {quoted_target}{loc_clause}'
                },
                {
                    "label": "Instagram & Facebook Profiles",
                    "query": f'(site:instagram.com OR site:facebook.com) {quoted_target}'
                },
                {
                    "label": "Multi-Platform Aggregators",
                    "query": f'(site:about.me OR site:linktr.ee OR site:carrd.co OR site:bio.link) {quoted_target}'
                }
            ]
        },
        {
            "category": "Documents, Resumes & PDFs",
            "icon": "file-text",
            "description": "Search for exposed resumes, presentations, internal spreadsheets, and PDF records",
            "dorks": [
                {
                    "label": "Resumes & CVs",
                    "query": f'{quoted_target} (filetype:pdf OR filetype:docx) (resume OR "curriculum vitae" OR CV)'
                },
                {
                    "label": "Spreadsheets & Registries",
                    "query": f'{quoted_target} (filetype:xlsx OR filetype:xls OR filetype:csv)'
                },
                {
                    "label": "Presentations & Whitepapers",
                    "query": f'{quoted_target} (filetype:ppt OR filetype:pptx OR filetype:pdf) ("confidential" OR "presentation")'
                }
            ]
        },
        {
            "category": "Leaks, Pastes & Credentials",
            "icon": "shield-alert",
            "description": "Detect data dumps, exposed code credentials, and pastebin leaks",
            "dorks": [
                {
                    "label": "Pastebin & Dump Sites",
                    "query": f'site:pastebin.com OR site:throwbin.io OR site:rentry.co OR site:ghostbin.co {quoted_target}'
                },
                {
                    "label": "Exposed Config & Env Files",
                    "query": f'{quoted_target} (filetype:env OR filetype:yaml OR filetype:json) ("api_key" OR "password" OR "token")'
                },
                {
                    "label": "GitHub Gists & Public Commits",
                    "query": f'site:gist.github.com {quoted_target}'
                }
            ]
        },
        {
            "category": "Public Registries & Government Gazettes",
            "icon": "landmark",
            "description": "Legal filings, company directorships, gazette notifications, and academic publications",
            "dorks": [
                {
                    "label": "Government & Official Portals",
                    "query": f'(site:gov OR site:nic.in OR site:mil) {quoted_target}{loc_clause}'
                },
                {
                    "label": "Corporate Directorship & Filings",
                    "query": f'(site:zaubacorp.com OR site:opencorporates.com OR site:crunchbase.com) {quoted_target}'
                },
                {
                    "label": "Academic & Research Publications",
                    "query": f'(site:edu OR site:ac.in OR site:researchgate.net OR site:arxiv.org) {quoted_target}'
                }
            ]
        },
        {
            "category": "Direct Contact Footprint",
            "icon": "mail",
            "description": "Locate email addresses, phone numbers, and messaging links",
            "dorks": [
                {
                    "label": "Email Patterns & Mentions",
                    "query": f'{quoted_target} ("@gmail.com" OR "@yahoo.com" OR "@outlook.com" OR "@proton.me")'
                },
                {
                    "label": "Phone & WhatsApp Links",
                    "query": f'{quoted_target} ("wa.me" OR "tel:" OR "phone" OR "mobile" OR "+91")'
                }
            ]
        }
    ]

    # Populate engine pivot links for each dork
    for cat in categories:
        for item in cat["dorks"]:
            q = item["query"]
            encoded = urllib.parse.quote(q)
            item["google_url"] = f"https://www.google.com/search?q={encoded}"
            item["bing_url"] = f"https://www.bing.com/search?q={encoded}"
            item["duckduckgo_url"] = f"https://duckduckgo.com/?q={encoded}"
            item["yandex_url"] = f"https://yandex.com/search/?text={encoded}"

    wiki_results = query_wikipedia_entity(target)

    return {
        "target": target,
        "location": location,
        "wikipedia_entity_intel": wiki_results,
        "dork_categories": categories
    }
