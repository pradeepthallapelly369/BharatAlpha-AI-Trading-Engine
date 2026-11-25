#!/usr/bin/env python3
"""
Dual-Engine Autonomous Dispatcher for Goud 205 Cohort
------------------------------------------------------
Phase 1: Fresh Candidates (61) -> Connect Request + High-EQ Personalized Note (Smart Goud Community Mention)
Phase 2: Pending Candidates (142) -> High-EQ Follow-Up Chat + Official Platform Reminder + Beacon Touch
"""

import os
import sys
import subprocess
import time
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NEW_DISPATCH_SCRIPT = os.path.join(SCRIPT_DIR, 'dispatch_new_goud_205.py')
FOLLOWUP_DISPATCH_SCRIPT = os.path.join(SCRIPT_DIR, 'dispatch_followup_goud_205.py')
LOGS_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..', 'logs'))
MASTER_LOG = os.path.join(LOGS_DIR, 'dispatch_goud_205_live.log')

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    formatted = f"[{ts}] {msg}"
    print(formatted, flush=True)
    with open(MASTER_LOG, 'a', encoding='utf-8') as f:
        f.write(formatted + "\n")

def main():
    log("=" * 70)
    log("🚀 STARTING DUAL-PHASE AUTONOMOUS GOUD 205 OUTREACH & FOLLOW-UP RUN")
    log("=" * 70)

    # PHASE 1: Connect requests to Fresh Uncontacted Candidates
    log("\n>>> PHASE 1: Dispatching Connect Requests & Smart Goud Notes to Fresh Leads...")
    proc1 = subprocess.Popen([sys.executable, NEW_DISPATCH_SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in iter(proc1.stdout.readline, ''):
        line_clean = line.strip()
        if line_clean:
            log(f"[PHASE 1] {line_clean}")
    proc1.wait()
    log(f">>> Phase 1 finished with exit code {proc1.returncode}.")

    # Inter-phase safety pause
    log("\n⏳ Pausing 10s before launching Phase 2 follow-ups...")
    time.sleep(10)

    # PHASE 2: Follow-up on Pending Contacted Candidates
    log("\n>>> PHASE 2: Dispatching High-EQ Follow-Ups & Reminders to Pending Leads...")
    proc2 = subprocess.Popen([sys.executable, FOLLOWUP_DISPATCH_SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in iter(proc2.stdout.readline, ''):
        line_clean = line.strip()
        if line_clean:
            log(f"[PHASE 2] {line_clean}")
    proc2.wait()
    log(f">>> Phase 2 finished with exit code {proc2.returncode}.")

    log("\n" + "=" * 70)
    log("🎉 DUAL-PHASE GOUD 205 DISPATCH & FOLLOW-UP RUN COMPLETE!")
    log("=" * 70)

if __name__ == '__main__':
    main()
