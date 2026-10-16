"""
YouTube Agent & Channel Monitor Engine
Connects Claude / Antigravity with YouTube Data API v3 for:
- Live channel stats (subscribers, views, video count)
- Shorts status tracking (public vs scheduled, live views, likes)
- Virality & Niche Trend Analyzer (scrapes top-performing competitor Shorts)
- Automatic Challenge State Sync (updates challenge_state.json)
"""
import os
import json
from pathlib import Path
from datetime import datetime, timezone

from ai_shorts_factory.config import OUTPUT_DIR, DATA_DIR
from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader
from ai_shorts_factory.challenge_tracker import load_state, save_state

class YouTubeAgent:
    def __init__(self):
        self.uploader = YouTubeUploader()
        self.youtube = None

    def ensure_auth(self):
        if not self.youtube:
            self.uploader.authenticate()
            self.youtube = self.uploader.youtube
        return self.youtube

    def get_channel_overview(self):
        """Fetches live channel statistics and info."""
        self.ensure_auth()
        res = self.youtube.channels().list(
            part="snippet,statistics,contentDetails",
            mine=True
        ).execute()

        if not res.get("items"):
            return None

        item = res["items"][0]
        snippet = item.get("snippet", {})
        stats = item.get("statistics", {})

        return {
            "title": snippet.get("title"),
            "channel_id": item.get("id"),
            "description": snippet.get("description", "")[:120],
            "custom_url": snippet.get("customUrl", ""),
            "subscribers": int(stats.get("subscriberCount", 0)),
            "views": int(stats.get("viewCount", 0)),
            "video_count": int(stats.get("videoCount", 0)),
            "hidden_subscribers": stats.get("hiddenSubscriberCount", False)
        }

    def get_tracked_shorts_status(self):
        """
        Gathers all uploaded video IDs from output directories and checks their
        live YouTube status, views, likes, and scheduled publish times.
        """
        self.ensure_auth()
        video_map = {}

        # Scan for youtube schedule json files
        for sched_file in OUTPUT_DIR.glob("**/youtube_schedule*.json"):
            try:
                data = json.loads(sched_file.read_text())
                for item in data:
                    res = item.get("result", {})
                    vid = res.get("video_id")
                    if vid and vid not in video_map:
                        video_map[vid] = {
                            "video_id": vid,
                            "folder": item.get("folder", ""),
                            "scheduled_for": item.get("scheduled_for", ""),
                            "title": res.get("title", "")
                        }
            except Exception:
                continue

        if not video_map:
            return []

        # Batch query YouTube videos.list (up to 50 at once)
        v_ids = list(video_map.keys())
        yt_results = []
        for i in range(0, len(v_ids), 50):
            chunk = v_ids[i:i+50]
            try:
                res = self.youtube.videos().list(
                    part="snippet,status,statistics",
                    id=",".join(chunk)
                ).execute()

                for item in res.get("items", []):
                    vid = item["id"]
                    status = item.get("status", {})
                    stats = item.get("statistics", {})
                    snip = item.get("snippet", {})

                    base = video_map.get(vid, {})
                    yt_results.append({
                        "video_id": vid,
                        "title": snip.get("title", base.get("title")),
                        "privacy": status.get("privacyStatus"),
                        "publish_at": status.get("publishAt", base.get("scheduled_for")),
                        "views": int(stats.get("viewCount", 0)),
                        "likes": int(stats.get("likeCount", 0)),
                        "comments": int(stats.get("commentCount", 0)),
                        "is_live": status.get("privacyStatus") == "public",
                        "url": f"https://youtube.com/shorts/{vid}"
                    })
            except Exception as e:
                print(f"[!] Error querying YouTube for chunk: {e}")

        return yt_results

    def sync_challenge_tracker(self):
        """
        Fetches live channel metrics and updates challenge_state.json automatically.
        """
        channel = self.get_channel_overview()
        if not channel:
            return None

        state = load_state()
        state["metrics"]["total_views"] = channel["views"]
        state["metrics"]["total_subscribers"] = channel["subscribers"]

        # Calculate live published count vs scheduled
        shorts = self.get_tracked_shorts_status()
        public_count = sum(1 for s in shorts if s.get("is_live"))
        if public_count > 0:
            state["metrics"]["total_videos_posted"] = max(state["metrics"]["total_videos_posted"], public_count)

        save_state(state)
        return {
            "channel": channel,
            "shorts_tracked": len(shorts),
            "public_shorts": public_count,
            "updated_state": state["metrics"]
        }

    def analyze_virality(self, niche="kids_animals", query=None, max_results=5):
        """
        Virality Analyzer Tool:
        Scrapes top-performing viral Shorts in a given niche, analyzes their title hooks,
        view-to-like ratios, and delivers actionable content strategies.
        """
        self.ensure_auth()
        if not query:
            niche_query_map = {
                "kids_animals": "cute baby animals facts shorts",
                "kids_dinos": "dinosaur facts for kids shorts",
                "kids_space": "space mysteries for kids shorts",
                "kids_ocean": "deep sea creatures ocean shorts",
                "kids_stories": "kids animated moral story shorts",
                "did_you_know": "mind blowing facts did you know shorts"
            }
            query = niche_query_map.get(niche, f"{niche} shorts")

        try:
            search_res = self.youtube.search().list(
                part="snippet",
                q=query,
                type="video",
                videoDuration="short",
                order="viewCount",
                maxResults=max_results
            ).execute()

            v_ids = [item["id"]["videoId"] for item in search_res.get("items", [])]
            if not v_ids:
                return []

            stats_res = self.youtube.videos().list(
                part="snippet,statistics",
                id=",".join(v_ids)
            ).execute()

            competitor_data = []
            for item in stats_res.get("items", []):
                s = item.get("statistics", {})
                snip = item.get("snippet", {})
                views = int(s.get("viewCount", 0))
                likes = int(s.get("likeCount", 0))
                ratio = round((likes / max(1, views)) * 100, 2)

                competitor_data.append({
                    "title": snip.get("title"),
                    "video_id": item["id"],
                    "url": f"https://youtube.com/shorts/{item['id']}",
                    "channel": snip.get("channelTitle"),
                    "views": views,
                    "likes": likes,
                    "engagement_rate": f"{ratio}%",
                    "tags": snip.get("tags", [])[:5]
                })

            return competitor_data
        except Exception as e:
            print(f"[!] Error in virality analysis: {e}")
            return []

    def print_daily_dashboard(self):
        """Prints a comprehensive terminal monitoring report."""
        print("=" * 68)
        print("📊 YOUTUBE AGENT: DAILY CHANNEL & SHORTS MONITOR")
        print("=" * 68)

        sync = self.sync_challenge_tracker()
        if not sync:
            print("❌ Failed to connect to YouTube account.")
            return

        ch = sync["channel"]
        print(f"📺 Channel:     {ch['title']} (ID: {ch['channel_id']})")
        print(f"👥 Subscribers: {ch['subscribers']:,}")
        print(f"👁️ Total Views: {ch['views']:,}")
        print(f"🎬 Total Vids:  {ch['video_count']:,}")
        print(f"📂 Monitored:   {sync['shorts_tracked']} Shorts Tracked ({sync['public_shorts']} Currently Live)")
        print("=" * 68)

        shorts = self.get_tracked_shorts_status()
        if shorts:
            print("📹 TRACKED SHORTS PERFORMANCE QUEUE:")
            for s in shorts[:10]:
                status_badge = "🟢 LIVE" if s["is_live"] else f"⏳ Scheduled ({s['publish_at'][:16]})"
                print(f"  • [{status_badge}] {s['title'][:48]}... | Views: {s['views']} | Likes: {s['likes']}")
        print("=" * 68)

if __name__ == "__main__":
    import sys
    agent = YouTubeAgent()
    arg = sys.argv[1] if len(sys.argv) > 1 else "dashboard"
    if arg in ["dashboard", "status"]:
        agent.print_daily_dashboard()
    elif arg == "virality":
        print("🔥 Analyzing viral shorts across niche...")
        outliers = agent.analyze_niche_virality()
        print(f"Found {len(outliers)} viral inspirations.")
        for o in outliers[:5]:
            print(f"  • {o['title']} ({o['views']:,} views) -> {o['url']}")
    elif arg == "queue":
        shorts = agent.get_tracked_shorts_status()
        print(f"📋 Currently Monitored Shorts Queue ({len(shorts)} items):")
        for s in shorts:
            badge = "🟢 PUBLIC" if s["is_live"] else f"⏳ Scheduled for {s['publish_at']}"
            print(f"  • [{badge}] {s['title']} -> {s['url']}")
    else:
        agent.print_daily_dashboard()

