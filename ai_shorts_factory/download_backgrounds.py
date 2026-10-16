"""
Background Assets Downloader
Downloads copyright-free / creative commons gameplay footage (Minecraft Parkour, GTA 5 Stunts, Subway Surfers)
into assets/backgrounds/ for the shorts generator.
"""
import subprocess
import argparse
from pathlib import Path
from ai_shorts_factory.config import BACKGROUNDS_DIR

PRESET_SOURCES = {
    "minecraft_parkour": "https://www.youtube.com/watch?v=intRX7BRA90",
    "gta_ramps": "https://www.youtube.com/watch?v=uK1X2lKzO48",
    "subway_surfers": "https://www.youtube.com/watch?v=K3fT_j8YxEE"
}

def download_background(url, name="gameplay_background"):
    BACKGROUNDS_DIR.mkdir(parents=True, exist_ok=True)
    target_file = BACKGROUNDS_DIR / f"{name}.%(ext)s"
    print(f"[*] Downloading background footage from {url} to {BACKGROUNDS_DIR}...")
    
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080][ext=mp4]/best[height<=1080][ext=mp4]",
        "--download-sections", "*00:00-05:00",  # grab first 5 mins
        "-o", str(target_file),
        url
    ]
    try:
        subprocess.run(cmd, check=True)
        print("✅ Background footage downloaded successfully!")
    except Exception as e:
        print(f"❌ Error downloading: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download background video assets")
    parser.add_argument("--url", type=str, help="Custom YouTube URL with creative commons gameplay")
    parser.add_argument("--preset", type=str, choices=list(PRESET_SOURCES.keys()), default="minecraft_parkour", help="Choose a preset")
    parser.add_argument("--name", type=str, default="gameplay_pack", help="Base file name")
    args = parser.parse_args()

    url = args.url or PRESET_SOURCES.get(args.preset)
    download_background(url, args.name)
