#!/usr/bin/env python3
"""
Update Phone Number Script
Updates all outreach templates, email scripts, and logs with Pradeep's phone number (${CANDIDATE_PHONE}).
"""

import os

files_to_update = [
    "GlobalCareer-AI-Engine/dispatch_human_spaced_150.py",
    "GlobalCareer-AI-Engine/dispatch_verified_150.py",
    "GlobalCareer-AI-Engine/dispatch_migration_outreach.py",
    "GlobalCareer-AI-Engine/run_monitor_pass.py"
]

for filepath in files_to_update:
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        updated = content.replace("Phone / WhatsApp: Available upon request", "Phone / WhatsApp: ${CANDIDATE_PHONE}")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"[SUCCESS] Updated phone number in {filepath}")
    else:
        print(f"[SKIP] File not found: {filepath}")
