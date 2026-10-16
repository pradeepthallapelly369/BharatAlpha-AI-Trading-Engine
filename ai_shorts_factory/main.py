"""
AI Shorts Factory - Unified CLI Interface
"""
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(
        prog="ai_shorts_factory",
        description="⚡ AI Shorts Automation Engine - 60-Day Challenge Command Center"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # generate single short
    gen_parser = subparsers.add_parser("create", help="Create a single viral short")
    gen_parser.add_argument("--niche", type=str, default="did_you_know", help="Niche for the video")
    gen_parser.add_argument("--voice", type=str, default="en-US-ChristopherNeural", help="TTS Voice")

    # batch generate
    batch_parser = subparsers.add_parser("batch", help="Batch generate multiple shorts")
    batch_parser.add_argument("--count", type=int, default=5, help="Number of videos to generate")
    batch_parser.add_argument("--niche", type=str, default="random", help="Niche or 'random'")

    # challenge dashboard
    status_parser = subparsers.add_parser("status", help="Show 60-Day Challenge Dashboard")

    # log challenge progress
    log_parser = subparsers.add_parser("log", help="Log daily results (views, subscribers, income)")
    log_parser.add_argument("--day", type=int, required=True, help="Day number (1-60)")
    log_parser.add_argument("--videos", type=int, default=10, help="Videos posted today")
    log_parser.add_argument("--views", type=int, default=0, help="New views today")
    log_parser.add_argument("--subs", type=int, default=0, help="New subscribers today")
    log_parser.add_argument("--income", type=float, default=0.0, help="Income in USD today")

    # web dashboard
    web_parser = subparsers.add_parser("web", help="Launch interactive Web Dashboard")
    web_parser.add_argument("--port", type=int, default=8099, help="Port to run web server on")

    # download gameplay
    dl_parser = subparsers.add_parser("download-assets", help="Download preset gameplay backgrounds")
    dl_parser.add_argument("--preset", type=str, default="minecraft_parkour", help="Preset gameplay")

    # youtube schedule
    yt_sched = subparsers.add_parser("youtube-schedule", help="Schedule batch upload to YouTube Shorts")
    yt_sched.add_argument("--batch-dir", type=str, required=True, help="Path to batch directory")
    yt_sched.add_argument("--start-hour", type=int, default=11, help="Hour to start posting (UTC)")
    yt_sched.add_argument("--interval", type=int, default=3, help="Hours between posts")
    yt_sched.add_argument("--days-offset", type=int, default=0, help="Days in future to begin schedule (e.g. 1 for tomorrow)")
    yt_sched.add_argument("--live", action="store_true", help="Perform live uploads instead of dry-run")

    # youtube upload single
    yt_up = subparsers.add_parser("youtube-upload", help="Upload a single short to YouTube")
    yt_up.add_argument("--folder", type=str, required=True, help="Video directory containing metadata.json")
    yt_up.add_argument("--privacy", type=str, default="private", choices=["public", "unlisted", "private"])
    yt_up.add_argument("--publish-at", type=str, default=None, help="Scheduled publish time (ISO 8601)")
    # youtube auth
    subparsers.add_parser("youtube-auth", help="Authorize Google account for YouTube Data API")

    # youtube monitor
    subparsers.add_parser("youtube-monitor", help="Monitor live channel statistics and tracked Shorts performance")

    # youtube virality analysis
    yt_vir = subparsers.add_parser("youtube-virality", help="Analyze top viral Shorts in a niche for high-CTR hooks")
    yt_vir.add_argument("--niche", type=str, default="kids_animals", help="Niche to analyze")
    yt_vir.add_argument("--query", type=str, default=None, help="Custom search query")
    yt_vir.add_argument("--count", type=int, default=5, help="Number of viral shorts to analyze")

    args = parser.parse_args()

    if args.command == "create":
        from ai_shorts_factory.engine.pipeline import ShortsPipeline
        pipeline = ShortsPipeline(voice=args.voice)
        pipeline.generate(niche=args.niche)

    elif args.command == "batch":
        from ai_shorts_factory.batch_runner import run_batch
        run_batch(count=args.count, niche=args.niche)

    elif args.command == "status":
        from ai_shorts_factory.challenge_tracker import print_dashboard
        print_dashboard()

    elif args.command == "log":
        from ai_shorts_factory.challenge_tracker import log_progress
        log_progress(args.day, args.videos, args.views, args.subs, args.income)

    elif args.command == "web":
        import uvicorn
        from ai_shorts_factory.web_dashboard import app
        print(f"🚀 Starting AI Shorts Web Dashboard at http://localhost:{args.port}...")
        uvicorn.run(app, host="0.0.0.0", port=args.port)

    elif args.command == "download-assets":
        from ai_shorts_factory.download_backgrounds import download_background, PRESET_SOURCES
        url = PRESET_SOURCES.get(args.preset)
        download_background(url, args.preset)

    elif args.command == "youtube-schedule":
        from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader
        uploader = YouTubeUploader()
        uploader.schedule_batch(
            args.batch_dir,
            start_hour=args.start_hour,
            interval_hours=args.interval,
            days_offset=args.days_offset,
            dry_run=not args.live
        )

    elif args.command == "youtube-upload":
        from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader
        uploader = YouTubeUploader()
        uploader.upload_from_folder(args.folder, privacy_status=args.privacy, publish_at=args.publish_at, dry_run=args.dry_run)

    elif args.command == "youtube-auth":
        from ai_shorts_factory.engine.youtube_uploader import YouTubeUploader
        uploader = YouTubeUploader()
        uploader.authenticate(headless=False)

    elif args.command == "youtube-monitor":
        from ai_shorts_factory.engine.youtube_monitor import YouTubeAgent
        agent = YouTubeAgent()
        agent.print_daily_dashboard()

    elif args.command == "youtube-virality":
        from ai_shorts_factory.engine.youtube_monitor import YouTubeAgent
        agent = YouTubeAgent()
        results = agent.analyze_virality(niche=args.niche, query=args.query, max_results=args.count)
        print("=" * 68)
        print(f"🔥 TOP VIRAL SHORTS IN NICHE: '{args.niche}' (Query: {args.query or 'Default'})")
        print("=" * 68)
        for idx, r in enumerate(results, 1):
            print(f"{idx}. {r['title']}")
            print(f"   Views: {r['views']:,} | Likes: {r['likes']:,} | Engagement: {r['engagement_rate']}")
            print(f"   Channel: {r['channel']} | URL: {r['url']}")
            if r['tags']:
                print(f"   Tags: {', '.join(r['tags'])}")
            print("-" * 50)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
