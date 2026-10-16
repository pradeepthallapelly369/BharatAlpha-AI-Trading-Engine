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

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
