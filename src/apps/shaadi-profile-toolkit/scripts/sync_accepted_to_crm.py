#!/usr/bin/env python3
"""
Sync Accepted Shaadi Profiles into Matrimony CRM & Mobile VCF Contacts
- Parses inbox_accepted_live_dump.json (230+ live accepted profiles)
- Enriches each profile with complete demographics, unmasked phone, greeting cue, and incoming message
- Preserves existing manual user notes, stage assignments, call schedules, and stars
- Synchronizes across shaadi-worktree, every_thing_claude, and pradeep-workspace
- Rebuilds shaadi_contacts.vcf for 1-tap mobile phone import
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DASHBOARD_DIR = BASE_DIR / "dashboard"

CRM_LEADS_PATHS = [
    DATA_DIR / "matrimony_crm_leads.json",
    Path("/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json"),
    Path("/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json")
]

VCF_PATHS = [
    DASHBOARD_DIR / "shaadi_contacts.vcf",
    Path("/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/shaadi_contacts.vcf"),
    Path("/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard/shaadi_contacts.vcf")
]

def height_str(h):
    if not h:
        return ""
    try:
        val = int(h)
        return f"{val // 12}ft {val % 12}in"
    except Exception:
        return str(h)

def build_greeting_cue(posted_by, display_name):
    pb = (posted_by or "").lower()
    fname = display_name.split()[0] if display_name else "there"
    if "parent" in pb or "guardian" in pb:
        return "Say: \x27Hello Uncle & Aunty,\x27"
    elif "sibling" in pb:
        return f"Say: \x27Hello, I came across your sister {fname}\\x27s profile...\x27"
    else:
        return f"Say: \x27Hi {fname},\x27"

def sync_leads():
    existing_leads = {}
    for p in CRM_LEADS_PATHS:
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    existing_leads = json.load(f)
                break
            except Exception:
                pass

    print(f"Loaded {len(existing_leads)} existing CRM leads.")

    dump_path = DATA_DIR / "inbox_accepted_live_dump.json"
    live_dump = {}
    if dump_path.exists():
        try:
            with open(dump_path, "r", encoding="utf-8") as f:
                live_dump = json.load(f)
        except Exception as e:
            print(f"Error loading {dump_path}: {e}")

    wa_registry = {}
    wa_path = DATA_DIR / "whatsapp_sent_registry.json"
    if wa_path.exists():
        try:
            with open(wa_path, "r", encoding="utf-8") as f:
                wa_registry = json.load(f)
        except Exception:
            pass

    batch_accepted = []
    audit_path = DATA_DIR / "5_batches_accepted_audit.json"
    if audit_path.exists():
        try:
            with open(audit_path, "r", encoding="utf-8") as f:
                batch_accepted = json.load(f)
        except Exception:
            pass

    new_count = 0
    updated_count = 0

    for pid, item in live_dump.items():
        if not isinstance(item, dict):
            continue

        pb = item.get("profileBrief", {})
        ac = item.get("account", {})
        ct = item.get("contact", {})
        req = item.get("request", {}).get("connect", {})
        chat = item.get("chat_details", {})
        conn = item.get("connect", {})

        name = pb.get("Name", {}).get("displayName") or f"Candidate ({pid})"
        age = str(pb.get("age") or "")
        height = height_str(pb.get("height"))
        edu = pb.get("education") or ""
        occ = pb.get("occupation") or ""
        income = pb.get("income") or ""
        loc = pb.get("location") or f"{pb.get("city", "")}, {pb.get("state", "")}".strip(", ")
        caste = pb.get("caste") or ""
        sub_caste = pb.get("sub_caste") or ""
        posted_by = ac.get("posted_by") or item.get("profile_fields", {}).get("d_postedBy") or "Parent / Guardian"
        phone = ct.get("clean_phone") or ct.get("mobile") or ""
        email = ct.get("email") or ""
        photo = ""
        photos_list = item.get("photo_details", {}).get("photos", [])
        if photos_list and isinstance(photos_list, list):
            photo_obj = photos_list[0]
            domain = photo_obj.get("domain_name", "https://img2.shaadi.com")
            part = photo_obj.get("250X310") or photo_obj.get("150X200") or photo_obj.get("medium") or ""
            if part:
                photo = f"{domain}{part}" if not part.startswith("http") else part

        incoming_msg = req.get("message") or ""
        accepted_date = str(conn.get("status_updated_date") or conn.get("viewed_date") or "")
        last_online = chat.get("lastonlinetext") or chat.get("activity_text") or ""
        greeting_cue = build_greeting_cue(posted_by, name)

        wa_sent = False
        if phone and (phone in wa_registry or f"+91{phone}" in wa_registry or f"91{phone}" in wa_registry):
            wa_sent = True
        if pid in wa_registry:
            wa_sent = True

        if pid in existing_leads:
            lead = existing_leads[pid]
            lead["name"] = lead.get("name") or name
            lead["age"] = lead.get("age") or age
            lead["height_str"] = height or lead.get("height_str", "")
            lead["edu"] = lead.get("edu") or edu
            lead["occ"] = lead.get("occ") or occ
            lead["income"] = lead.get("income") or income
            lead["loc"] = lead.get("loc") or loc
            lead["caste"] = lead.get("caste") or caste
            lead["sub_caste"] = sub_caste or lead.get("sub_caste", "")
            lead["posted_by"] = lead.get("posted_by") or posted_by
            lead["greeting_cue"] = greeting_cue
            lead["phone"] = lead.get("phone") or phone
            lead["email"] = lead.get("email") or email
            if photo and not lead.get("photo"):
                lead["photo"] = photo
            lead["incoming_msg"] = incoming_msg or lead.get("incoming_msg", "")
            lead["last_online"] = last_online or lead.get("last_online", "")
            lead["wa_sent"] = wa_sent or lead.get("wa_sent", False)
            if not lead.get("stage") or lead.get("stage") == "dispatched":
                lead["stage"] = "replied" if incoming_msg else ("whatsapp_sent" if wa_sent else "accepted")
            updated_count += 1
        else:
            stage = "replied" if incoming_msg else ("whatsapp_sent" if wa_sent else "accepted")
            lead = {
                "pid": pid,
                "name": name,
                "age": age,
                "height_str": height,
                "edu": edu,
                "occ": occ,
                "income": income,
                "loc": loc,
                "caste": caste,
                "sub_caste": sub_caste,
                "posted_by": posted_by,
                "greeting_cue": greeting_cue,
                "phone": phone,
                "email": email,
                "photo": photo,
                "incoming_msg": incoming_msg,
                "last_online": last_online,
                "wa_sent": wa_sent,
                "stage": stage,
                "notes": "",
                "call_date": "",
                "call_time": "",
                "call_agenda": "",
                "call_status": "None",
                "star": False,
                "updated_at": datetime.now().isoformat()
            }
            existing_leads[pid] = lead
            new_count += 1

    for b in batch_accepted:
        pid = b.get("pid")
        if not pid:
            continue
        phone = b.get("phone") or ""
        if pid in existing_leads:
            if phone and not existing_leads[pid].get("phone"):
                existing_leads[pid]["phone"] = phone
        else:
            name = b.get("name") or f"Candidate ({pid})"
            lead = {
                "pid": pid,
                "name": name,
                "age": str(b.get("age") or ""),
                "height_str": "",
                "edu": b.get("education") or "",
                "occ": b.get("occupation") or "",
                "income": "",
                "loc": b.get("location") or "",
                "caste": b.get("caste") or "",
                "sub_caste": "",
                "posted_by": "Parent / Guardian",
                "greeting_cue": build_greeting_cue("Parent / Guardian", name),
                "phone": phone,
                "email": "",
                "photo": "",
                "incoming_msg": "",
                "last_online": "",
                "wa_sent": bool(b.get("whatsapp_status")),
                "stage": "accepted",
                "notes": "",
                "call_date": "",
                "call_time": "",
                "call_agenda": "",
                "call_status": "None",
                "star": False,
                "updated_at": datetime.now().isoformat()
            }
            existing_leads[pid] = lead
            new_count += 1

    print(f"Sync complete: {new_count} newly added leads, {updated_count} enriched existing leads. Total leads: {len(existing_leads)}")

    for p in CRM_LEADS_PATHS:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(existing_leads, f, indent=2, ensure_ascii=False)
            print(f"Saved: {p}")
        except Exception as e:
            print(f"Error saving to {p}: {e}")

    vcf_cards = []
    contact_count = 0
    for pid, l in existing_leads.items():
        phone = l.get("phone", "").strip()
        if not phone or len(phone) < 10:
            continue

        clean_p = phone[-10:]
        name = l.get("name", "Candidate")
        posted = l.get("posted_by", "Family")
        occ = l.get("occ", "Professional")
        edu = l.get("edu", "")
        caste = l.get("caste", "")
        loc = l.get("loc", "")
        cue = l.get("greeting_cue", "")
        msg = l.get("incoming_msg", "")

        vcard = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"FN:{name} - Shaadi ({posted})",
            f"N:{name};Shaadi;;;",
            f"ORG:Shaadi.com Match;{caste}",
            f"TITLE:{occ} ({edu})",
            f"TEL;TYPE=CELL,VOICE:+91{clean_p}",
            f"NOTE:PID: {pid}\nAge: {l.get("age", "")}y, Height: {l.get("height_str", "")}\nLoc: {loc}\nGreeting: {cue}\nIncoming Note: {msg}\nProfile: https://my.shaadi.com/profile?profileid={pid}",
            f"URL:https://my.shaadi.com/profile?profileid={pid}",
            "END:VCARD"
        ]
        vcf_cards.append("\n".join(vcard))
        contact_count += 1

    vcf_content = "\n\n".join(vcf_cards)
    for vp in VCF_PATHS:
        try:
            vp.parent.mkdir(parents=True, exist_ok=True)
            with open(vp, "w", encoding="utf-8") as f:
                f.write(vcf_content)
            print(f"Saved VCF ({contact_count} contacts): {vp}")
        except Exception as e:
            print(f"Error saving VCF {vp}: {e}")

    return {
        "total_leads": len(existing_leads),
        "new_added": new_count,
        "contacts_in_vcf": contact_count
    }

if __name__ == "__main__":
    sync_leads()
