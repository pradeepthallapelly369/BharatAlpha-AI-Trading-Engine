"""
Video Compositor Engine
Assembles video background, voiceover, ducked music, and dynamic ASS subtitles into a production-ready MP4.
"""
import subprocess
from pathlib import Path

class VideoCompositor:
    def __init__(self):
        pass

    def render_short(
        self,
        background_video_path,
        voiceover_audio_path,
        subtitles_ass_path,
        bg_music_path,
        output_video_path,
        generate_thumbnail=True
    ):
        """
        Renders the final vertical video using FFmpeg.
        """
        output_video_path = Path(output_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)

        ass_str = str(subtitles_ass_path).replace(":", "\\:")

        filter_complex = (
            f"[0:v]ass='{ass_str}'[v_out];"
            f"[1:a][2:a]amix=inputs=2:duration=first:dropout_transition=2[a_out]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", str(background_video_path),
            "-i", str(voiceover_audio_path),
            "-i", str(bg_music_path),
            "-filter_complex", filter_complex,
            "-map", "[v_out]",
            "-map", "[a_out]",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(output_video_path)
        ]

        subprocess.run(cmd, capture_output=True, check=True)

        thumbnail_path = None
        if generate_thumbnail:
            thumbnail_path = output_video_path.with_suffix(".jpg")
            thumb_cmd = [
                "ffmpeg", "-y",
                "-ss", "00:00:01.500",
                "-i", str(output_video_path),
                "-vframes", "1",
                "-q:v", "2",
                str(thumbnail_path)
            ]
            try:
                subprocess.run(thumb_cmd, capture_output=True, check=True)
            except Exception:
                thumbnail_path = None

        return str(output_video_path), str(thumbnail_path) if thumbnail_path else None
