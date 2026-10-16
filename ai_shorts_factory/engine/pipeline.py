"""
Master Pipeline
Orchestrates Script -> Image Fetching -> Motion Video -> TTS -> Subtitles -> Render -> Metadata
"""
import time
import json
from pathlib import Path

from ..config import (
    DEFAULT_VOICE,
    OUTPUT_DIR,
    SUPPORTED_NICHES
)
from .script_generator import ScriptGenerator
from .tts_engine import TTSEngine
from .subtitles_engine import SubtitleEngine
from .background_manager import BackgroundManager
from .image_fetcher import ImageFetcher
from .audio_manager import AudioManager
from .video_compositor import VideoCompositor
from .metadata_engine import MetadataEngine

class ShortsPipeline:
    def __init__(self, voice=None, use_ai=False):
        self.script_gen = ScriptGenerator(use_ai=use_ai)
        self.custom_voice = voice
        self.subtitles = SubtitleEngine()
        self.bg_mgr = BackgroundManager()
        self.img_fetcher = ImageFetcher()
        self.audio_mgr = AudioManager()
        self.compositor = VideoCompositor()
        self.metadata_gen = MetadataEngine()

    def generate(self, niche="kids_animals", custom_topic=None, output_folder=None):
        start_time = time.time()
        timestamp = int(start_time)
        
        if output_folder is None:
            folder_name = f"short_{niche}_{timestamp}"
            dest_dir = OUTPUT_DIR / folder_name
        else:
            dest_dir = Path(output_folder)
        
        dest_dir.mkdir(parents=True, exist_ok=True)
        work_dir = dest_dir / "temp"
        work_dir.mkdir(exist_ok=True)

        print(f"[*] Step 1/6: Generating script for niche '{niche}'...")
        script_info = self.script_gen.generate_script(niche=niche, custom_topic=custom_topic)

        # Voice selection (Kids niches get cute Ana voice by default)
        voice = self.custom_voice
        if not voice:
            if niche.startswith("kids"):
                voice = "en-US-AnaNeural"
            else:
                voice = "en-US-ChristopherNeural"

        print(f"[*] Step 2/6: Synthesizing voiceover ({voice}) & capturing word timings...")
        tts = TTSEngine(voice=voice)
        voice_path = work_dir / "voiceover.mp3"
        _, boundaries, duration = tts.generate_voiceover(script_info["full_text"], voice_path)
        print(f"    Audio duration: {duration:.2f}s ({len(boundaries)} sentences)")

        print("[*] Step 3/6: Creating dynamic ASS animated subtitles...")
        ass_path = work_dir / "subtitles.ass"
        self.subtitles.generate_ass_subtitles(boundaries, ass_path)

        print("[*] Step 4/6: Preparing visual background (Image or Video)...")
        bg_clip_path = work_dir / "background_clip.mp4"
        image_topic = script_info.get("image_topic")
        motion_created = False

        if image_topic:
            print(f"    Searching & downloading HD image for: '{image_topic}'...")
            img_file = work_dir / f"{image_topic.lower().replace(' ', '_')}.jpg"
            downloaded = self.img_fetcher.fetch_image_for_topic(image_topic, img_file)
            if downloaded:
                print(f"    Applying Ken Burns smooth zoom motion to {img_file.name}...")
                motion_video = self.img_fetcher.create_motion_video(img_file, duration, bg_clip_path)
                if motion_video:
                    motion_created = True

        if not motion_created:
            # Fallback to background loop
            print("    Using video background loop...")
            self.bg_mgr.get_or_create_background(duration, bg_clip_path)

        print("[*] Step 5/6: Preparing ducked background music...")
        bg_music_path = work_dir / "bg_music.aac"
        self.audio_mgr.prepare_background_music(duration, bg_music_path)

        print("[*] Step 6/6: Compositing final video with FFmpeg...")
        final_video_path = dest_dir / "short_video.mp4"
        video_out, thumb_out = self.compositor.render_short(
            background_video_path=bg_clip_path,
            voiceover_audio_path=voice_path,
            subtitles_ass_path=ass_path,
            bg_music_path=bg_music_path,
            output_video_path=final_video_path,
            generate_thumbnail=True
        )

        metadata = self.metadata_gen.generate_metadata(script_info)
        metadata["duration_seconds"] = round(duration, 2)
        metadata["generated_at"] = timestamp
        metadata["video_path"] = str(video_out)
        metadata["thumbnail_path"] = str(thumb_out) if thumb_out else None
        metadata["script"] = script_info
        metadata["voice_used"] = voice

        meta_file = dest_dir / "metadata.json"
        meta_file.write_text(json.dumps(metadata, indent=2))

        elapsed = time.time() - start_time
        print(f"[+] Successfully generated short in {elapsed:.2f}s!")
        print(f"    Video: {video_out}")
        print(f"    Title: {metadata['title']}")
        return metadata
