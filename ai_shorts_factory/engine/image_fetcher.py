"""
Image Fetcher Engine
Fetches high-resolution, copyright-free images from Wikimedia Commons API
for animals, dinosaurs, science, and kids educational subjects.
"""
import requests
import subprocess
from pathlib import Path

HEADERS = {"User-Agent": "KidsEducationVideoBot/1.0 (contact@kidsvideo.org)"}

class ImageFetcher:
    def __init__(self, cache_dir="ai_shorts_factory/assets/images"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch_image_for_topic(self, topic, output_jpg_path):
        """
        Searches Wikipedia/Wikimedia for topic and downloads 1080p+ photo.
        Returns: output_jpg_path if successful, None if not found.
        """
        output_jpg_path = Path(output_jpg_path)
        output_jpg_path.parent.mkdir(parents=True, exist_ok=True)

        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "titles": topic,
            "prop": "pageimages",
            "format": "json",
            "pithumbsize": 1280
        }
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=6)
            data = r.json()
            pages = data.get("query", {}).get("pages", {})
            for p in pages.values():
                if "thumbnail" in p:
                    img_url = p["thumbnail"]["source"]
                    img_res = requests.get(img_url, headers=HEADERS, timeout=10)
                    if img_res.status_code == 200:
                        output_jpg_path.write_bytes(img_res.content)
                        return str(output_jpg_path)
        except Exception as e:
            print(f"[!] Error fetching image for {topic}: {e}")

        return None

    def create_motion_video(self, image_path, duration_sec, output_mp4_path):
        """
        Applies a smooth Ken Burns slow zoom (motion) to the image,
        cropping to vertical 1080x1920 9:16 HD.
        """
        output_mp4_path = Path(output_mp4_path)
        output_mp4_path.parent.mkdir(parents=True, exist_ok=True)

        # Scale to cover 1080x1920 then slow zoom in
        total_frames = int(duration_sec * 30)
        vf = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            f"zoompan=z='min(zoom+0.0010,1.25)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
        )
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", str(image_path),
            "-vf", vf,
            "-t", f"{duration_sec:.2f}",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            str(output_mp4_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            return str(output_mp4_path)
        return None
