"""
Background Video Manager
Handles stock gameplay, aesthetic loops, random slicing, and procedural 9:16 generation.
"""
import random
import subprocess
from pathlib import Path
from ..config import BACKGROUNDS_DIR, VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS

class BackgroundManager:
    def __init__(self, backgrounds_dir=BACKGROUNDS_DIR):
        self.backgrounds_dir = Path(backgrounds_dir)
        self.backgrounds_dir.mkdir(parents=True, exist_ok=True)

    def get_or_create_background(self, target_duration, output_clip_path):
        output_clip_path = Path(output_clip_path)
        output_clip_path.parent.mkdir(parents=True, exist_ok=True)

        video_files = list(self.backgrounds_dir.glob("*.mp4")) + list(self.backgrounds_dir.glob("*.mkv"))

        if video_files:
            chosen = random.choice(video_files)
            duration = self._get_video_duration(chosen)
            if duration >= target_duration + 5:
                max_start = max(0, duration - target_duration - 2)
                start_offset = random.uniform(0, max_start)
                return self._slice_and_crop(chosen, start_offset, target_duration, output_clip_path)
            else:
                return self._loop_and_crop(chosen, target_duration, output_clip_path)

        return self._generate_procedural_background(target_duration, output_clip_path)

    def _get_video_duration(self, video_path):
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path)
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(res.stdout.strip())
        except Exception:
            return 30.0

    def _slice_and_crop(self, input_video, start_sec, duration_sec, output_path):
        vf_filter = (
            "scale=w='max(1080,ih*9/16)':h='max(1920,iw*16/9)',"
            "crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,"
            f"fps={VIDEO_FPS}"
        )
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{start_sec:.2f}",
            "-i", str(input_video),
            "-t", f"{duration_sec:.2f}",
            "-vf", vf_filter,
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path)

    def _loop_and_crop(self, input_video, duration_sec, output_path):
        vf_filter = (
            "scale=w='max(1080,ih*9/16)':h='max(1920,iw*16/9)',"
            "crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,"
            f"fps={VIDEO_FPS}"
        )
        cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", str(input_video),
            "-t", f"{duration_sec:.2f}",
            "-vf", vf_filter,
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path)

    def _generate_procedural_background(self, duration_sec, output_path):
        # Ultra-fast sleek dark aesthetic gradient with vignette
        vf_filter = "vignette=PI/4,drawbox=x=0:y=0:w=1080:h=1920:color=0x181825@0.8:t=fill"
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c=0x1e1e2e:s=1080x1920:d={duration_sec:.2f}:r={VIDEO_FPS}",
            "-vf", vf_filter,
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path)

    def download_preset_gameplay(self, url, filename="gameplay.mp4"):
        target = self.backgrounds_dir / filename
        cmd = [
            "yt-dlp",
            "-f", "bestvideo[ext=mp4]/best[ext=mp4]",
            "--max-downloads", "1",
            "-o", str(target),
            url
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return str(target)
