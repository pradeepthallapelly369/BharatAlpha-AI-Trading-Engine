# Drone Show — Portrait-to-Light-Show Renderer

Turns a portrait photo into an animated night-sky drone light show:
the swarm launches, spirals into a vortex and glowing sphere, then
morphs into your portrait over a city skyline — with fireworks,
twinkling stars, and camera sway.

## Usage

```bash
python drone_show.py                    # live playback; uses the photo next to the script
python drone_show.py --photo me.jpg     # pick a specific portrait
python drone_show.py --export show.mp4  # render a 1080x1920 video instead of playing live
python drone_show.py --help             # all options
```

Controls (live window): `SPACE` pause · `R` restart · `F` fullscreen ·
`S` screenshot · `ESC` quit.

## Requirements

- Python 3.10+
- `opencv-python`, `numpy`

Generated media (photos, videos, screenshots) is intentionally not
committed — see the repo-root `.gitignore` (`exports/drone_show/`).
