"""
YouTube Shorts Automation & Uploader Engine
Supports direct uploading, scheduled releases, thumbnail setting, and COPPA compliance.
"""
import os
import sys
import json
import time
import argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone

from ai_shorts_factory.config import DATA_DIR, OUTPUT_DIR

# Scopes needed to upload and manage YouTube videos
YOUTUBE_UPLOAD_SCOPE = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]
CLIENT_SECRETS_FILE = DATA_DIR / "client_secrets.json"
TOKEN_FILE = DATA_DIR / "youtube_token.json"

NICHE_CATEGORY_MAP = {
    "kids_animals": "15",    # Pets & Animals
    "kids_dinos": "27",      # Education
    "kids_space": "27",      # Education
    "kids_ocean": "15",      # Pets & Animals
    "kids_stories": "27",    # Education / Bedtime Stories
    "kids_riddles": "24",    # Entertainment
    "did_you_know": "27",    # Education
    "reddit_stories": "24",  # Entertainment
    "dark_psychology": "27", # Education
    "would_you_rather": "24",# Entertainment
    "scary_mysteries": "24", # Entertainment
    "stoic_discipline": "27" # Education
}

class YouTubeUploader:
    def __init__(self, secrets_file=CLIENT_SECRETS_FILE, token_file=TOKEN_FILE):
        self.secrets_file = Path(secrets_file)
        self.token_file = Path(token_file)
        self.youtube = None

    def is_configured(self):
        return self.secrets_file.exists() or self.token_file.exists()

    def authenticate(self, headless=True):
        """
        Authenticates via Google OAuth2 and caches credentials in youtube_token.json.
        """
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build

        creds = None
        if self.token_file.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_file), YOUTUBE_UPLOAD_SCOPE)
            except Exception as e:
                print(f"[!] Error loading stored credentials: {e}")

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"[!] Token refresh failed: {e}")
                    creds = None

            if not creds:
                if not self.secrets_file.exists():
                    raise FileNotFoundError(
                        f"Missing OAuth client secrets at: {self.secrets_file}\n"
                        "Please download client_secrets.json from Google Cloud Console:\n"
                        "1. Go to console.cloud.google.com -> APIs & Services -> Credentials\n"
                        "2. Create 'OAuth client ID' (Application type: Desktop App)\n"
                        f"3. Download JSON and place at: {self.secrets_file}"
                    )

                flow = InstalledAppFlow.from_client_secrets_file(str(self.secrets_file), YOUTUBE_UPLOAD_SCOPE)
                if headless:
                    creds = flow.run_local_server(port=0, open_browser=False)
                else:
                    creds = flow.run_local_server(port=0)

            # Save the refreshed/new credentials
            self.token_file.parent.mkdir(parents=True, exist_ok=True)
            self.token_file.write_text(creds.to_json())

        self.youtube = build("youtube", "v3", credentials=creds)
        print("✅ YouTube Data API authenticated successfully!")

        try:
            ch_res = self.youtube.channels().list(mine=True, part="snippet").execute()
            items = ch_res.get("items", [])
            if items:
                ch_title = items[0]["snippet"]["title"]
                ch_id = items[0]["id"]
                print(f"📺 Connected to YouTube Channel: '{ch_title}' (ID: {ch_id})")
            else:
                print()
                print("=" * 68)
                print("⚠️  NO YOUTUBE CHANNEL FOUND ON THIS GOOGLE ACCOUNT YET")
                print("=" * 68)
                print("Your Google account is signed in, but doesn't have a YouTube Channel created.")
                print("To create your channel profile in 10 seconds:")
                print("  👉 Click: https://www.youtube.com/create_channel")
                print("  👉 Enter your Channel Name (e.g. 'Kids Dino & Animal World')")
                print("  👉 Click 'Create channel'")
                print("=" * 68)
        except Exception:
            pass

        return self.youtube

    def upload_video(
        self,
        video_path,
        title,
        description,
        tags=None,
        category_id="27",
        privacy_status="private",
        publish_at=None,
        made_for_kids=True,
        thumbnail_path=None
    ):
        """
        Uploads an MP4 video directly to YouTube.
        Returns: dict with video_id, url, and upload metadata.
        """
        from googleapiclient.http import MediaFileUpload

        if self.youtube is None:
            self.authenticate()

        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found at: {video_path}")

        # Ensure title is within 100 characters
        clean_title = title[:100]

        snippet = {
            "title": clean_title,
            "description": description,
            "tags": tags or ["#shorts"],
            "categoryId": str(category_id),
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en"
        }

        status = {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": made_for_kids
        }

        # If scheduling for future release, privacy must be private
        if publish_at:
            status["privacyStatus"] = "private"
            status["publishAt"] = publish_at

        body = {
            "snippet": snippet,
            "status": status
        }

        print(f"[*] Starting upload of '{video_path.name}' ({video_path.stat().st_size / (1024*1024):.1f} MB)...")
        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
        request = self.youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        response = None
        try:
            while response is None:
                status_obj, response = request.next_chunk()
                if status_obj:
                    print(f"    Upload progress: {int(status_obj.progress() * 100)}%")
        except Exception as e:
            err_str = str(e)
            if "youtubeSignupRequired" in err_str:
                print()
                print("=" * 68)
                print("❌ UPLOAD PAUSED: YouTube Channel Signup Required")
                print("=" * 68)
                print("Your Google account does not have a YouTube Channel set up yet.")
                print("To fix this right now:")
                print("  1. Open: https://www.youtube.com/create_channel")
                print("  2. Type any channel name (e.g. 'Kids Dino & Animal World')")
                print("  3. Click 'Create channel'")
                print("  4. Re-run this command!")
                print("=" * 68)
            elif "uploadLimitExceeded" in err_str:
                print()
                print("=" * 68)
                print("⚠️ YOUTUBE DAILY UPLOAD LIMIT REACHED (24-Hour Window)")
                print("=" * 68)
                print("YouTube imposes a 10-upload daily cap on brand new channels.")
                print("You already have 10 videos uploaded & publishing today!")
                print("To unlock higher upload limits:")
                print("  👉 Complete 1-time phone verification: https://www.youtube.com/verify")
                print("  👉 The limit automatically resets in 24 hours (00:00 UTC).")
                print("Your rendered Day 2 videos are safely stored and ready to post tomorrow.")
                print("=" * 68)
            raise

        video_id = response.get("id")
        video_url = f"https://youtube.com/shorts/{video_id}"
        print(f"✅ Video uploaded successfully! Video ID: {video_id}")
        print(f"    URL: {video_url}")

        # Set custom thumbnail if available
        if thumbnail_path and Path(thumbnail_path).exists():
            try:
                print(f"[*] Setting custom thumbnail: {thumbnail_path}...")
                thumb_media = MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")
                self.youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=thumb_media
                ).execute()
                print("✅ Thumbnail updated successfully!")
            except Exception as e:
                print(f"[!] Warning: Could not set thumbnail: {e}")

        return {
            "video_id": video_id,
            "url": video_url,
            "title": clean_title,
            "privacy": status["privacyStatus"],
            "publish_at": publish_at,
            "response": response
        }

    def upload_from_folder(self, folder_path, privacy_status="private", publish_at=None, dry_run=False):
        """
        Loads metadata.json and short_video.mp4 from a generated video folder and uploads.
        """
        folder = Path(folder_path)
        meta_file = folder / "metadata.json"
        video_file = folder / "short_video.mp4"
        thumb_file = folder / "short_video.jpg"

        if not meta_file.exists():
            raise FileNotFoundError(f"metadata.json missing in: {folder}")
        if not video_file.exists():
            raise FileNotFoundError(f"short_video.mp4 missing in: {folder}")

        meta = json.loads(meta_file.read_text())
        niche = meta.get("niche", "did_you_know")
        category_id = NICHE_CATEGORY_MAP.get(niche, "27")
        made_for_kids = niche.startswith("kids")

        if dry_run:
            print()
            print(f"🔍 [DRY RUN] Would upload: {folder.name}")
            print(f"   Title:        {meta['title']}")
            print(f"   Video File:   {video_file} ({video_file.stat().st_size / (1024*1024):.1f} MB)")
            print(f"   Thumbnail:    {thumb_file if thumb_file.exists() else 'Auto'}")
            print(f"   Category ID:  {category_id} ({niche})")
            print(f"   Made for Kids:{made_for_kids}")
            print(f"   Privacy:      {privacy_status}")
            print(f"   Publish At:   {publish_at or 'Immediate'}")
            return {
                "dry_run": True,
                "folder": str(folder),
                "title": meta["title"],
                "publish_at": publish_at
            }

        return self.upload_video(
            video_path=video_file,
            title=meta["title"],
            description=meta["description"],
            tags=meta.get("hashtags", []),
            category_id=category_id,
            privacy_status=privacy_status,
            publish_at=publish_at,
            made_for_kids=made_for_kids,
            thumbnail_path=thumb_file if thumb_file.exists() else None
        )

    def schedule_batch(self, batch_dir, start_hour=11, interval_hours=3, days_offset=0, dry_run=True):
        """
        Schedules all videos in a batch directory across optimized posting times.
        Example schedule: 11:00 AM, 2:00 PM, 5:00 PM, 8:00 PM UTC.
        """
        batch_path = Path(batch_dir)
        folders = sorted([f for f in batch_path.iterdir() if f.is_dir() and (f / "metadata.json").exists()])

        print("=" * 68)
        print("📅 YOUTUBE SHORTS AUTOMATED BATCH SCHEDULER")
        print(f"📂 Batch Directory: {batch_path}")
        print(f"📹 Found Videos:    {len(folders)}")
        print(f"⏰ Start Time:      {start_hour:02d}:00 UTC (Offset: +{days_offset} days)")
        print(f"⏳ Interval:        Every {interval_hours} hours")
        print(f"⚙️ Mode:            {'[DRY RUN - No Upload]' if dry_run else '[LIVE UPLOAD]'}")
        print("=" * 68)

        now = datetime.now(timezone.utc)
        base_time = now.replace(hour=start_hour, minute=0, second=0, microsecond=0)
        if base_time < now:
            base_time += timedelta(days=1)
        if days_offset > 0:
            base_time += timedelta(days=days_offset)

        if not dry_run:
            if not self.is_configured():
                print()
                print("=" * 68)
                print("🔑 ACTION REQUIRED: YouTube OAuth Setup (First-Time)")
                print("=" * 68)
                print("To connect your YouTube channel and publish videos hands-free:")
                print("  1. Go to: https://console.cloud.google.com/apis/credentials")
                print("  2. Create an 'OAuth 2.0 Client ID' (Application type: Desktop App).")
                print(f"  3. Download the JSON and save it to:")
                print(f"     👉 {self.secrets_file}")
                print()
                print("  Switching to [DRY RUN] mode to generate your posting schedule matrix...")
                print("=" * 68)
                print()
                dry_run = True
            else:
                try:
                    self.authenticate()
                except Exception as e:
                    print(f"⚠️ Authentication error: {e}")
                    print("Switching to [DRY RUN] mode...")
                    dry_run = True

        schedule_plan = []
        for idx, f in enumerate(folders):
            scheduled_time = base_time + timedelta(hours=idx * interval_hours)
            publish_at_iso = scheduled_time.strftime("%Y-%m-%dT%H:%M:%SZ")

            try:
                res = self.upload_from_folder(
                    folder_path=f,
                    privacy_status="private",
                    publish_at=publish_at_iso,
                    dry_run=dry_run
                )
                schedule_plan.append({
                    "index": idx + 1,
                    "folder": f.name,
                    "scheduled_for": publish_at_iso,
                    "result": res
                })
            except Exception as e:
                print(f"[!] Upload batch interrupted at video {idx+1}: {e}")
                break

        plan_file = batch_path / f"youtube_schedule_{'dry_run' if dry_run else 'live'}.json"
        plan_file.write_text(json.dumps(schedule_plan, indent=2))
        print()
        print("=" * 68)
        print(f"✅ Batch scheduling plan saved to: {plan_file}")
        print("=" * 68)
        return schedule_plan

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YouTube Shorts Automation & Uploader")
    subparsers = parser.add_subparsers(dest="command")

    # Upload single folder
    upload_p = subparsers.add_parser("upload", help="Upload a single short folder")
    upload_p.add_argument("--folder", type=str, required=True, help="Path to video directory containing metadata.json")
    upload_p.add_argument("--privacy", type=str, default="private", choices=["public", "unlisted", "private"])
    upload_p.add_argument("--publish-at", type=str, default=None, help="Scheduled publish time (ISO 8601)")
    upload_p.add_argument("--dry-run", action="store_true", help="Simulate upload without API call")

    # Schedule batch
    batch_p = subparsers.add_parser("schedule-batch", help="Schedule an entire batch of videos")
    batch_p.add_argument("--batch-dir", type=str, required=True, help="Path to batch directory")
    batch_p.add_argument("--start-hour", type=int, default=11, help="Hour of the day to start posting (UTC, 0-23)")
    batch_p.add_argument("--interval", type=int, default=3, help="Hours between scheduled videos")
    batch_p.add_argument("--dry-run", action="store_true", default=True, help="Simulate without uploading")
    batch_p.add_argument("--live", action="store_true", help="Perform live uploads to YouTube")

    # Auth command
    subparsers.add_parser("auth", help="Authorize with your YouTube Google account")

    args = parser.parse_args()
    uploader = YouTubeUploader()

    if args.command == "auth":
        uploader.authenticate(headless=False)
    elif args.command == "upload":
        uploader.upload_from_folder(args.folder, privacy_status=args.privacy, publish_at=args.publish_at, dry_run=args.dry_run)
    elif args.command == "schedule-batch":
        is_dry = not args.live
        uploader.schedule_batch(args.batch_dir, start_hour=args.start_hour, interval_hours=args.interval, dry_run=is_dry)
    else:
        parser.print_help()
