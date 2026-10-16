"""
Configuration file for AI Shorts Automation Engine
"""
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
MUSIC_DIR = ASSETS_DIR / "music"
FONTS_DIR = ASSETS_DIR / "fonts"
OUTPUT_DIR = BASE_DIR / "output"
DATA_DIR = BASE_DIR / "data"

for path in [BACKGROUNDS_DIR, MUSIC_DIR, FONTS_DIR, OUTPUT_DIR, DATA_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# Video Specs (9:16 Vertical HD)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
TARGET_DURATION_MIN = 25  # seconds
TARGET_DURATION_MAX = 45  # seconds

# Voice Options (Edge-TTS models - 100% Free & Fast)
VOICE_PRESETS = {
    "christopher": "en-US-ChristopherNeural",  # High energy, storytelling
    "guy": "en-US-GuyNeural",                  # Deep, authoritative
    "jenny": "en-US-JennyNeural",              # Clear, engaging female
    "aria": "en-US-AriaNeural",                # Polished female
    "ryan": "en-GB-RyanNeural",                # British documentary style
}
DEFAULT_VOICE = "en-US-ChristopherNeural"
TTS_RATE = "+8%"  # Slightly faster for high-retention shorts

# Subtitle Styling (ASS format - Hormozi / MrBeast Style)
SUBTITLE_STYLE = {
    "font_name": "DejaVu Sans",
    "font_size": 82,
    "primary_color": "&H00FFFFFF",      # White (ASS format: &HAABBGGRR)
    "highlight_color": "&H0000FFFF",    # Bright Yellow highlight on active word
    "outline_color": "&H00000000",      # Deep Black outline
    "back_color": "&H80000000",         # Semi-transparent shadow
    "outline_width": 9,
    "shadow_depth": 5,
    "margin_v": 780,                    # Vertical position (centered above bottom UI)
    "words_per_card": 3,                # Max words per screen for fast rhythm
}

# Niches
SUPPORTED_NICHES = [
    "did_you_know",
    "reddit_stories",
    "dark_psychology",
    "would_you_rather",
    "scary_mysteries",
    "stoic_discipline",
]

# Background Music Ducking
MUSIC_VOLUME_DB = -20  # Ducking relative to voice
