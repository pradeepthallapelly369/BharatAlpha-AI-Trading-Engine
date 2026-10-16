"""
Image Fetcher & Visual Motion Engine
Fetches high-resolution, copyright-free images from Wikimedia Commons / Wikipedia API
Supports Single & Multi-Scene Ken Burns cuts (zoom in, zoom out, pan up) for high-retention Shorts.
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
            print(f"[!] Error fetching lead image for {topic}: {e}")

        # Fallback to Wikimedia Commons search if Wikipedia lead image wasn't found
        try:
            commons_url = "https://commons.wikimedia.org/w/api.php"
            c_params = {
                "action": "query",
                "generator": "search",
                "gsrsearch": topic,
                "gsrnamespace": 6,
                "prop": "imageinfo",
                "iiprop": "url",
                "iiurlwidth": 1280,
                "format": "json"
            }
            cr = requests.get(commons_url, params=c_params, headers=HEADERS, timeout=8)
            c_pages = cr.json().get("query", {}).get("pages", {})
            for cp in c_pages.values():
                info = cp.get("imageinfo", [{}])[0]
                thumb = info.get("thumburl") or info.get("url")
                if thumb and not thumb.lower().endswith(".svg") and any(ext in thumb.lower() for ext in [".jpg", ".jpeg", ".png", ".webp", "thumb"]):
                    c_res = requests.get(thumb, headers=HEADERS, timeout=12)
                    if c_res.status_code == 200:
                        output_jpg_path.write_bytes(c_res.content)
                        return str(output_jpg_path)
        except Exception as e:
            print(f"[!] Error in Commons fallback for {topic}: {e}")

        return None

    def fetch_multi_scene_images(self, topic, scene_queries=None, work_dir=None, count=3):
        """
        Fetches 2 to 4 distinct high-resolution images for multi-scene visual cuts.
        Uses scene_queries if provided, and supplements from Wikimedia Commons.
        Returns: list of Path objects for downloaded images.
        """
        work_dir = Path(work_dir) if work_dir else self.cache_dir
        work_dir.mkdir(parents=True, exist_ok=True)
        downloaded_paths = []
        seen_urls = set()

        # Step 1: Query specific scene queries from Wikipedia
        if scene_queries:
            for i, q in enumerate(scene_queries):
                if len(downloaded_paths) >= count:
                    break
                try:
                    url = "https://en.wikipedia.org/w/api.php"
                    params = {
                        "action": "query",
                        "titles": q,
                        "prop": "pageimages",
                        "format": "json",
                        "pithumbsize": 1280
                    }
                    r = requests.get(url, params=params, headers=HEADERS, timeout=6)
                    pages = r.json().get("query", {}).get("pages", {})
                    for p in pages.values():
                        if "thumbnail" in p:
                            img_url = p["thumbnail"]["source"]
                            if img_url not in seen_urls and not img_url.lower().endswith(".svg"):
                                res = requests.get(img_url, headers=HEADERS, timeout=10)
                                if res.status_code == 200:
                                    img_path = work_dir / f"scene_{len(downloaded_paths)+1:02d}.jpg"
                                    img_path.write_bytes(res.content)
                                    downloaded_paths.append(img_path)
                                    seen_urls.add(img_url)
                                    break
                except Exception as e:
                    print(f"[!] Error fetching scene query '{q}': {e}")

        # Step 2: Supplement from Wikimedia Commons search if we still need more images
        if len(downloaded_paths) < count:
            try:
                commons_url = "https://commons.wikimedia.org/w/api.php"
                c_params = {
                    "action": "query",
                    "generator": "search",
                    "gsrsearch": topic,
                    "gsrnamespace": 6,
                    "prop": "imageinfo",
                    "iiprop": "url",
                    "iiurlwidth": 1280,
                    "format": "json"
                }
                cr = requests.get(commons_url, params=c_params, headers=HEADERS, timeout=8)
                c_pages = cr.json().get("query", {}).get("pages", {})
                for cp in c_pages.values():
                    if len(downloaded_paths) >= count:
                        break
                    info = cp.get("imageinfo", [{}])[0]
                    thumb = info.get("thumburl") or info.get("url")
                    if thumb and not thumb.lower().endswith(".svg") and any(ext in thumb.lower() for ext in [".jpg", ".jpeg", ".png", ".webp", "thumb"]):
                        if thumb not in seen_urls:
                            res = requests.get(thumb, headers=HEADERS, timeout=10)
                            if res.status_code == 200:
                                img_path = work_dir / f"scene_{len(downloaded_paths)+1:02d}.jpg"
                                img_path.write_bytes(res.content)
                                downloaded_paths.append(img_path)
                                seen_urls.add(thumb)
            except Exception as e:
                print(f"[!] Error in multi-scene Commons supplement: {e}")

        # Fallback: If still nothing, try single image fetch
        if not downloaded_paths:
            fallback_img = work_dir / "scene_01.jpg"
            if self.fetch_image_for_topic(topic, fallback_img):
                downloaded_paths.append(fallback_img)

        return downloaded_paths

    def create_motion_video(self, image_path, duration_sec, output_mp4_path, motion_type="zoom_in"):
        """
        Applies smooth Ken Burns camera motion to an image,
        cropping to vertical 1080x1920 9:16 HD.
        """
        output_mp4_path = Path(output_mp4_path)
        output_mp4_path.parent.mkdir(parents=True, exist_ok=True)

        total_frames = max(30, int(duration_sec * 30))

        if motion_type == "zoom_out":
            # Start zoomed at 1.25 and smoothly zoom out
            zoom_expr = "if(lte(zoom,1.0),1.25,max(1.001,zoom-0.0015))"
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                f"zoompan=z='{zoom_expr}':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
            )
        elif motion_type == "pan_up":
            # Gentle vertical pan upward
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                f"zoompan=z=1.18:d={total_frames}:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{total_frames})':s=1080x1920:fps=30"
            )
        elif motion_type == "zoom_in_punch":
            # Snappy, slightly faster zoom in
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                f"zoompan=z='min(zoom+0.0022,1.30)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
            )
        else: # zoom_in
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                f"zoompan=z='min(zoom+0.0015,1.25)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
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
        if res.returncode == 0 and output_mp4_path.exists() and output_mp4_path.stat().st_size > 1000:
            return str(output_mp4_path)
        return None

    def create_multi_scene_video(self, image_paths, duration_sec, output_mp4_path):
        """
        Composes multiple scenes (3-4 images) into one cohesive 1080x1920 video
        with varied dynamic Ken Burns motions per scene.
        """
        output_mp4_path = Path(output_mp4_path)
        output_mp4_path.parent.mkdir(parents=True, exist_ok=True)

        if not image_paths:
            return None

        if len(image_paths) == 1:
            return self.create_motion_video(image_paths[0], duration_sec, output_mp4_path, motion_type="zoom_in")

        num_scenes = len(image_paths)
        base_dur = duration_sec / num_scenes
        durations = [base_dur] * (num_scenes - 1)
        durations.append(duration_sec - sum(durations))

        motion_styles = ["zoom_in_punch", "zoom_out", "pan_up", "zoom_in"]
        scene_files = []

        temp_dir = output_mp4_path.parent / "scenes"
        temp_dir.mkdir(exist_ok=True)

        for idx, (img_path, dur) in enumerate(zip(image_paths, durations)):
            motion = motion_styles[idx % len(motion_styles)]
            scene_mp4 = temp_dir / f"scene_clip_{idx+1:02d}.mp4"
            rendered = self.create_motion_video(img_path, dur, scene_mp4, motion_type=motion)
            if rendered:
                scene_files.append(scene_mp4)

        if not scene_files:
            return None

        if len(scene_files) == 1:
            return str(scene_files[0])

        # Concatenate scenes using concat demuxer
        concat_list = temp_dir / "concat_list.txt"
        lines = [f"file '{p.resolve()}'\n" for p in scene_files]
        concat_list.write_text("".join(lines))

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list),
            "-c", "copy",
            str(output_mp4_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and output_mp4_path.exists() and output_mp4_path.stat().st_size > 1000:
            return str(output_mp4_path)

        # Fallback to the first rendered scene if concat fails
        return str(scene_files[0])
