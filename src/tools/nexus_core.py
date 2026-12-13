#!/usr/bin/env python3
"""
Nexus Core: Centralized Workspace, Repository, Service & Skill Engine
Author: Antigravity AI & Pradeep Thallapelly
"""

import os
import sys
import re
import json
import time
import socket
import urllib.request
import subprocess
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

WORKSPACE_ROOT = "/home/upc/every_thing_claude"
COMMUNITY_PLUGINS = os.path.join(WORKSPACE_ROOT, "community-plugins")
SKILLS_DIR = os.path.join(WORKSPACE_ROOT, ".agents", "skills")
CONFIG_DIR = os.path.join(WORKSPACE_ROOT, "config")
CATALOG_PATH = os.path.join(CONFIG_DIR, "central_skills_catalog.json")
REGISTRY_PATH = os.path.join(CONFIG_DIR, "ecosystem_registry.json")

os.makedirs(CONFIG_DIR, exist_ok=True)

CLUSTERS = {
    "core": [
        "superpowers", "prompt-master", "karpathy", "systematic-debugging",
        "accidental-data-loss", "using-superpowers", "executing-plans", "writing-plans", "grilling"
    ],
    "engineering": [
        "tdd", "test", "python", "typescript", "golang", "rust", "cpp", "csharp",
        "docker", "kubernetes", "dbt", "spark", "kafka", "postgres", "mysql",
        "clickhouse", "backend", "api", "redis", "database", "git-", "pyspark",
        "spring", "django", "laravel", "fastapi", "bun", "vite", "nuxt", "react"
    ],
    "design": [
        "ui-ux", "impeccable", "taste", "liquid-glass", "tailwind", "css",
        "make-interfaces", "frontend", "diagram-design", "ppt-master", "design",
        "theme", "canvas", "a11y", "brand-"
    ],
    "research": [
        "rea", "last30days", "exa", "arxiv", "biorxiv", "europepmc", "pubmed",
        "chembl", "clinvar", "gnomad", "research", "understand", "graphify",
        "inspect", "reverse-engineer", "osint", "science", "alphafold"
    ],
    "career": [
        "career", "globalcareer", "resume", "cold-email", "job", "recruiter",
        "linkedin", "qlikhunter", "prospecting", "outreach"
    ],
    "matrimony": [
        "shaadi", "matrimony", "kundali", "gunas", "whatsapp", "candidate", "goud"
    ],
    "media": [
        "video", "shorts", "hyperframes", "openmontage", "manim", "slack-gif",
        "image", "remotion", "videodb"
    ],
    "agents": [
        "paperclip", "openclaw", "hermes", "nemoclaw", "subagent", "dispatch",
        "continuous-agent", "agentic", "agent-harness", "agent-eval"
    ]
}

SERVICES = [
    {
        "id": "omniroute",
        "name": "OmniRoute AI Gateway",
        "port": 20131,
        "ports": [20131, 20132, 20128],
        "type": "systemd",
        "unit": "omniroute.service",
        "role": "Local model router unifying 528 LLMs",
        "url": "http://127.0.0.1:20128"
    },
    {
        "id": "claude-gateway",
        "name": "Claude FastAPI Gateway",
        "port": 8008,
        "type": "systemd",
        "unit": "claude-fastapi-gateway.service",
        "role": "Claude CLI & Antigravity proxy to local OmniRoute",
        "url": "http://127.0.0.1:8008/health"
    },
    {
        "id": "globalcareer",
        "name": "GlobalCareer Dashboard",
        "port": 8888,
        "type": "systemd",
        "unit": "globalcareer-dashboard.service",
        "role": "Autonomous job hunting & analytics portal",
        "url": "http://127.0.0.1:8888"
    },
    {
        "id": "shaadi-portal",
        "name": "Shaadi Matrimony Portal",
        "port": 8085,
        "ports": [8085, 8088, 8090],
        "type": "systemd",
        "unit": "shaadi-portal.service",
        "role": "Candidate match review & Kundali 33 Gunas portal",
        "url": "http://127.0.0.1:8085"
    },
    {
        "id": "shaadi-inbound",
        "name": "Shaadi Inbound Auto-Responder",
        "port": None,
        "type": "systemd",
        "unit": "shaadi-inbound.service",
        "role": "24/7 autonomous incoming match responder & watchdog"
    },
    {
        "id": "whatsapp-bridge",
        "name": "WhatsApp Outreach Bridge",
        "port": None,
        "type": "systemd",
        "unit": "whatsapp-bridge.service",
        "role": "Headless browser bridge for family outreach"
    },
    {
        "id": "openclaw",
        "name": "OpenClaw Agent Gateway",
        "port": 18789,
        "type": "systemd",
        "unit": "openclaw-gateway.service",
        "role": "Autonomous agent runtime gateway",
        "url": "http://127.0.0.1:18789"
    },
    {
        "id": "hermes",
        "name": "Hermes Agent Gateway",
        "port": None,
        "type": "systemd",
        "unit": "hermes-gateway.service",
        "role": "Nous Research Hermes execution gateway"
    },
    {
        "id": "rea-mcp",
        "name": "REA Reverse-Engineering MCP",
        "port": None,
        "type": "process",
        "match": "rea.mjs mcp",
        "role": "IDE reverse-engineering & binary inspection MCP tool"
    }
]

WORKTREES = [
    {
        "id": "main",
        "name": "Main Monorepo",
        "path": "/home/upc/every_thing_claude",
        "branch": "main",
        "role": "Central development & gateway operations"
    },
    {
        "id": "shaadi",
        "name": "Shaadi Outreach Engine",
        "path": "/home/upc/every_thing_claude/.claude/worktrees/shaadi-engine",
        "symlink": "/home/upc/shaadi-worktree",
        "branch": "feature/shaadi-autonomous-engine",
        "role": "Matrimonial outreach, NRI batching & review portals"
    },
    {
        "id": "globalcareer",
        "name": "GlobalCareer Engine",
        "path": "/home/upc/every_thing_claude/.claude/worktrees/globalcareer-engine",
        "symlink": "/home/upc/globalcareer-worktree",
        "branch": "feature/globalcareer-autonomous-engine",
        "role": "APAC, EU, and US 24/7 job hunting & cold outreach"
    },
    {
        "id": "globalcareer-fix",
        "name": "GlobalCareer Fix Worktree",
        "path": "/home/upc/every_thing_claude/.claude/worktrees/globalcareer-fix",
        "branch": "fix/globalcareer-relevance-and-reliability",
        "role": "Relevance tuning and reliability scoring testbed"
    },
    {
        "id": "ai-shorts",
        "name": "AI Shorts Automation",
        "path": "/home/upc/ai-shorts-automation",
        "branch": "main",
        "role": "Dual-channel daily YouTube video automation"
    }
]


def check_port(port, host="127.0.0.1", timeout=0.8):
    if not port:
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except:
        return False


def get_git_status(path):
    if not os.path.exists(path):
        return {"exists": False}
    try:
        branch = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=path, capture_output=True, text=True, timeout=2
        ).stdout.strip()
        commit = subprocess.run(
            ["git", "log", "-1", "--format=%h - %s (%cd)", "--date=format:%Y-%m-%d"],
            cwd=path, capture_output=True, text=True, timeout=2
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=path, capture_output=True, text=True, timeout=2
        ).stdout.strip()
        dirty_count = len(status.splitlines()) if status else 0
        return {
            "exists": True,
            "branch": branch,
            "commit": commit,
            "dirty_count": dirty_count
        }
    except Exception as e:
        return {"exists": True, "error": str(e)}


def build_skills_catalog():
    catalog = []
    if os.path.exists(SKILLS_DIR):
        for sname in sorted(os.listdir(SKILLS_DIR)):
            spath = os.path.join(SKILLS_DIR, sname)
            skill_file = os.path.join(spath, "SKILL.md")
            if os.path.exists(skill_file):
                desc = ""
                try:
                    with open(skill_file, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read(2000)
                        m = re.search(r"description:\s*([^\n]+)", content, re.IGNORECASE)
                        if m:
                            desc = m.group(1).strip().strip("'\"")
                except:
                    pass

                text = (sname + " " + desc).lower()
                category = "general"
                for cat, kw_list in CLUSTERS.items():
                    if any(kw in text for kw in kw_list):
                        category = cat
                        break

                catalog.append({
                    "name": sname,
                    "category": category,
                    "description": desc or f"Specialized AI workflow skill for {sname}",
                    "path": skill_file,
                    "dir": spath
                })

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)

    return catalog


def load_skills_catalog():
    if os.path.exists(CATALOG_PATH):
        try:
            with open(CATALOG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return build_skills_catalog()


def search_skills(query=None, category=None):
    catalog = load_skills_catalog()
    results = []
    q = (query or "").lower().strip()
    c = (category or "").lower().strip()

    for item in catalog:
        if c and item["category"] != c:
            continue
        if not q:
            results.append(item)
            continue
        
        score = 0
        if q == item["name"].lower():
            score += 100
        elif q in item["name"].lower():
            score += 50
        if q in item["description"].lower():
            score += 20
        if q in item["category"].lower():
            score += 10

        if score > 0:
            results.append((score, item))

    if q:
        results.sort(key=lambda x: x[0], reverse=True)
        return [r[1] for r in results]
    return results


def get_ecosystem_status():
    status_report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"),
        "services": [],
        "worktrees": [],
        "skills_count": len(load_skills_catalog())
    }

    for svc in SERVICES:
        is_port_open = check_port(svc["port"]) if svc.get("port") else False
        is_active = False

        if svc.get("type") == "systemd":
            res = subprocess.run(
                ["systemctl", "--user", "is-active", svc["unit"]],
                capture_output=True, text=True
            ).stdout.strip()
            is_active = (res == "active")
        elif svc.get("type") == "process":
            match = svc.get("match", "")
            res = subprocess.run(
                f"pgrep -f '{match}'", shell=True, capture_output=True, text=True
            ).stdout.strip()
            is_active = bool(res)

        status_report["services"].append({
            **svc,
            "is_active": is_active,
            "is_port_open": is_port_open,
            "healthy": is_active or is_port_open
        })

    for wt in WORKTREES:
        git_info = get_git_status(wt["path"])
        status_report["worktrees"].append({
            **wt,
            **git_info
        })

    return status_report


def control_service(unit_or_id, action):
    # Find matching service
    target_unit = None
    for s in SERVICES:
        if s["id"] == unit_or_id or s.get("unit") == unit_or_id or s["name"].lower() == unit_or_id.lower():
            target_unit = s.get("unit")
            break

    if not target_unit:
        target_unit = unit_or_id if unit_or_id.endswith(".service") else f"{unit_or_id}.service"

    cmd = ["systemctl", "--user", action, target_unit]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0, (res.stdout + " " + res.stderr).strip()


def sync_all_community_plugins():
    if not os.path.exists(COMMUNITY_PLUGINS):
        return {"error": "Plugins dir not found"}

    repos = []
    for item in sorted(os.listdir(COMMUNITY_PLUGINS)):
        full_path = os.path.join(COMMUNITY_PLUGINS, item)
        if os.path.isdir(full_path) and os.path.exists(os.path.join(full_path, ".git")):
            repos.append((item, full_path))

    def pull_one(repo_tuple):
        name, path = repo_tuple
        try:
            branch = subprocess.run(["git", "branch", "--show-current"], cwd=path, capture_output=True, text=True).stdout.strip() or "main"
            fetch = subprocess.run(["git", "fetch", "--depth=1"], cwd=path, capture_output=True, text=True, timeout=30)
            pull = subprocess.run(["git", "pull", "--ff-only"], cwd=path, capture_output=True, text=True, timeout=20)
            if pull.returncode == 0:
                out = pull.stdout.strip()
                return {"name": name, "status": "Up to date" if "Already up to date" in out else "Updated"}
            else:
                st = subprocess.run(["git", "status", "--porcelain"], cwd=path, capture_output=True, text=True).stdout.strip()
                if not st:
                    subprocess.run(["git", "reset", "--hard", f"origin/{branch}"], cwd=path, capture_output=True, text=True, timeout=20)
                    return {"name": name, "status": "Synced to origin"}
                return {"name": name, "status": "Modified locally"}
        except Exception as e:
            return {"name": name, "status": f"Error: {str(e)[:30]}"}

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(pull_one, repos))

    build_skills_catalog()
    return results
