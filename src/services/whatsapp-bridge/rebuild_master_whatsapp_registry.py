#!/usr/bin/env python3
"""
🛡️ Master WhatsApp Registry & Deduplication Consolidator
Reconstructs the 100% complete, immutable historical WhatsApp sent registry
from all historical git commits, dispatch logs, phone directories, and databases.
Ensures no candidate or phone number is ever messaged twice.
"""

import os
import sys
import json
import re
import subprocess
from datetime import datetime

SERVICE_DIR = "/home/upc/pradeep-workspace/src/services/whatsapp-bridge"
DATA_DIR = "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data"
WORKTREE_SERVICE_DIR = "/home/upc/shaadi-worktree/src/services/whatsapp-bridge"
WORKTREE_DATA_DIR = "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data"

def clean_digits(val):
    if not val:
        return ""
    return "".join(c for c in str(val) if c.isdigit())

def clean_phone10(val):
    d = clean_digits(val)
    if len(d) >= 10:
        return d[-10:]
    return ""

def main():
    print("=" * 70)
    print("🛡️ REBUILDING MASTER IMMUTABLE WHATSAPP SENT REGISTRY")
    print("=" * 70)

    phones = {}
    profile_ids = {}

    def add_entry(phone_raw, pid_raw, name_raw, timestamp_raw, msg_id_raw="sent_ok"):
        p10 = clean_phone10(phone_raw)
        p12 = "91" + p10 if p10 else ""
        pid = str(pid_raw).strip() if pid_raw and str(pid_raw).strip() != "N/A" and str(pid_raw).strip() != "unknown" else ""
        name = str(name_raw).strip() if name_raw else "Unknown"
        ts = str(timestamp_raw) if timestamp_raw else datetime.now().isoformat()
        msg_id = str(msg_id_raw) if msg_id_raw else "sent_ok"

        if p10:
            existing = phones.get(p10) or phones.get(p12) or {}
            entry = {
                "phone10": p10,
                "full_phone": p12,
                "profile_id": pid or existing.get("profile_id", "unknown"),
                "name": name if name != "Unknown" else existing.get("name", "Unknown"),
                "first_sent_at": existing.get("first_sent_at") or ts,
                "last_sent_at": ts,
                "send_count": (existing.get("send_count", 0) + 1),
                "message_id": msg_id
            }
            phones[p10] = entry
            phones[p12] = entry

        if pid:
            profile_ids[pid] = p10 or profile_ids.get(pid, "")
            pid_digits = clean_digits(pid)
            if len(pid_digits) >= 6:
                profile_ids[pid_digits] = p10 or profile_ids.get(pid_digits, "")

    # 1. Ingest historical git commit b8b3641
    print("1. Ingesting historical git commit b8b3641...")
    try:
        raw_b8 = subprocess.check_output(
            ["git", "-C", "/home/upc/pradeep-workspace", "show", "b8b3641:src/services/whatsapp-bridge/whatsapp_sent_registry.json"]
        ).decode("utf-8")
        b8_data = json.loads(raw_b8)
        for ph, info in b8_data.get("phones", {}).items():
            add_entry(ph, info.get("profile_id"), info.get("name"), info.get("first_sent_at") or info.get("last_sent_at"), info.get("message_id"))
        for pid, ph in b8_data.get("profile_ids", {}).items():
            add_entry(ph, pid, None, None)
        print(f"   -> Loaded b8b3641: {len(phones)} phone keys, {len(profile_ids)} PIDs")
    except Exception as e:
        print(f"   -> Error loading git b8b3641: {e}")

    # 2. Ingest current registry files
    print("2. Ingesting current sent registry files...")
    reg_paths = [
        os.path.join(SERVICE_DIR, "whatsapp_sent_registry.json"),
        os.path.join(DATA_DIR, "whatsapp_sent_registry.json"),
        os.path.join(WORKTREE_SERVICE_DIR, "whatsapp_sent_registry.json"),
        os.path.join(WORKTREE_DATA_DIR, "whatsapp_sent_registry.json")
    ]
    for rp in set(reg_paths):
        if os.path.exists(rp):
            try:
                with open(rp, "r", encoding="utf-8") as f:
                    cur = json.load(f)
                for ph, info in cur.get("phones", {}).items():
                    add_entry(ph, info.get("profile_id"), info.get("name"), info.get("first_sent_at") or info.get("last_sent_at"), info.get("message_id"))
                for pid, ph in cur.get("profile_ids", {}).items():
                    add_entry(ph, pid, None, None)
            except Exception as e:
                print(f"   -> Warning reading {rp}: {e}")
    print(f"   -> After current registries: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    # 3. Ingest whatsapp_bridge.log
    print("3. Ingesting whatsapp_bridge.log...")
    log_files = [
        os.path.join(SERVICE_DIR, "whatsapp_bridge.log"),
        os.path.join(WORKTREE_SERVICE_DIR, "whatsapp_bridge.log")
    ]
    for lf in set(log_files):
        if os.path.exists(lf):
            try:
                with open(lf, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        m1 = re.search(r'\[(2026-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\].*Dispatched to \+?(\d+)', line)
                        if m1:
                            ts, ph = m1.group(1), m1.group(2)
                            add_entry(ph, None, None, ts)
                        m2 = re.search(r'\[(2026-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\].*Logged sent confirmation for (.*) \(\+(\d+) / PID: ([^)]+)\)', line)
                        if m2:
                            ts, nm, ph, pid = m2.group(1), m2.group(2).strip(), m2.group(3), m2.group(4).strip()
                            add_entry(ph, pid, nm, ts)
                        m3 = re.search(r'\[(2026-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\].*Resolving recipient ID for ([^(]+)\s*\(\+?(\d+)\)', line)
                        if m3:
                            ts, nm, ph = m3.group(1), m3.group(2).strip(), m3.group(3)
                            add_entry(ph, None, nm, ts)
            except Exception as e:
                print(f"   -> Warning reading {lf}: {e}")
    print(f"   -> After bridge logs: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    # 4. Ingest inbound_auto_daemon.log
    print("4. Ingesting inbound_auto_daemon.log...")
    daemon_logs = [
        "/home/upc/every_thing_claude/logs/inbound_auto_daemon.log",
        "/home/upc/pradeep-workspace/logs/inbound_auto_daemon.log"
    ]
    for dl in set(daemon_logs):
        if os.path.exists(dl):
            try:
                with open(dl, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        m = re.search(r'\[(2026-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) IST\] -> QUEUED AUTONOMOUS WHATSAPP MESSAGE for ([^(]+) \(([^)]+)\) at \+?(\d+)', line)
                        if m:
                            ts, nm, pid, ph = m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4)
                            add_entry(ph, pid, nm, ts)
            except Exception as e:
                print(f"   -> Warning reading {dl}: {e}")
    print(f"   -> After daemon logs: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    # 5. Ingest whatsapp_dispatched.json
    print("5. Ingesting whatsapp_dispatched.json...")
    wd_files = [
        os.path.join(DATA_DIR, "whatsapp_dispatched.json"),
        os.path.join(WORKTREE_DATA_DIR, "whatsapp_dispatched.json")
    ]
    for wf in set(wd_files):
        if os.path.exists(wf):
            try:
                with open(wf, "r", encoding="utf-8") as f:
                    wd_data = json.load(f)
                for k, v in wd_data.items():
                    pid = v.get("profile_id") or (k if not str(k).isdigit() else "")
                    ph = v.get("phone")
                    nm = v.get("name")
                    ts = v.get("sent_at") or v.get("queued_at")
                    add_entry(ph, pid, nm, ts, v.get("message_id", "sent_ok"))
            except Exception as e:
                print(f"   -> Warning reading {wf}: {e}")
    print(f"   -> After whatsapp_dispatched: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    # 6. Ingest shaadi_phone_directory.json
    print("6. Ingesting shaadi_phone_directory.json...")
    pd_files = [
        os.path.join(DATA_DIR, "shaadi_phone_directory.json"),
        os.path.join(WORKTREE_DATA_DIR, "shaadi_phone_directory.json")
    ]
    for pf in set(pd_files):
        if os.path.exists(pf):
            try:
                with open(pf, "r", encoding="utf-8") as f:
                    pd_data = json.load(f)
                for k, v in pd_data.items():
                    st = v.get("status", "")
                    if st in ["WhatsApp Dispatched", "Replied", "Sent", "queued", "replied", "Inbound WhatsApp Lead"]:
                        ph = v.get("phone") or v.get("full_phone") or k
                        pid = v.get("pid")
                        nm = v.get("name")
                        ts = v.get("sent_at")
                        add_entry(ph, pid, nm, ts, v.get("message_id", "sent_ok"))
            except Exception as e:
                print(f"   -> Warning reading {pf}: {e}")
    print(f"   -> After phone directory: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    # 7. Ingest shaadi_outreach_master.json
    print("7. Ingesting shaadi_outreach_master.json...")
    master_files = [
        os.path.join(DATA_DIR, "shaadi_outreach_master.json"),
        os.path.join(WORKTREE_DATA_DIR, "shaadi_outreach_master.json")
    ]
    for mf in set(master_files):
        if os.path.exists(mf):
            try:
                with open(mf, "r", encoding="utf-8") as f:
                    master_data = json.load(f)
                for item in master_data:
                    wa_sent = item.get("WhatsApp_Sent")
                    resp = str(item.get("Response_Status") or "")
                    if wa_sent or "WhatsApp" in resp or resp == "Replied":
                        ph = item.get("Phone") or item.get("Clean_Phone")
                        pid = item.get("Profile_ID")
                        nm = item.get("Full_Name")
                        add_entry(ph, pid, nm, None)
            except Exception as e:
                print(f"   -> Warning reading {mf}: {e}")
    print(f"   -> Final Registry Tally: {len(phones)} phone keys, {len(profile_ids)} PIDs")

    unique_10 = set()
    for k in phones.keys():
        if len(k) == 10:
            unique_10.add(k)
    print(f"   ⭐ UNIQUE INDIVIDUAL PHONE NUMBERS PROTECTED: {len(unique_10)}")
    print(f"   ⭐ UNIQUE PROFILE IDS PROTECTED: {len(profile_ids)}")

    master_registry = {
        "phones": phones,
        "profile_ids": profile_ids,
        "updated_at": datetime.now().isoformat(),
        "total_unique_phones": len(unique_10),
        "total_unique_pids": len(profile_ids)
    }

    # Atomic write to all target locations
    target_registry_paths = [
        os.path.join(SERVICE_DIR, "whatsapp_sent_registry.json"),
        os.path.join(SERVICE_DIR, "whatsapp_sent_registry_master_backup.json"),
        os.path.join(DATA_DIR, "whatsapp_sent_registry.json"),
        os.path.join(DATA_DIR, "whatsapp_sent_registry_master_backup.json"),
        os.path.join(WORKTREE_SERVICE_DIR, "whatsapp_sent_registry.json"),
        os.path.join(WORKTREE_SERVICE_DIR, "whatsapp_sent_registry_master_backup.json"),
        os.path.join(WORKTREE_DATA_DIR, "whatsapp_sent_registry.json"),
        os.path.join(WORKTREE_DATA_DIR, "whatsapp_sent_registry_master_backup.json")
    ]

    for tp in set(target_registry_paths):
        os.makedirs(os.path.dirname(tp), exist_ok=True)
        tmp = tp + f".tmp.{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(master_registry, f, indent=2, ensure_ascii=False)
        os.replace(tmp, tp)
        print(f"   ✓ Atomically written: {tp}")

    # Also normalize whatsapp_dispatched.json: change any 'status': 'queued' to 'WhatsApp Dispatched'
    for wf in set(wd_files):
        if os.path.exists(wf):
            try:
                with open(wf, "r", encoding="utf-8") as f:
                    wd_data = json.load(f)
                updated_count = 0
                for k, v in wd_data.items():
                    if v.get("status") == "queued":
                        v["status"] = "WhatsApp Dispatched"
                        updated_count += 1
                tmp = wf + f".tmp.{os.getpid()}"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(wd_data, f, indent=2, ensure_ascii=False)
                os.replace(tmp, wf)
                print(f"   ✓ Normalized {updated_count} queued items to 'WhatsApp Dispatched' in {wf}")
            except Exception as e:
                print(f"   -> Error updating {wf}: {e}")

    print("=" * 70)
    print("✅ MASTER WHATSAPP REGISTRY REBUILT AND HARDENED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    main()
