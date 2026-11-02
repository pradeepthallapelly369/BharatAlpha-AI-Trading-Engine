"""
God's Eye - Correlation & Synapse Knowledge Graph Engine
Fuses multimodal intelligence fragments (Image, Identity, Geospatial, Dorks)
into a unified Knowledge Graph and computes overall reconnaissance confidence.
"""

from typing import Dict, Any, List

def build_synapse_graph(
    target_name: str,
    image_intel: Dict[str, Any] = None,
    identity_intel: Dict[str, Any] = None,
    geo_intel: Dict[str, Any] = None,
    dork_intel: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Constructs a graph network compatible with Vis.js Network visualization.
    """
    image_intel = image_intel or {}
    identity_intel = identity_intel or {}
    geo_intel = geo_intel or {}
    dork_intel = dork_intel or {}

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    node_ids = set()

    def add_node(nid: str, label: str, group: str, title: str = "", shape: str = "dot", size: int = 25):
        if nid not in node_ids:
            node_ids.add(nid)
            nodes.append({
                "id": nid,
                "label": label,
                "group": group,
                "title": title or label,
                "shape": shape,
                "size": size
            })

    def add_edge(source: str, target: str, label: str = "", arrows: str = "to"):
        edges.append({
            "from": source,
            "to": target,
            "label": label,
            "arrows": arrows
        })

    # Root Target Node
    root_id = "target_root"
    add_node(root_id, target_name or "Target Entity", "target", "Central Target Entity", shape="diamond", size=38)

    # 1. Integrate Identity nodes
    if "profiles" in identity_intel and isinstance(identity_intel["profiles"], list):
        for p in identity_intel["profiles"][:20]:
            plat = p.get("platform", "Platform")
            nid = f"acc_{plat.lower().replace(' ', '_')}"
            add_node(nid, plat, "account", f"{plat}: {p.get('url', '')}", shape="dot", size=20)
            add_edge(root_id, nid, "profile")

    enriched = identity_intel.get("enriched") or {}
    if isinstance(enriched, dict):
        github = enriched.get("github")
        if isinstance(github, dict):
            if github.get("company"):
                comp_id = f"comp_{str(github['company']).lower().replace(' ', '_')[:20]}"
                add_node(comp_id, str(github["company"]), "entity", f"Company: {github['company']}", shape="box", size=22)
                add_edge(root_id, comp_id, "works_at")
            if github.get("location"):
                loc_id = f"loc_{str(github['location']).lower().replace(' ', '_')[:20]}"
                add_node(loc_id, str(github["location"]), "location", f"Location: {github['location']}", shape="triangle", size=24)
                add_edge(root_id, loc_id, "resides")

    # 2. Integrate Geospatial nodes
    if "latitude" in geo_intel and "longitude" in geo_intel:
        addr = geo_intel.get("address_breakdown") or {}
        city_name = addr.get("city") or addr.get("state") or geo_intel.get("query") or "Geotag"
        loc_id = f"geo_{geo_intel['latitude']}_{geo_intel['longitude']}"
        add_node(loc_id, f"📍 {city_name}", "location", f"{geo_intel.get('display_name', '')}", shape="triangle", size=28)
        add_edge(root_id, loc_id, "geo_anchor")

    # 3. Integrate Image nodes
    if "hashes" in image_intel and isinstance(image_intel["hashes"], dict):
        dhash = image_intel["hashes"].get("dhash", "hash")
        img_id = f"img_{str(dhash)[:8]}"
        dhash_label = f"Visual [{str(dhash)[:6]}]"
        add_node(img_id, dhash_label, "media", f"SHA256: {image_intel['hashes'].get('sha256', '')}", shape="square", size=22)
        add_edge(root_id, img_id, "visual_fingerprint")

        # Link image GPS if distinct
        img_gps = image_intel.get("gps_intel") or {}
        if isinstance(img_gps, dict) and "latitude" in img_gps and "longitude" in img_gps:
            img_loc_id = f"img_loc_{img_gps['latitude']}_{img_gps['longitude']}"
            rev_geo = img_gps.get("reverse_geocoded") or {}
            add_node(img_loc_id, "EXIF GPS Point", "location", f"EXIF: {rev_geo.get('display_name', '')}", shape="triangle", size=24)
            add_edge(img_id, img_loc_id, "exif_coordinates")

    # 4. Integrate Wikipedia entities
    if "wikipedia_entity_intel" in dork_intel and isinstance(dork_intel["wikipedia_entity_intel"], list):
        for wiki in dork_intel["wikipedia_entity_intel"][:3]:
            wiki_id = f"wiki_{wiki.get('page_id', '0')}"
            add_node(wiki_id, f"Wiki: {wiki.get('title', '')}", "entity", wiki.get('snippet', ''), shape="box", size=20)
            add_edge(root_id, wiki_id, "encyclopedic_match")

    # Calculate Confidence Score (0 - 100%)
    score = 15  # baseline seed
    if identity_intel.get("found_count", 0) > 0:
        score += min(35, identity_intel["found_count"] * 5)
    if isinstance(enriched, dict) and enriched.get("github"):
        score += 15
    if "latitude" in geo_intel:
        score += 20
    if image_intel.get("forensic_flags", {}).get("has_exif"):
        score += 15

    confidence_score = min(98, score)
    confidence_level = "VERY HIGH" if confidence_score >= 80 else ("HIGH" if confidence_score >= 60 else ("MODERATE" if confidence_score >= 40 else "PRELIMINARY"))

    return {
        "confidence_score": confidence_score,
        "confidence_level": confidence_level,
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "graph_data": {
            "nodes": nodes,
            "edges": edges
        }
    }
