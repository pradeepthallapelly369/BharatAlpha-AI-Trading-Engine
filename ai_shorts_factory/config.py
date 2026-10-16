"""
Configuration file for AI Shorts Automation Engine
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
IMAGES_DIR = ASSETS_DIR / "images"
MUSIC_DIR = ASSETS_DIR / "music"
FONTS_DIR = ASSETS_DIR / "fonts"
OUTPUT_DIR = BASE_DIR / "output"
DATA_DIR = BASE_DIR / "data"

for path in [BACKGROUNDS_DIR, IMAGES_DIR, MUSIC_DIR, FONTS_DIR, OUTPUT_DIR, DATA_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# Video Specs (9:16 Vertical HD)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
TARGET_DURATION_MIN = 25
TARGET_DURATION_MAX = 45

# Voice Options
VOICE_PRESETS = {
    "ana": "en-US-AnaNeural",                  # Cute Cartoon / Kid Voice
    "jenny": "en-US-JennyNeural",              # Cheerful Friendly Teacher
    "christopher": "en-US-ChristopherNeural",  # Storytelling Male
    "guy": "en-US-GuyNeural",                  # Deep Documentarian
    "emma": "en-US-EmmaNeural",                # Friendly Conversational
}
DEFAULT_VOICE = "en-US-AnaNeural"
TTS_RATE = "+5%"

# Subtitle Styling (Kid-Friendly / Punchy)
SUBTITLE_STYLE = {
    "font_name": "DejaVu Sans",
    "font_size": 84,
    "primary_color": "&H00FFFFFF",      # White text
    "highlight_color": "&H0000FFFF",    # Bright Golden Yellow
    "outline_color": "&H00000000",      # Deep Black outline
    "back_color": "&H80000000",
    "outline_width": 10,
    "shadow_depth": 5,
    "margin_v": 780,
    "words_per_card": 3,
}

# Supported Niches
SUPPORTED_NICHES = [
    "kids_animals",
    "kids_dinos",
    "kids_space",
    "kids_ocean",
    "kids_space_ocean",
    "kids_stories",
    "day2_pack",
    "daily_15_pack",
    "kids_riddles",
    "kids_pack",
    "did_you_know",
    "reddit_stories",
    "dark_psychology",
    "would_you_rather",
    "scary_mysteries",
    "stoic_discipline",
]

MUSIC_VOLUME_DB = -20
