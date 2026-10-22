import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(__file__))
import lead_store
import job_scout
import cold_emailer
import generate_html_dashboard

def run_daily_autopilot(live_dispatch=False, do_scrape=False, min_match=40, hours_old=168):
    print("="*70)
    print("🚀 CAREER HUNTER AUTONOMOUS JOB & OUTREACH PIPELINE")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)

    # Step 1: Initialize Database
    lead_store.init_db()

    # Step 2: Scout LinkedIn Remote Jobs & Recruiter Posts
    if do_scrape:
        print(f"\n[Autopilot] 🌐 LIVE SCRAPE MODE: Querying fresh LinkedIn remote postings (past {hours_old}h)...")
        matched_jobs = job_scout.scout_linkedin_jobs(hours_old=hours_old, min_match=min_match)
    else:
        print("\n[Autopilot] ⚡ FAST CACHE MODE: Syncing existing scored database (Use --scrape for fresh live pull)...")
        matched_jobs = job_scout.rescore_existing_db(min_match=min_match)

    print(f"[Autopilot] Found {len(matched_jobs)} jobs matching >= {min_match}% of skills.")

    # Step 3: Generate Markdown & HTML Reports in Downloads
    job_scout.generate_markdown_report(matched_jobs)
    os.system("python3 " + os.path.join(os.path.dirname(__file__), "generate_html_dashboard.py"))

    # Step 4: Check Pending HR Recruiter Leads
    all_leads = lead_store.get_all_leads()
    pending_leads = lead_store.get_pending_leads(min_match=min_match)
    sent_count = sum(1 for l in all_leads if l.get("status") == "email_sent")

    print(f"\n[Autopilot] 📬 HR Outreach Database Status:")
    print(f"  • Total Leads in Database: {len(all_leads)}")
    print(f"  • Applications Already Sent: {sent_count} (Protected from duplicate emailing)")
    print(f"  • New Pending Leads: {len(pending_leads)}")

    if pending_leads:
        for l in pending_leads:
            print(f"    - {l.get('recruiter_name')} ({l.get('company')}) -> {l.get('email')} | Match: {l.get('match_score')}% | Role: {l.get('job_title')}")
    else:
        print("    ℹ️ You are all caught up! All current leads have already received your resume.")

    # Step 5: Cold Email Outreach
    if pending_leads:
        if live_dispatch:
            print("\n[Autopilot] ⚡ LIVE DISPATCH: Sending cold emails with resume attached...")
            cold_emailer.dispatch_pending_leads(test_mode=False, dry_run=False, min_match=min_match)
        else:
            print("\n[Autopilot] ℹ️ DRY RUN / VERIFIED MODE: To send real cold emails to recruiters, run with --live")
            cold_emailer.dispatch_pending_leads(dry_run=True, min_match=min_match)

    print("\n" + "="*70)
    print("✅ AUTOPILOT RUN COMPLETED!")
    print(f"📁 Reports & CSV in Downloads:")
    print("  - /home/upc/Downloads/recruiter_leads_master.csv")
    print("  - /home/upc/Downloads/Recruiter_Leads_Master.html")
    print("  - /home/upc/Downloads/LinkedIn_Remote_Jobs_Matched.html")
    print("="*70)

if __name__ == "__main__":
    live = "--live" in sys.argv
    scrape = "--scrape" in sys.argv
    run_daily_autopilot(live_dispatch=live, do_scrape=scrape, min_match=40)
