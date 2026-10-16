"""
60-Day Challenge Tracker & Dashboard
Manages the daily roadmap, video production logs, views, and monetization milestones.
"""
import argparse
import json
import os
from pathlib import Path
from datetime import datetime

from ai_shorts_factory.config import DATA_DIR

STATE_FILE = DATA_DIR / "challenge_state.json"

DEFAULT_STATE = {
    "challenge_name": "60-Day 100 Videos/Day AI Faceless Empire",
    "start_date": datetime.now().strftime("%Y-%m-%d"),
    "target_days": 60,
    "target_videos_total": 6000,
    "current_day": 1,
    "accounts_active": 5,
    "metrics": {
        "total_videos_created": 0,
        "total_videos_posted": 0,
        "total_views": 0,
        "total_subscribers": 0,
        "estimated_income_usd": 0.0
    },
    "history": []
}

def load_state():
    if not STATE_FILE.exists():
        save_state(DEFAULT_STATE)
        return DEFAULT_STATE
    try:
        return json.loads(STATE_FILE.read_text())
    except Exception:
        return DEFAULT_STATE

def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2))

def print_dashboard():
    state = load_state()
    metrics = state["metrics"]
    cur_day = state["current_day"]
    tot_days = state["target_days"]
    videos_posted = metrics["total_videos_posted"]
    views = metrics["total_views"]
    subs = metrics["total_subscribers"]
    income = metrics["estimated_income_usd"]

    def bar(current, target, length=24):
        pct = min(1.0, current / target) if target > 0 else 0
        filled = int(length * pct)
        return "█" * filled + "░" * (length - filled) + f" {pct * 100:.1f}%"

    sep = "=" * 68
    print()
    print(sep)
    print(" 🏆  60-DAY AI SHORTS AUTOMATION COMMAND CENTER  🏆")
    print(sep)
    print(f" 📅 Challenge Day:      Day {cur_day} of {tot_days}")
    print(f" 🎯 Progress Bar:       [{bar(cur_day, tot_days)}]")
    print(f" 📹 Videos Created:     {metrics["total_videos_created"]}")
    print(f" 🚀 Videos Posted:      {videos_posted}")
    print(f" 👀 Total Views:        {views:,}")
    print(f" 👥 Total Followers:    {subs:,}")
    print(f" 💰 Total Revenue:      ${income:,.2f}")
    print("-" * 68)
    print(" 🎯 MONETIZATION MILESTONES:")
    print(f" • 100k Views (Traction):          [{bar(views, 100_000)}]")
    print(f" • 1,000 Subscribers:             [{bar(subs, 1_000)}]")
    print(f" • YouTube Partner (3M Views):     [{bar(views, 3_000_000)}]")
    print(f" • TikTok Creator Fund (10M Views): [{bar(views, 10_000_000)}]")
    print(sep)
    print()
    print("💡 TODAY STRATEGIC ACTION:")
    print(" 1. Run batch generation:  python3 -m ai_shorts_factory.batch_runner --count 10 --niche random")
    print(" 2. Distribute across your accounts (2-3 videos per channel).")
    print(" 3. Space out uploads: 11:00 AM, 3:00 PM, 6:00 PM, 9:00 PM local time.")
    print(" 4. Pin the engagement comment generated in metadata.json to boost algorithm comments.")
    print(sep)
    print()

def record_videos_created(count):
    state = load_state()
    state["metrics"]["total_videos_created"] = state["metrics"].get("total_videos_created", 0) + count
    save_state(state)

def log_progress(day, videos, views, subs=0, income=0.0, note=""):
    state = load_state()
    state["current_day"] = max(state["current_day"], day)
    state["metrics"]["total_videos_posted"] += videos
    state["metrics"]["total_views"] += views
    state["metrics"]["total_subscribers"] += subs
    state["metrics"]["estimated_income_usd"] += income

    entry = {
        "timestamp": datetime.now().isoformat(),
        "day": day,
        "videos": videos,
        "views": views,
        "subscribers": subs,
        "income": income,
        "note": note
    }
    state["history"].append(entry)
    save_state(state)
    print(f"✅ Successfully logged Day {day} metrics! Total views: {state["metrics"]["total_views"]:,}")
    print_dashboard()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="60-Day Challenge Tracker")
    subparsers = parser.add_subparsers(dest="command")

    status_parser = subparsers.add_parser("status", help="Show current dashboard")
    
    log_parser = subparsers.add_parser("log", help="Log daily results")
    log_parser.add_argument("--day", type=int, required=True, help="Challenge day number (1-60)")
    log_parser.add_argument("--videos", type=int, default=10, help="Videos posted today")
    log_parser.add_argument("--views", type=int, default=0, help="New views gained today")
    log_parser.add_argument("--subs", type=int, default=0, help="New subscribers gained today")
    log_parser.add_argument("--income", type=float, default=0.0, help="Income in USD earned today")
    log_parser.add_argument("--note", type=str, default="", help="Daily notes")

    args = parser.parse_args()

    if args.command == "log":
        log_progress(args.day, args.videos, args.views, args.subs, args.income, args.note)
    else:
        print_dashboard()
