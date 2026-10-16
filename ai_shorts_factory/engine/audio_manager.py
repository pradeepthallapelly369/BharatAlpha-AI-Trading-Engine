"""
Audio Manager
Handles background music, volume ducking, and procedural ambient lo-fi tracks.
"""
import random
import subprocess
from pathlib import Path
from ..config import MUSIC_DIR, MUSIC_VOLUME_DB

class AudioManager:
    def __init__(self, music_dir=MUSIC_DIR):
        self.music_dir = Path(music_dir)
        self.music_dir.mkdir(parents=True, exist_ok=True)

    def prepare_background_music(self, target_duration, output_path):
        """
        Prepares a ducked background music track matching the target duration.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        music_files = list(self.music_dir.glob("*.mp3")) + list(self.music_dir.glob("*.wav"))

        if music_files:
            chosen = random.choice(music_files)
            cmd = [
                "ffmpeg", "-y",
                "-stream_loop", "-1",
                "-i", str(chosen),
                "-t", f"{target_duration:.2f}",
                "-af", f"volume={MUSIC_VOLUME_DB}dB,afade=t=out:st={max(0, target_duration - 1.5):.2f}:d=1.5",
                "-c:a", "aac",
                str(output_path)
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            return str(output_path)

        # Procedural fallback: gentle ambient lofi chord texture
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"sine=frequency=220:duration={target_duration:.2f}",
            "-af", "volume=0.015,lowpass=f=300",
            "-c:a", "aac",
            str(output_path)
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path)
