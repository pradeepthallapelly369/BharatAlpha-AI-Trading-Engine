#!/usr/bin/env python3
"""
DRONE SHOW - turn your photo into a night-sky drone light show.

   swarm launches -> vortex -> glowing sphere -> morphs into YOUR PORTRAIT
   (with fireworks, twinkling stars, a city skyline and a camera sway)

Usage
-----
   python drone_show.py                   # plays live; uses the photo in this folder
   python drone_show.py --photo me.jpg    # pick a specific photo
   python drone_show.py --export show.mp4 # render a video file (1080x1920) instead
   python drone_show.py --help            # all options

Controls (live window): SPACE pause | R restart | F fullscreen | S screenshot | ESC quit
"""

from __future__ import annotations

import argparse
import glob
import math
import os
import subprocess
import sys
import tempfile
import time
import wave
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


@dataclass
class DroneShowData:
    width: int
    height: int
    duration: float
    fps: int
    n_drones: int
    start_pos: np.ndarray        # (N, 3)
    vortex_params: np.ndarray    # (N, 4) angle0, radius, y_frac, speed
    sphere_pos: np.ndarray       # (N, 3)
    portrait_pos: np.ndarray     # (N, 3)
    portrait_col: np.ndarray     # (N, 3) float32 BGR in [0, 1]
    swarm_col: np.ndarray        # (N, 3) float32 BGR in [0, 1]
    sphere_col: np.ndarray       # (N, 3) float32 BGR in [0, 1]
    drone_luma: np.ndarray       # (N,) float32 in [0, 1]
    sky_base: np.ndarray         # (H, W, 3) float32 BGR
    stars_xy: np.ndarray         # (S, 2) int
    stars_props: np.ndarray      # (S, 3) base_bright, freq, phase
    stars_col: np.ndarray        # (S, 3) float32 BGR
    fireworks: list[dict]


def smoothstep(edge0: float, edge1: float, x: float | np.ndarray) -> float | np.ndarray:
    t = np.clip((x - edge0) / max(edge1 - edge0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(edge0: float, edge1: float, x: float | np.ndarray) -> float | np.ndarray:
    t = np.clip((x - edge0) / max(edge1 - edge0, 1e-6), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def find_default_photo(script_dir: str) -> Optional[str]:
    candidates: list[str] = []
    for ext in IMAGE_EXTS:
        candidates.extend(glob.glob(os.path.join(script_dir, f"*{ext}")))
        candidates.extend(glob.glob(os.path.join(script_dir, f"*{ext.upper()}")))
    candidates = sorted(set(candidates))
    return candidates[0] if candidates else None


def detect_face_anchor(img_bgr: np.ndarray) -> tuple[float, float, float, float, int, int, int, int]:
    """Locate the primary face skin region in the upper-middle portrait."""
    h, w = img_bgr.shape[:2]
    ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
    skin = (
        (ycrcb[:, :, 1] >= 135)
        & (ycrcb[:, :, 1] <= 174)
        & (ycrcb[:, :, 2] >= 78)
        & (ycrcb[:, :, 2] <= 128)
    ).astype(np.uint8) * 255

    skin[int(h * 0.50) :, :] = 0
    skin[: int(h * 0.07), :] = 0
    skin[:, : int(w * 0.16)] = 0
    skin[:, int(w * 0.84) :] = 0
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

    n_lbl, _, stats, centroids = cv2.connectedComponentsWithStats(skin)
    if n_lbl > 1:
        best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        bx, by, bw, bh, area = [int(v) for v in stats[best]]
        if area > (h * w) * 0.015:
            cx, cy = float(centroids[best][0]), float(centroids[best][1])
            return cx, cy, max(bw * 0.55, w * 0.11), max(bh * 0.58, h * 0.12), bx, by, bw, bh

    # Fallback centered bust assumption
    cx, cy = w * 0.5, h * 0.30
    fx_rad, fy_rad = w * 0.18, h * 0.20
    return cx, cy, fx_rad, fy_rad, int(cx - fx_rad), int(cy - fy_rad), int(fx_rad * 2), int(fy_rad * 2)


def segment_portrait(img_bgr: np.ndarray, remove_bg: bool = True) -> tuple[np.ndarray, tuple[float, float, float, float]]:
    """Segment the portrait bust cleanly from its background and apply a soft bust vignette."""
    h, w = img_bgr.shape[:2]
    cx, cy, fx_rad, fy_rad, bx, by, bw, bh = detect_face_anchor(img_bgr)
    xx, yy = np.meshgrid(np.arange(w), np.arange(h))

    if not remove_bg:
        alpha = np.ones((h, w), dtype=np.float32)
        return alpha, (cx, cy, fx_rad, fy_rad)

    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    L, A, B = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    H, S, _ = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    mask = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    crown_top = by - bh * 0.30
    head_outer = (((xx - cx) / (fx_rad * 1.95)) ** 2 + ((yy - (cy - fy_rad * 0.10)) / (fy_rad * 1.45)) ** 2) <= 1.0
    mask[(yy < crown_top) & ~head_outer] = cv2.GC_BGD
    mask[yy < max(0, int(by - bh * 0.38))] = cv2.GC_BGD
    mask[:, : int(w * 0.06)] = cv2.GC_BGD
    mask[:, int(w * 0.94) :] = cv2.GC_BGD

    green_or_yellow_leaf = ((H >= 18) & (H <= 76) & (S >= 25)) | ((B > 134) & (L > 85) & (yy < int(cy + fy_rad * 0.8)))
    bright_wall = (yy < int(h * 0.65)) & (L > 170) & (S < 40)
    in_face_or_neck = (((xx - cx) / (fx_rad * 0.95)) ** 2 + ((yy - cy) / (fy_rad * 1.1)) ** 2) <= 1.0
    in_lower_torso = (yy >= int(cy + fy_rad * 1.4)) & (np.abs(xx - cx) <= fx_rad * 1.45)
    mask[(green_or_yellow_leaf | bright_wall) & ~in_face_or_neck & ~in_lower_torso] = cv2.GC_BGD

    outside_bust = (((xx - cx) / (fx_rad * 2.55)) ** 2 + ((yy - (cy + fy_rad * 3.5)) / (fy_rad * 3.1)) ** 2) > 1.0
    mask[outside_bust & (yy > int(cy + fy_rad * 1.2))] = cv2.GC_BGD

    hair_dark = (L < 85) & (B <= 134) & (A >= 122)
    mask[head_outer & hair_dark & ~green_or_yellow_leaf & ~bright_wall] = cv2.GC_PR_FGD

    face_core = (((xx - cx) / (fx_rad * 0.72)) ** 2 + ((yy - cy) / (fy_rad * 0.78)) ** 2) <= 1.0
    neck_core = (yy >= int(cy + fy_rad * 0.5)) & (yy <= int(cy + fy_rad * 1.65)) & (np.abs(xx - cx) <= fx_rad * 0.52)
    crown_core = (
        (yy >= max(0, int(by - bh * 0.24)))
        & (yy <= int(by + bh * 0.02))
        & (np.abs(xx - cx) <= fx_rad * 0.62)
        & (L < 78)
        & (B <= 132)
    )
    mask[face_core | neck_core | crown_core] = cv2.GC_FGD

    torso_prob = (yy >= int(cy + fy_rad * 1.25)) & ~outside_bust & ~green_or_yellow_leaf & ~bright_wall
    mask[torso_prob] = cv2.GC_PR_FGD
    torso_core = (yy >= int(cy + fy_rad * 1.65)) & (yy <= int(h * 0.82)) & (np.abs(xx - cx) <= fx_rad * 1.55)
    mask[torso_core] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(img_bgr, mask, None, bgd_model, fgd_model, 8, cv2.GC_INIT_WITH_MASK)

    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n_l, l_m, s_m, _ = cv2.connectedComponentsWithStats(fg)
    if n_l > 1:
        best_fg = 1 + int(np.argmax(s_m[1:, cv2.CC_STAT_AREA]))
        fg = np.where(l_m == best_fg, 255, 0).astype(np.uint8)

    # Fill small interior holes (e.g. dark patterns inside garments)
    inv = 255 - fg
    n_i, l_i, s_i, _ = cv2.connectedComponentsWithStats(inv)
    for idx in range(1, n_i):
        if s_i[idx, cv2.CC_STAT_AREA] < 2200:
            fg[l_i == idx] = 255

    alpha = cv2.GaussianBlur(fg.astype(np.float32) / 255.0, (5, 5), 1.2)

    # Elliptical head-and-shoulders bust fade matching night-sky drone framing
    bust_cx, bust_cy = cx, cy + fy_rad * 0.90
    bust_rx, bust_ry = fx_rad * 2.15, fy_rad * 1.95
    r_ell = np.sqrt(((xx - bust_cx) / bust_rx) ** 2 + ((yy - bust_cy) / bust_ry) ** 2)
    bust_fade = np.clip(1.0 - np.maximum(0.0, r_ell - 0.65) / 0.35, 0.0, 1.0) ** 1.15
    bust_fade = np.where(yy < cy + fy_rad * 1.15, 1.0, bust_fade)
    alpha = alpha * bust_fade
    return alpha, (cx, cy, fx_rad, fy_rad)


def sample_portrait_drones(
    img_bgr: np.ndarray,
    alpha: np.ndarray,
    face_info: tuple[float, float, float, float],
    target_drones: int,
    width: int,
    height: int,
    color_mode: str,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate 3D drone target coordinates and glowing LED colors from the portrait."""
    h, w = img_bgr.shape[:2]
    cx, cy, fx_rad, fy_rad = face_info

    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    smooth = cv2.bilateralFilter((gray * 255).astype(np.uint8), 7, 32, 32).astype(np.float32) / 255.0
    detail = gray - cv2.GaussianBlur(gray, (0, 0), 2.5)
    luma = np.clip(smooth * 1.04 + detail * 0.78, 0.0, 1.0)

    fg_vals = luma[alpha > 0.5]
    if fg_vals.size > 50:
        lo, hi = float(np.percentile(fg_vals, 5)), float(np.percentile(fg_vals, 97))
        luma = np.clip((luma - lo) / max(hi - lo, 0.25), 0.0, 1.0)

    gx = cv2.Sobel(luma, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(luma, cv2.CV_32F, 0, 1, ksize=3)
    edge = np.clip(np.sqrt(gx * gx + gy * gy) * 0.38, 0.0, 1.0)

    ys_nz, xs_nz = np.where(alpha > 0.06)
    py0, py1 = int(ys_nz.min()), int(ys_nz.max()) + 1
    px0, px1 = int(xs_nz.min()), int(xs_nz.max()) + 1
    pw, ph = px1 - px0, py1 - py0

    # Priority weight: slightly favor crisp facial/head fidelity over lower garment
    xx_img, yy_img = np.meshgrid(np.arange(w), np.arange(h))
    face_boost = np.where(
        (((xx_img - cx) / (fx_rad * 1.35)) ** 2 + ((yy_img - cy) / (fy_rad * 1.45)) ** 2) <= 1.0,
        1.18,
        0.90,
    )
    prob_map = alpha * np.clip(0.08 + 0.94 * (luma ** 0.78) + 0.22 * edge, 0.0, 1.0) * face_boost

    # Solve grid step to land close to target_drones without clumping
    eff_area = float(prob_map[py0:py1, px0:px1].sum())
    step = max(1.05, math.sqrt(max(eff_area, 100.0) / max(target_drones, 500)))

    gy_pts = np.arange(py0 + 0.5, py1 - 0.5, step)
    gx_pts = np.arange(px0 + 0.5, px1 - 0.5, step)
    gxx, gyy = np.meshgrid(gx_pts, gy_pts)
    gxx = gxx.ravel() + rng.uniform(-0.30 * step, 0.30 * step, gxx.size)
    gyy = gyy.ravel() + rng.uniform(-0.30 * step, 0.30 * step, gyy.size)
    iy = np.clip(np.round(gyy).astype(int), 0, h - 1)
    ix = np.clip(np.round(gxx).astype(int), 0, w - 1)

    p_keep = np.clip(prob_map[iy, ix], 0.0, 1.0)
    keep = rng.random(gxx.size) < p_keep
    sx, sy = gxx[keep], gyy[keep]
    siy, six = iy[keep], ix[keep]

    # Trim or top-up slightly to hit target_drones cleanly if desired
    if len(sx) > int(target_drones * 1.15):
        sel = rng.choice(len(sx), size=int(target_drones * 1.08), replace=False)
        sx, sy, siy, six = sx[sel], sy[sel], siy[sel], six[sel]

    scale = min((width * 0.74) / pw, (height * 0.48) / ph)
    ox = -((px0 + px1) * 0.5) * scale
    oy = -((py0 + py1) * 0.5) * scale

    px_3d = sx * scale + ox
    py_3d = sy * scale + oy

    # Give subtle volumetric 3D relief depth for camera sway parallax
    slum = np.clip(luma[siy, six] * 0.85 + 0.22, 0.16, 1.0)
    dist_face = np.sqrt(((six - cx) / max(fx_rad * 2.2, 1.0)) ** 2 + ((siy - cy) / max(fy_rad * 2.4, 1.0)) ** 2)
    pz_3d = -(slum * 48.0 + np.clip(1.0 - dist_face, 0.0, 1.0) * 55.0 - 40.0) + rng.normal(0.0, 4.0, len(sx))

    portrait_pos = np.stack([px_3d, py_3d, pz_3d], axis=1).astype(np.float32)

    vb = img_bgr[siy, six].astype(np.float32) / 255.0
    if color_mode == "reel":
        # Luminous lavender-pink-silver-white drone LEDs matching the reel
        col = np.stack(
            [
                0.86 + 0.14 * slum,  # B
                0.68 + 0.28 * slum,  # G
                0.85 + 0.15 * slum,  # R
            ],
            axis=1,
        ) * (0.36 + 0.64 * (slum[:, None] ** 0.85))
    elif color_mode == "natural":
        hsv_px = cv2.cvtColor((vb[None, :, :] * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv_px[0, :, 1] = np.clip(hsv_px[0, :, 1] * 1.25, 0, 255)
        hsv_px[0, :, 2] = np.clip(hsv_px[0, :, 2] * 1.25 + 65, 0, 255)
        boost_bgr = cv2.cvtColor(hsv_px.astype(np.uint8), cv2.COLOR_HSV2BGR)[0].astype(np.float32) / 255.0
        col = boost_bgr * (0.42 + 0.58 * (slum[:, None] ** 0.85))
    else:  # "tinted": subtle true-color teal & warm skin hint inside luminous LEDs
        hsv_px = cv2.cvtColor((vb[None, :, :] * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv_px[0, :, 1] = np.clip(hsv_px[0, :, 1] * 1.20, 0, 255)
        hsv_px[0, :, 2] = np.clip(hsv_px[0, :, 2] * 1.22 + 65, 0, 255)
        boost_bgr = cv2.cvtColor(hsv_px.astype(np.uint8), cv2.COLOR_HSV2BGR)[0].astype(np.float32) / 255.0
        led_tint = np.stack([0.88 + 0.12 * slum, 0.74 + 0.22 * slum, 0.88 + 0.12 * slum], axis=1)
        col = (0.36 * boost_bgr + 0.64 * led_tint) * (0.38 + 0.62 * (slum[:, None] ** 0.85))

    return portrait_pos, col.astype(np.float32), slum.astype(np.float32)


def build_sky_backdrop(width: int, height: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build deep night sky gradient, distant city skyline silhouette with lit windows, and twinkling stars."""
    sky = np.zeros((height, width, 3), dtype=np.float32)
    y_norm = np.linspace(0.0, 1.0, height)[:, None, None]
    top_col = np.array([0.032, 0.014, 0.008], dtype=np.float32)       # deep midnight BGR
    mid_col = np.array([0.075, 0.032, 0.018], dtype=np.float32)       # deep navy-indigo
    hor_col = np.array([0.145, 0.068, 0.042], dtype=np.float32)       # soft horizon haze

    grad = np.where(
        y_norm < 0.72,
        top_col * (1.0 - y_norm / 0.72) + mid_col * (y_norm / 0.72),
        mid_col * (1.0 - (y_norm - 0.72) / 0.28) + hor_col * ((y_norm - 0.72) / 0.28),
    ).astype(np.float32)
    sky = np.broadcast_to(grad, (height, width, 3)).copy()

    # Procedural city skyline at bottom ~9.5% of frame
    horizon_y = int(height * 0.905)
    x = 0
    buildings: list[tuple[int, int, int]] = []
    while x < width:
        bw = int(rng.integers(24, 62))
        bh = int(rng.integers(int(height * 0.025), int(height * 0.095)))
        if rng.random() < 0.14:
            bh = int(bh * 1.35)
        buildings.append((x, min(width, x + bw), height - bh))
        x += bw - int(rng.integers(0, 6))

    for bx0, bx1, by0 in buildings:
        sky[by0:height, bx0:bx1] = np.array([0.024, 0.014, 0.010], dtype=np.float32)
        # Subtle building rim
        sky[by0 : by0 + 2, bx0:bx1] = np.array([0.065, 0.038, 0.028], dtype=np.float32)
        # Lit apartment/office window specks
        for wy in range(by0 + 8, height - 10, int(rng.integers(9, 14))):
            for wx in range(bx0 + 5, bx1 - 6, int(rng.integers(7, 12))):
                if rng.random() < 0.28:
                    warm = rng.random() < 0.75
                    wcol = np.array([0.35, 0.72, 0.95] if warm else [0.95, 0.80, 0.45], dtype=np.float32)
                    wcol *= float(rng.uniform(0.35, 0.95))
                    sky[wy : wy + 3, wx : wx + 2] = np.clip(sky[wy : wy + 3, wx : wx + 2] + wcol, 0.0, 1.0)

    # Subtle horizon mist band above skyline
    mist_band = np.exp(-((np.arange(height)[:, None, None] - horizon_y) / (height * 0.045)) ** 2).astype(np.float32)
    sky = np.clip(sky + mist_band * np.array([0.045, 0.022, 0.018], dtype=np.float32), 0.0, 1.0)

    # Stars in upper 84% of sky
    n_stars = 210
    sx = rng.integers(8, width - 8, size=n_stars)
    sy = rng.integers(8, int(height * 0.84), size=n_stars)
    stars_xy = np.stack([sx, sy], axis=1)
    stars_props = np.stack(
        [
            rng.uniform(0.25, 0.95, size=n_stars),
            rng.uniform(1.4, 4.5, size=n_stars),
            rng.uniform(0.0, 2.0 * math.pi, size=n_stars),
        ],
        axis=1,
    ).astype(np.float32)

    palette = np.array(
        [
            [1.00, 0.95, 0.92],
            [0.98, 0.88, 0.80],
            [0.82, 0.92, 1.00],
            [0.95, 0.82, 0.98],
        ],
        dtype=np.float32,
    )
    stars_col = palette[rng.integers(0, len(palette), size=n_stars)]
    return sky, stars_xy, stars_props, stars_col


def generate_fireworks(width: int, height: int, duration: float, rng: np.random.Generator) -> list[dict]:
    """Create celebratory ring and starburst fireworks across sphere and portrait phases."""
    # BGR colors matching reel bursts (coral-pink, emerald-cyan, warm gold, violet-rose)
    colors = [
        np.array([0.55, 0.98, 0.45], dtype=np.float32),  # emerald green (seen in reel)
        np.array([0.55, 0.65, 1.00], dtype=np.float32),  # coral-rose (seen in reel)
        np.array([0.45, 0.86, 1.00], dtype=np.float32),  # warm gold
        np.array([0.98, 0.72, 0.95], dtype=np.float32),  # lavender-magenta
        np.array([1.00, 0.86, 0.48], dtype=np.float32),  # sky cyan
    ]

    # Fireworks timed so lush bursts accompany both sphere and portrait showcase
    specs = [
        (5.5, 0.17, 0.23, True),
        (6.6, 0.83, 0.21, False),
        (7.7, 0.18, 0.33, True),
        (9.3, 0.82, 0.27, True),
        (10.8, 0.16, 0.22, True),
        (11.9, 0.84, 0.22, False),
        (13.1, 0.17, 0.28, True),
        (13.6, 0.83, 0.24, True),
        (14.5, 0.20, 0.18, False),
    ]
    fireworks: list[dict] = []
    for idx, (burst_t, x_frac, y_frac, ring_style) in enumerate(specs):
        if burst_t >= duration - 0.3:
            continue
        bx = x_frac * width + float(rng.uniform(-25, 25))
        by = y_frac * height + float(rng.uniform(-25, 25))
        launch_t = max(0.2, burst_t - 0.75)
        n_sparks = 42 if ring_style else 56
        angles = np.linspace(0, 2.0 * math.pi, n_sparks, endpoint=False) + rng.uniform(-0.05, 0.05, n_sparks)
        speeds = rng.uniform(85.0, 105.0, n_sparks) if ring_style else rng.uniform(35.0, 125.0, n_sparks)
        col = colors[idx % len(colors)]
        fireworks.append(
            {
                "launch_t": launch_t,
                "burst_t": burst_t,
                "life": 1.65,
                "start_xy": np.array([bx + float(rng.uniform(-35, 35)), height * 0.91], dtype=np.float32),
                "burst_xy": np.array([bx, by], dtype=np.float32),
                "angles": angles.astype(np.float32),
                "speeds": speeds.astype(np.float32),
                "color": col,
                "ring": ring_style,
            }
        )
    return fireworks


def prepare_drone_show(
    photo_path: str,
    width: int,
    height: int,
    duration: float,
    fps: int,
    n_drones: int,
    remove_bg: bool,
    color_mode: str,
    seed: int,
) -> DroneShowData:
    img_bgr = cv2.imread(photo_path)
    if img_bgr is None:
        raise FileNotFoundError(f"Could not read image: {photo_path}")

    rng = np.random.default_rng(seed)
    alpha, face_info = segment_portrait(img_bgr, remove_bg=remove_bg)
    portrait_pos, portrait_col, drone_luma = sample_portrait_drones(
        img_bgr, alpha, face_info, n_drones, width, height, color_mode, rng
    )
    actual_n = len(portrait_pos)

    # 1. Start positions along ground / city horizon
    launch_x = rng.normal(0.0, width * 0.14, size=actual_n)
    launch_y = height * 0.45 + rng.uniform(-25.0, 45.0, size=actual_n)
    launch_z = rng.normal(0.0, 110.0, size=actual_n)
    start_pos = np.stack([launch_x, launch_y, launch_z], axis=1).astype(np.float32)

    # 2. Vortex parameters
    vortex_params = np.stack(
        [
            rng.uniform(0.0, 2.0 * math.pi, size=actual_n),
            rng.uniform(35.0, width * 0.25, size=actual_n),
            rng.uniform(-height * 0.18, height * 0.18, size=actual_n),
            rng.uniform(2.6, 4.4, size=actual_n),
        ],
        axis=1,
    ).astype(np.float32)

    # 3. Fibonacci 3D glowing sphere
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    idx = np.arange(actual_n, dtype=np.float32)
    sy = 1.0 - (idx / max(actual_n - 1, 1)) * 2.0
    rad = np.sqrt(np.maximum(0.0, 1.0 - sy * sy))
    theta = golden_angle * idx
    sphere_r = min(width, height) * 0.23
    sphere_pos = np.stack([np.cos(theta) * rad, sy, np.sin(theta) * rad], axis=1).astype(np.float32) * sphere_r
    # Shuffle sphere assignment so morph trails cross naturally across the sky
    perm = rng.permutation(actual_n)
    sphere_pos = sphere_pos[perm]

    # Swarm & sphere LED palettes (cool electric blue-violet -> glowing lavender-pink sphere)
    hue_mix = rng.uniform(0.0, 1.0, size=(actual_n, 1)).astype(np.float32)
    swarm_col = (
        np.array([0.98, 0.78, 0.62], dtype=np.float32) * (1.0 - hue_mix)
        + np.array([0.98, 0.85, 0.96], dtype=np.float32) * hue_mix
    )
    sphere_col = (
        np.array([0.92, 0.72, 0.88], dtype=np.float32) * (1.0 - hue_mix * 0.5)
        + np.array([0.99, 0.90, 0.99], dtype=np.float32) * (hue_mix * 0.5)
    )

    sky_base, stars_xy, stars_props, stars_col = build_sky_backdrop(width, height, rng)
    fireworks = generate_fireworks(width, height, duration, rng)

    return DroneShowData(
        width=width,
        height=height,
        duration=duration,
        fps=fps,
        n_drones=actual_n,
        start_pos=start_pos,
        vortex_params=vortex_params,
        sphere_pos=sphere_pos,
        portrait_pos=portrait_pos,
        portrait_col=portrait_col,
        swarm_col=swarm_col,
        sphere_col=sphere_col,
        drone_luma=drone_luma,
        sky_base=sky_base,
        stars_xy=stars_xy,
        stars_props=stars_props,
        stars_col=stars_col,
        fireworks=fireworks,
    )


def compute_drone_state(data: DroneShowData, t: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute 3D drone positions, BGR colors, and intensities at time t."""
    d = data.duration
    # Normalized phase boundaries scaled proportionally with duration
    t_launch_end = d * 0.18   # ~2.9s
    t_vortex_end = d * 0.36   # ~5.8s
    t_sphere_end = d * 0.54   # ~8.6s
    t_morph_end = d * 0.72    # ~11.5s

    # Swirling 3D cosmic spiral vortex with organic ellipsoidal taper
    a0 = data.vortex_params[:, 0]
    r0 = data.vortex_params[:, 1]
    yv = data.vortex_params[:, 2]
    spd = data.vortex_params[:, 3]
    y_norm = yv / max(data.height * 0.18, 1.0)
    envelope = np.sqrt(np.maximum(0.08, 1.0 - 0.72 * (y_norm ** 2)))
    ang = a0 + spd * t + yv * 0.016
    vx = np.cos(ang) * r0 * envelope * 1.15
    vz = np.sin(ang) * r0 * envelope * 1.15
    vy = yv * 1.08 + np.sin(ang * 2.0 + t * 1.8) * 18.0
    vortex_pos = np.stack([vx, vy, vz], axis=1)

    # Rotating glowing sphere
    rot_s = (t - t_vortex_end) * 0.65
    cs, sn = math.cos(rot_s), math.sin(rot_s)
    sx = data.sphere_pos[:, 0] * cs - data.sphere_pos[:, 2] * sn
    sz = data.sphere_pos[:, 0] * sn + data.sphere_pos[:, 2] * cs
    sy = data.sphere_pos[:, 1]
    sphere_rot = np.stack([sx, sy, sz], axis=1)

    # Phase blending
    if t < t_launch_end:
        # Staggered vertical launch plumes rising into vortex
        stagger = np.clip((a0 / (2.0 * math.pi)) * 0.38, 0.0, 0.38)
        u = smootherstep(0.0, 1.0, (t / max(t_launch_end, 1e-4) - stagger) / (1.0 - stagger + 0.25))
        pos = data.start_pos * (1.0 - u[:, None]) + vortex_pos * u[:, None]
        # Subtle helical lift sway
        pos[:, 0] += np.sin(u * math.pi * 2.0 + a0) * (1.0 - u) * 35.0
        col = data.swarm_col * (0.25 + 0.75 * u[:, None])
        alpha_i = 0.25 + 0.75 * u
    elif t < t_vortex_end:
        u = smootherstep(t_launch_end, t_vortex_end, t)
        # Tightening vortex swirl transitioning toward sphere
        pos = vortex_pos * (1.0 - 0.30 * u) + sphere_rot * (0.30 * u)
        col = data.swarm_col * (1.0 - 0.5 * u) + data.sphere_col * (0.5 * u)
        alpha_i = np.ones(data.n_drones, dtype=np.float32)
    elif t < t_sphere_end:
        u = smootherstep(t_vortex_end, t_vortex_end + d * 0.08, t)
        pos = (vortex_pos * 0.70 + sphere_rot * 0.30) * (1.0 - u) + sphere_rot * u
        # Rim shading for glowing 3D sphere look
        z_norm = np.clip(-sphere_rot[:, 2] / max(min(data.width, data.height) * 0.23, 1.0), -1.0, 1.0)
        rim = 0.62 + 0.38 * np.clip(0.5 + 0.5 * z_norm, 0.0, 1.0)
        col = data.sphere_col * rim[:, None]
        alpha_i = np.ones(data.n_drones, dtype=np.float32)
    elif t < t_morph_end:
        u = smootherstep(t_sphere_end, t_morph_end, t)
        # Outward burst arc -> curl swirl -> snap into portrait
        burst_arc = math.sin(u * math.pi)
        radial = sphere_rot / (np.linalg.norm(sphere_rot, axis=1, keepdims=True) + 1e-4)
        swirl_offset = radial * (burst_arc * 125.0)
        swirl_offset[:, 0] += np.cos(a0 + u * 4.0) * burst_arc * 48.0
        swirl_offset[:, 1] += np.sin(a0 + u * 4.0) * burst_arc * 48.0
        pos = sphere_rot * (1.0 - u) + data.portrait_pos * u + swirl_offset
        col = data.sphere_col * (1.0 - u) + data.portrait_col * u
        alpha_i = np.ones(data.n_drones, dtype=np.float32)
    else:
        pos = data.portrait_pos.copy()
        # Subtle living LED shimmer on held portrait
        twinkle = 0.94 + 0.06 * np.sin(t * 2.6 + a0 * 2.0)
        col = data.portrait_col * twinkle[:, None]
        alpha_i = np.ones(data.n_drones, dtype=np.float32)

    return pos.astype(np.float32), col.astype(np.float32), alpha_i.astype(np.float32)


def render_frame(data: DroneShowData, t: float) -> np.ndarray:
    """Render one 1080x1920 BGR uint8 frame at timestamp t."""
    W, H = data.width, data.height
    frame = data.sky_base.copy()

    # 1. Camera sway (gentle volumetric parallax on 3D swarm + stars)
    sway_amp = smoothstep(data.duration * 0.20, data.duration * 0.65, t)
    yaw = math.sin(t * 0.72) * 0.085 * sway_amp
    pitch = math.cos(t * 0.54) * 0.032 * sway_amp
    pan_x = math.sin(t * 0.60) * 14.0 * sway_amp
    pan_y = math.cos(t * 0.45) * 8.0 * sway_amp

    # 2. Twinkling stars
    star_twinkle = 0.55 + 0.45 * np.sin(t * data.stars_props[:, 1] + data.stars_props[:, 2])
    star_b = data.stars_props[:, 0] * star_twinkle
    sx = np.clip((data.stars_xy[:, 0] - pan_x * 0.25).astype(int), 1, W - 2)
    sy = np.clip((data.stars_xy[:, 1] - pan_y * 0.25).astype(int), 1, H - 2)
    sc = data.stars_col * star_b[:, None]
    frame[sy, sx] = np.clip(frame[sy, sx] + sc, 0.0, 1.0)
    # Cross sparkle on brighter stars
    bright_s = star_b > 0.68
    if np.any(bright_s):
        bsx, bsy, bsc = sx[bright_s], sy[bright_s], sc[bright_s] * 0.45
        for dx_i, dy_i in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            frame[bsy + dy_i, bsx + dx_i] = np.clip(frame[bsy + dy_i, bsx + dx_i] + bsc, 0.0, 1.0)

    glow = np.zeros((H, W, 3), dtype=np.float32)

    # 3. Fireworks
    for fw in data.fireworks:
        lt = fw["launch_t"]
        bt = fw["burst_t"]
        if lt <= t < bt:
            u = (t - lt) / max(bt - lt, 1e-4)
            u_ease = 1.0 - (1.0 - u) ** 2
            cur = fw["start_xy"] * (1.0 - u_ease) + fw["burst_xy"] * u_ease
            prev = fw["start_xy"] * (1.0 - max(0.0, u_ease - 0.08)) + fw["burst_xy"] * max(0.0, u_ease - 0.08)
            cv2.line(glow, (int(prev[0]), int(prev[1])), (int(cur[0]), int(cur[1])), fw["color"].tolist(), 2, cv2.LINE_AA)
        elif bt <= t <= bt + fw["life"]:
            dt = t - bt
            life_u = dt / fw["life"]
            fade = max(0.0, 1.0 - life_u ** 1.15)
            drag = 1.0 - 0.32 * life_u
            dist = fw["speeds"] * dt * drag
            tail_dt = max(0.0, dt - 0.14)
            tail_u = tail_dt / fw["life"]
            tail_dist = fw["speeds"] * tail_dt * (1.0 - 0.32 * tail_u)

            px = fw["burst_xy"][0] + np.cos(fw["angles"]) * dist
            py = fw["burst_xy"][1] + np.sin(fw["angles"]) * dist + 26.0 * dt * dt
            tx = fw["burst_xy"][0] + np.cos(fw["angles"]) * tail_dist
            ty = fw["burst_xy"][1] + np.sin(fw["angles"]) * tail_dist + 26.0 * tail_dt * tail_dt

            fcol = (fw["color"] * fade * 1.45).tolist()
            for s_idx in range(len(px)):
                if 2 <= px[s_idx] < W - 2 and 2 <= py[s_idx] < H - 2:
                    cv2.line(
                        glow,
                        (int(tx[s_idx]), int(ty[s_idx])),
                        (int(px[s_idx]), int(py[s_idx])),
                        fcol,
                        2,
                        cv2.LINE_AA,
                    )
            if dt < 0.18:
                flash_r = int(14 * (1.0 - dt / 0.18) + 4)
                cv2.circle(
                    glow,
                    (int(fw["burst_xy"][0]), int(fw["burst_xy"][1])),
                    flash_r,
                    (fw["color"] * (1.2 - dt * 5.0)).tolist(),
                    -1,
                    cv2.LINE_AA,
                )

    # 4. Project 3D drones with perspective & camera sway
    pos3d, col, alpha_i = compute_drone_state(data, t)
    cy_cos, sy_sin = math.cos(yaw), math.sin(yaw)
    cp_cos, sp_sin = math.cos(pitch), math.sin(pitch)

    x1 = pos3d[:, 0] * cy_cos - pos3d[:, 2] * sy_sin
    z1 = pos3d[:, 0] * sy_sin + pos3d[:, 2] * cy_cos
    y2 = pos3d[:, 1] * cp_cos - z1 * sp_sin
    z2 = pos3d[:, 1] * sp_sin + z1 * cp_cos

    focal = 1650.0
    persp = focal / np.maximum(focal + z2, 350.0)
    scr_x = np.round(W * 0.5 + x1 * persp + pan_x).astype(int)
    scr_y = np.round(H * 0.43 + y2 * persp + pan_y).astype(int)

    valid = (scr_x >= 3) & (scr_x < W - 3) & (scr_y >= 3) & (scr_y < H - 3)
    vx, vy = scr_x[valid], scr_y[valid]
    vcol = col[valid] * alpha_i[valid, None]

    # Crisp 2px core splat on full-res glow layer
    for oy_i in range(-1, 2):
        for ox_i in range(-1, 2):
            wt = 1.0 if (ox_i == 0 and oy_i == 0) else (0.52 if abs(ox_i) + abs(oy_i) == 1 else 0.22)
            np.add.at(glow, (vy + oy_i, vx + ox_i), vcol * wt)

    # Fast half-resolution soft drone bloom
    glow_small = cv2.resize(glow, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    bloom_small = cv2.GaussianBlur(glow_small, (0, 0), sigmaX=2.8, sigmaY=2.8)
    bloom = cv2.resize(bloom_small, (W, H), interpolation=cv2.INTER_LINEAR)

    out = np.clip(frame + glow * 0.92 + bloom * 0.95, 0.0, 1.0)
    return (out * 255.0).astype(np.uint8)


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def _add_note(
    buf: np.ndarray,
    sr: int,
    t0: float,
    dur: float,
    freq: float,
    amp: float,
    pan: float,
    kind: str,
    rng: np.random.Generator,
) -> None:
    """Synthesize an organic felt-piano, warm string-pad, bass-bloom, or bell note into stereo buffer."""
    n_total = len(buf)
    i0 = max(0, int(t0 * sr))
    i1 = min(n_total, int((t0 + dur) * sr))
    if i1 <= i0:
        return
    n = i1 - i0
    t = np.arange(n, dtype=np.float32) / sr

    if kind == "piano":
        # Warm felt piano: soft hammer attack, damped overtones, slight unison detune
        env = (1.0 - np.exp(-t / 0.014)) * np.exp(-t / max(dur * 0.48, 0.55))
        # Fade out cleanly at note end
        tail = min(int(0.08 * sr), n)
        if tail > 0:
            env[-tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)
        sig = np.zeros(n, dtype=np.float32)
        for det in (-0.0011, 0.0, 0.0012):
            f = freq * (1.0 + det)
            for h_idx, h_wt in [(1, 1.0), (2, 0.38), (3, 0.14), (4, 0.045)]:
                if f * h_idx < 5200.0:
                    decay_h = np.exp(-t * (0.4 + 0.55 * h_idx))
                    sig += (h_wt / 3.0) * np.sin(2.0 * math.pi * f * h_idx * t + float(rng.uniform(0, 6.28))) * decay_h
        # Soft felt hammer thump (18ms damped transient)
        thump_n = min(int(0.022 * sr), n)
        if thump_n > 0:
            thump = rng.normal(0.0, 0.12, thump_n).astype(np.float32)
            thump *= np.linspace(1.0, 0.0, thump_n, dtype=np.float32) ** 2
            sig[:thump_n] += thump * 0.25
        sig = sig * env * amp

    elif kind == "strings":
        # Lush 5-voice detuned string ensemble with slow vibrato & warm low-pass harmonic rolloff
        att = min(dur * 0.34, 1.15)
        rel = min(dur * 0.30, 1.10)
        env = np.ones(n, dtype=np.float32)
        a_n = max(1, int(att * sr))
        r_n = max(1, int(rel * sr))
        if a_n < n:
            env[:a_n] = np.maximum(0.0, np.sin(np.linspace(0.0, math.pi * 0.5, a_n, dtype=np.float32))) ** 1.4
        if r_n < n:
            env[-r_n:] *= np.maximum(0.0, np.cos(np.linspace(0.0, math.pi * 0.5, r_n, dtype=np.float32))) ** 1.4
        vib = 1.0 + 0.0032 * np.sin(2.0 * math.pi * 5.1 * t) * np.clip(t / 0.8, 0.0, 1.0)
        sig = np.zeros(n, dtype=np.float32)
        detunes = (-0.0065, -0.0028, 0.0, 0.0029, 0.0068)
        for det in detunes:
            phase = 2.0 * math.pi * freq * (1.0 + det) * np.cumsum(vib) / sr + float(rng.uniform(0, 6.28))
            for h_idx, h_wt in [(1, 1.0), (2, 0.26), (3, 0.07)]:
                if freq * h_idx < 2600.0:
                    sig += (h_wt / len(detunes)) * np.sin(h_idx * phase)
        # Gentle slow bow swell
        sig *= 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.28 * t)
        sig = sig * env * amp

    elif kind == "sub":
        # Deep warm cinematic sub-bass swell
        env = (1.0 - np.exp(-t / 0.14)) * np.exp(-t / max(dur * 0.55, 0.8))
        sig = (np.sin(2.0 * math.pi * freq * t) + 0.25 * np.sin(4.0 * math.pi * freq * t)) * env * amp

    else:  # "chime": delicate dreamy bell / star sparkle
        env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / max(dur * 0.35, 0.25))
        sig = (
            np.sin(2.0 * math.pi * freq * t)
            + 0.32 * np.sin(2.0 * math.pi * freq * 2.0 * t) * np.exp(-t * 4.0)
        ) * env * amp

    pan_c = float(np.clip(pan, -0.85, 0.85))
    angle = (pan_c + 1.0) * (math.pi * 0.25)
    buf[i0:i1, 0] += sig * math.cos(angle)
    buf[i0:i1, 1] += sig * math.sin(angle)


def compose_soundtrack(data: DroneShowData, sr: int = 44100, seed: int = 42) -> np.ndarray:
    """Compose a synced romantic felt-piano, warm strings & firework-sparkle score."""
    rng = np.random.default_rng(seed + 101)
    n_samples = int(round(data.duration * sr))
    buf = np.zeros((n_samples, 2), dtype=np.float32)
    scale_t = data.duration / 16.0  # scales cleanly if user overrides --duration

    # Harmonic progression (Key of F major / D minor): Dm9 -> Bbmaj7 -> Fmaj9 (Reveal!) -> Cadd9
    chords = [
        # (bar_start, bar_dur, bass_midi, string_midis, arp_midis)
        (0.0, 4.2, 38, [50, 57, 64, 65], [50, 57, 64, 65, 69, 72, 69, 64]),
        (4.0, 4.4, 34, [46, 53, 60, 62, 69], [46, 53, 60, 62, 65, 69, 72, 69]),
        (8.0, 4.5, 41, [53, 60, 64, 67, 69, 76], [53, 60, 65, 69, 72, 76, 77, 72]),
        (12.0, 4.0, 36, [48, 55, 62, 64, 67], [48, 55, 60, 64, 67, 72, 74, 67]),
    ]

    for b_idx, (b_start, b_dur, bass_m, str_midis, arp_midis) in enumerate(chords):
        ts = b_start * scale_t
        bd = b_dur * scale_t

        # Warm sub foundation (stronger & deeper at the 8.0s->8.6s portrait reveal!)
        sub_amp = 0.24 if b_idx == 2 else (0.16 if b_idx in (1, 3) else 0.10)
        _add_note(buf, sr, ts, bd * 0.95, midi_to_hz(bass_m), sub_amp, 0.0, "sub", rng)

        # Lush stereo string swell (quiet in launch bar, soaring in sphere & portrait bars)
        str_amp = [0.055, 0.095, 0.140, 0.110][b_idx]
        for j, sm in enumerate(str_midis):
            pan = -0.45 + 0.90 * (j / max(len(str_midis) - 1, 1))
            _add_note(buf, sr, ts + 0.06 * j, bd, midi_to_hz(sm), str_amp, pan, "strings", rng)

        # Intimate felt-piano arpeggios
        step = (4.0 * scale_t) / len(arp_midis)
        for k, pm in enumerate(arp_midis):
            jitter = float(rng.uniform(-0.012, 0.012))
            nt = max(0.0, ts + k * step + jitter)
            vel = (0.20 if b_idx >= 2 else 0.16) * (1.0 - 0.04 * (k % 2))
            pan = -0.25 + 0.50 * (k / max(len(arp_midis) - 1, 1))
            _add_note(buf, sr, nt, step * 3.6, midi_to_hz(pm), vel, pan, "piano", rng)

    # Expressive upper piano melody starting as sphere locks & portrait blooms
    melody = [
        (5.50, 1.5, 74, 0.17, 0.10),   # D5
        (6.75, 1.6, 76, 0.18, -0.10),  # E5
        (7.60, 1.6, 77, 0.20, 0.12),   # F5
        (8.55, 2.8, 81, 0.24, 0.00),   # A5 (portrait burst climax!)
        (9.55, 1.8, 79, 0.21, -0.15),  # G5
        (10.50, 2.2, 77, 0.20, 0.15),  # F5
        (11.65, 1.8, 76, 0.19, -0.10), # E5
        (12.50, 2.4, 79, 0.19, 0.10),  # G5
        (13.75, 2.2, 76, 0.17, -0.12), # E5
        (14.65, 1.6, 72, 0.15, 0.00),  # C5 (tender closing note)
    ]
    for mt, md, mm, ma, mpan in melody:
        _add_note(buf, sr, mt * scale_t, md * scale_t, midi_to_hz(mm), ma, mpan, "piano", rng)

    # Celestial whoosh swell into the 8.55s sphere -> portrait burst
    swell_t0 = 6.6 * scale_t
    swell_t1 = 8.7 * scale_t
    i0, i1 = int(swell_t0 * sr), min(n_samples, int(swell_t1 * sr))
    if i1 > i0:
        sn = i1 - i0
        st = np.linspace(0.0, 1.0, sn, dtype=np.float32)
        noise = rng.normal(0.0, 1.0, (sn, 2)).astype(np.float32)
        # Smooth 2x moving average for airy soft whoosh
        k_win = 35
        ker = np.ones(k_win, dtype=np.float32) / k_win
        noise[:, 0] = np.convolve(noise[:, 0], ker, mode="same")
        noise[:, 1] = np.convolve(noise[:, 1], ker, mode="same")
        swell_env = (st ** 2.4) * np.sin(st * math.pi) * 0.18
        buf[i0:i1] += noise * swell_env[:, None]

    # Subtle starry chime sparkles synced with visual firework bursts
    chime_notes = [77, 79, 81, 84, 86, 84, 81, 79, 88]
    for idx, fw in enumerate(data.fireworks):
        bt = float(fw["burst_t"])
        if bt >= data.duration - 0.2:
            continue
        pan = (float(fw["burst_xy"][0]) / max(data.width, 1) - 0.5) * 1.4
        cm = chime_notes[idx % len(chime_notes)]
        _add_note(buf, sr, bt, 1.4, midi_to_hz(cm), 0.065, pan, "chime", rng)
        _add_note(buf, sr, bt + 0.07, 1.2, midi_to_hz(cm + 7), 0.040, -pan * 0.5, "chime", rng)
        # Soft distant warm pop
        _add_note(buf, sr, bt, 0.55, midi_to_hz(33), 0.11, pan * 0.6, "sub", rng)

    # Gentle fade in (0.15s) & clean fade out (0.9s)
    fi = min(int(0.15 * sr), n_samples)
    fo = min(int(0.90 * sr), n_samples)
    if fi > 0:
        buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # Soft limiter / normalization prior to ffmpeg mastering
    buf = np.nan_to_num(buf, nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(buf)))
    if peak > 1e-5:
        buf = np.tanh(buf * (0.88 / peak)) * 0.92
    return buf


def write_wav(audio_stereo: np.ndarray, wav_path: str, sr: int = 44100) -> None:
    pcm = np.clip(audio_stereo * 32767.0, -32767.0, 32767.0).astype("<i2")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def export_video(
    data: DroneShowData,
    output_path: str,
    screenshot_out: Optional[str] = None,
    with_music: bool = True,
    audio_path: Optional[str] = None,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    total_frames = int(round(data.duration * data.fps))

    temp_wav: Optional[str] = None
    audio_input_path: Optional[str] = None
    audio_filter: Optional[str] = None
    if audio_path:
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        audio_input_path = audio_path
        audio_filter = f"afade=t=out:st={max(0.0, data.duration - 1.0):.2f}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=7"
    elif with_music:
        fd, temp_wav = tempfile.mkstemp(suffix=".wav", prefix="drone_music_")
        os.close(fd)
        print("Composing synced emotional soundtrack...", flush=True)
        score = compose_soundtrack(data)
        write_wav(score, temp_wav)
        audio_input_path = temp_wav
        audio_filter = (
            "highpass=f=32,lowpass=f=9000,"
            "aecho=0.86:0.88:28|45|67|93|128:0.20|0.16|0.13|0.10|0.08,"
            "equalizer=f=220:t=q:w=1.1:g=2.2,"
            "loudnorm=I=-14:TP=-1.5:LRA=7"
        )

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{data.width}x{data.height}",
        "-pix_fmt", "bgr24",
        "-r", str(data.fps),
        "-i", "-",
    ]
    if audio_input_path:
        cmd.extend(["-i", audio_input_path])
    cmd.extend([
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
    ])
    if audio_input_path:
        if audio_filter:
            cmd.extend(["-af", audio_filter])
        cmd.extend(["-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-shortest"])
    cmd.extend(["-movflags", "+faststart", output_path])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    t0 = time.time()
    last_frame: Optional[np.ndarray] = None
    try:
        for idx in range(total_frames):
            t = idx / data.fps
            frame = render_frame(data, t)
            last_frame = frame
            proc.stdin.write(frame.tobytes())
            if (idx + 1) % max(1, total_frames // 8) == 0 or idx + 1 == total_frames:
                elapsed = time.time() - t0
                print(f"Rendered {idx + 1}/{total_frames} frames ({elapsed:.1f}s)", flush=True)
    finally:
        proc.stdin.close()

    stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if temp_wav and os.path.exists(temp_wav):
        try:
            os.remove(temp_wav)
        except OSError:
            pass
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed (exit {ret}):\n{stderr}")

    if screenshot_out and last_frame is not None:
        os.makedirs(os.path.dirname(os.path.abspath(screenshot_out)), exist_ok=True)
        # Render clean peak portrait frame with active celebratory firework bursts
        peak_frame = render_frame(data, data.duration * 0.875)
        cv2.imwrite(screenshot_out, peak_frame)
        print(f"Saved peak portrait frame: {screenshot_out}", flush=True)


def run_live(data: DroneShowData, output_dir: str) -> None:
    import pygame

    pygame.init()
    scale_win = min(1.0, 900.0 / data.height)
    win_w, win_h = int(data.width * scale_win), int(data.height * scale_win)
    screen = pygame.display.set_mode((win_w, win_h))
    pygame.display.set_caption("Drone Show - SPACE pause | R restart | F fullscreen | S screenshot | ESC quit")

    clock = pygame.time.Clock()
    paused = False
    fullscreen = False
    sim_t = 0.0
    shot_idx = 1

    running = True
    while running:
        dt = clock.tick(data.fps) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_SPACE:
                    paused = not paused
                elif ev.key == pygame.K_r:
                    sim_t = 0.0
                elif ev.key == pygame.K_f:
                    fullscreen = not fullscreen
                    flags = pygame.FULLSCREEN if fullscreen else 0
                    screen = pygame.display.set_mode((win_w, win_h), flags)
                elif ev.key == pygame.K_s:
                    snap_path = os.path.join(output_dir, f"drone_show_shot_{shot_idx:02d}.png")
                    cv2.imwrite(snap_path, render_frame(data, sim_t))
                    print(f"Saved screenshot: {snap_path}")
                    shot_idx += 1

        if not paused:
            sim_t = (sim_t + dt) % data.duration

        frame_bgr = render_frame(data, sim_t)
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        if (win_w, win_h) != (data.width, data.height):
            frame_rgb = cv2.resize(frame_rgb, (win_w, win_h), interpolation=cv2.INTER_AREA)
        surf = pygame.surfarray.make_surface(np.transpose(frame_rgb, (1, 0, 2)))
        screen.blit(surf, (0, 0))
        pygame.display.flip()

    pygame.quit()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Turn a portrait photo into a night-sky drone light show.")
    p.add_argument("--photo", type=str, default=None, help="Path to portrait photo (defaults to photo next to script)")
    p.add_argument("--export", type=str, default=None, help="Export MP4 video file headlessly instead of live window")
    p.add_argument("--screenshot-out", type=str, default=None, help="Optional PNG path for peak portrait frame")
    p.add_argument("--width", type=int, default=1080, help="Output video width (default: 1080)")
    p.add_argument("--height", type=int, default=1920, help="Output video height (default: 1920)")
    p.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    p.add_argument("--duration", type=float, default=16.0, help="Show duration in seconds (default: 16.0)")
    p.add_argument("--drones", type=int, default=8000, help="Approximate drone swarm count (default: 8000)")
    p.add_argument("--color-mode", choices=["reel", "tinted", "natural"], default="reel", help="Drone LED palette")
    p.add_argument("--no-bg-remove", action="store_true", help="Disable automatic portrait background segmentation")
    p.add_argument("--audio", type=str, default=None, help="Optional custom MP3/WAV soundtrack to mux into --export")
    p.add_argument("--no-music", action="store_true", help="Export silent video without the synthesized soundtrack")
    p.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    photo_path = args.photo or find_default_photo(script_dir)
    if not photo_path or not os.path.exists(photo_path):
        print("[!] No photo found. Pass --photo <path> or place an image next to drone_show.py.", file=sys.stderr)
        return 1

    print(f"Photo: {photo_path}")
    data = prepare_drone_show(
        photo_path=photo_path,
        width=args.width,
        height=args.height,
        duration=args.duration,
        fps=args.fps,
        n_drones=args.drones,
        remove_bg=not args.no_bg_remove,
        color_mode=args.color_mode,
        seed=args.seed,
    )
    print(f"Drones: {data.n_drones}")

    if args.export:
        export_video(
            data,
            args.export,
            screenshot_out=args.screenshot_out,
            with_music=not args.no_music,
            audio_path=args.audio,
        )
        print(f"Exported video: {args.export}")
    elif args.screenshot_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.screenshot_out)), exist_ok=True)
        cv2.imwrite(args.screenshot_out, render_frame(data, data.duration * 0.88))
        print(f"Saved portrait frame: {args.screenshot_out}")
    else:
        run_live(data, script_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
