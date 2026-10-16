#!/usr/bin/env python3
"""
Upload Pending Day 2 & Animated Stories Batches to Tiny Explorers TV.
Attempts uploading Day 2 (Space & Ocean) and Animated Moral Stories.
"""

import sys
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader

def upload_pending():
    uploader = YouTubeUploader()
    uploader.authenticate()

    day2_dir = Path("ai_shorts_factory/output/batch_2026-10-17_1792186308")
    stories_dir = Path("ai_shorts_factory/output/batch_2026-10-17_1792190898")

    targets = []
    if day2_dir.exists():
        for d in sorted(day2_dir.glob("video_*")):
            if d.is_dir() and (d / "short_video.mp4").exists():
                targets.append((d, "Day 2 Space/Ocean"))

    if stories_dir.exists():
        for d in sorted(stories_dir.glob("video_*")):
            if d.is_dir() and (d / "short_video.mp4").exists():
                targets.append((d, "Animated Story"))

    print(f"📦 Found {len(targets)} pending videos to upload across 2 batches.")
    
    # Starting schedule tomorrow from 01:00 UTC
    now_utc = datetime.now(timezone.utc)
    base_schedule = (now_utc + timedelta(days=1)).replace(hour=1, minute=0, second=0, microsecond=0)
    
    success_count = 0
    for idx, (folder, category) in enumerate(targets):
        publish_time = (base_schedule + timedelta(hours=idx * 2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(f"\n[{idx+1}/{len(targets)}] Uploading ({category}): {folder.name} -> Target Slot: {publish_time}...")
        try:
            res = uploader.upload_from_folder(
                folder,
                privacy_status="private",
                publish_at=publish_time
            )
            print(f"  ✅ Uploaded: {res['url']}")
            success_count += 1
        except Exception as e:
            err_str = str(e)
            if "uploadLimitExceeded" in err_str:
                print(f"  ⚠️ YouTube 24-hr rolling upload quota still cooling down.")
                print(f"  🛑 Successfully uploaded {success_count} videos before cap.")
                print(f"  ⏳ Run this script again at the next 24-hr window reset: python3 upload_pending_batches.py")
                return success_count
            else:
                print(f"  ❌ Error uploading {folder.name}: {e}")
                
    print(f"\n🎉 Finished uploading all {success_count} videos!")
    return success_count

if __name__ == "__main__":
    upload_pending()
