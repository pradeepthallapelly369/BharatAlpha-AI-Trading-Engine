# ⚡ AI Shorts Automation Engine (Crayo AI Alternative)
### Automated Faceless Video Generation & 60-Day Scaling Challenge

Generate 100% free, unlimited, high-retention short-form videos for **YouTube Shorts**, **TikTok**, and **Instagram Reels**.

---

## 🌟 Key Features

1. **Zero-Cost Voiceovers:** Powered by ultra-realistic Microsoft Edge Neural TTS (`en-US-ChristopherNeural`, `en-US-GuyNeural`, `en-US-JennyNeural`, etc.). No ElevenLabs or Crayo subscriptions needed.
2. **Dynamic Animated Captions (Hormozi / MrBeast Style):** Generates `.ass` subtitles with word-by-word karaoke highlight color changes (`Yellow`/`Cyan` on White, bold black outline).
3. **Multi-Niche Viral Script Engine:**
   - 🧠 Did You Know / Shocking Facts
   - 🕵️ Dark Psychology & Body Language
   - 💬 Reddit Confessions & Stories
   - ⚖️ "Would You Rather" Interactive Quizzes
   - 👻 Scary Mysteries & Unsolved Cases
   - 🏛️ Stoic Discipline & Mindset
4. **Automated Compositor:** Fast FFmpeg pipeline mixing vertical 9:16 background, voiceover, ducked background music, and animated subtitles.
5. **60-Day Challenge Command Center:** Built-in milestone tracker to log daily videos, views, subscribers, and track progress toward YouTube Partner Program (3M/10M views) and TikTok Creator Rewards.
6. **Web Dashboard:** Interactive web UI on `http://localhost:8099` to preview, play, download videos, and copy metadata with 1 click.

---

## 🚀 Quick Start Guide

### 1. View 60-Day Challenge Dashboard
```bash
python3 -m ai_shorts_factory.main status
```

### 2. Generate a Single Viral Short
```bash
python3 -m ai_shorts_factory.main create --niche did_you_know
```

### 3. Batch Generate Multiple Shorts (e.g. 10 Videos)
```bash
python3 -m ai_shorts_factory.main batch --count 10 --niche random
```

### 4. Log Daily Progress (Day 1 - 60)
```bash
python3 -m ai_shorts_factory.main log --day 1 --videos 10 --views 2500 --subs 15
```

### 5. Launch the Web Studio
```bash
python3 -m ai_shorts_factory.main web --port 8099
```

---

## 📂 Project Structure

```
ai_shorts_factory/
├── config.py                  # Global settings, voices, subtitle styling
├── main.py                    # Unified CLI command center
├── batch_runner.py            # Mass video batch generator
├── challenge_tracker.py       # 60-day roadmap and milestone tracker
├── download_backgrounds.py    # Downloads royalty-free gameplay packs
├── web_dashboard.py           # FastAPI + Modern dark dashboard
├── PLAYBOOK_60_DAY_CHALLENGE.md # Master monetization strategy
├── assets/
│   ├── backgrounds/           # Minecraft, GTA, Subway Surfers clips
│   ├── music/                 # Royalty-free background music
│   └── fonts/                 # Bold fonts (DejaVu / Montserrat)
├── engine/
│   ├── script_generator.py    # Viral hooks and pacing
│   ├── tts_engine.py          # Free Edge-TTS with timestamps
│   ├── subtitles_engine.py    # ASS dynamic karaoke subtitle generator
│   ├── background_manager.py  # Video slicing & procedural generator
│   ├── audio_manager.py       # Music ducking & ambient lo-fi
│   ├── video_compositor.py    # FFmpeg 9:16 master renderer
│   └── metadata_engine.py     # Titles, SEO tags & pinned comments
└── output/                    # Generated MP4 videos, metadata & thumbs
```
