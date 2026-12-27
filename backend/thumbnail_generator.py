"""Agreeably episode thumbnail generator (Option 2: Agree to Disagree).

Generates crisp, anti-aliased square (1080x1080, 2048x2048) and widescreen
(1920x1080) promotional graphics using Pillow and NumPy with zero extra
dependencies.
"""

from __future__ import annotations

import copy
import json
import math
import os
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Named size presets & defaults
# ---------------------------------------------------------------------------

SIZE_PRESETS: Dict[str, Tuple[int, int]] = {
    "square_1080": (1080, 1080),
    "square_2048": (2048, 2048),
    "widescreen_1920": (1920, 1080),
    "1080x1080": (1080, 1080),
    "2048x2048": (2048, 2048),
    "1920x1080": (1920, 1080),
    "1:1": (1080, 1080),
    "16:9": (1920, 1080),
}

DEFAULT_SIZES: List[str] = ["square_1080", "square_2048", "widescreen_1920"]

FONT_ALIASES: Dict[str, List[Tuple[str, int]]] = {
    "arial black": [
        ("/System/Library/Fonts/Supplemental/Arial Black.ttf", 0),
        ("/Library/Fonts/Arial Black.ttf", 0),
        ("/System/Library/Fonts/Avenir Next.ttc", 8),
    ],
    "avenir next heavy": [
        ("/System/Library/Fonts/Avenir Next.ttc", 8),
        ("/System/Library/Fonts/Supplemental/Arial Black.ttf", 0),
    ],
    "avenir next heavy italic": [
        ("/System/Library/Fonts/Avenir Next.ttc", 9),
        ("/System/Library/Fonts/Avenir Next.ttc", 8),
    ],
    "helvetica neue condensed black": [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 9),
        ("/System/Library/Fonts/Supplemental/Impact.ttf", 0),
    ],
    "helvetica neue bold": [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
        ("/System/Library/Fonts/Helvetica.ttc", 1),
    ],
    "futura extrabold": [
        ("/System/Library/Fonts/Supplemental/Futura.ttc", 4),
        ("/System/Library/Fonts/Supplemental/Futura.ttc", 2),
    ],
    "impact": [
        ("/System/Library/Fonts/Supplemental/Impact.ttf", 0),
        ("/System/Library/Fonts/Supplemental/Arial Black.ttf", 0),
    ],
    "din condensed": [
        ("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", 0),
        ("/System/Library/Fonts/Supplemental/Impact.ttf", 0),
    ],
    "montserrat": [
        ("/System/Library/Fonts/Avenir Next.ttc", 8),
        ("/System/Library/Fonts/Supplemental/Futura.ttc", 2),
    ],
    "inter": [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
        ("/System/Library/Fonts/Helvetica.ttc", 1),
    ],
    "poppins": [
        ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", 0),
        ("/System/Library/Fonts/Avenir.ttc", 4),
    ],
}

DEFAULT_CONFIG: Dict[str, Any] = {
    "id": "agree_to_disagree",
    "name": "Agree to Disagree — Listener Special",
    "sizes": list(DEFAULT_SIZES),
    "format": "png",
    "quality": 95,
    "safe_margin": 0.06,
    "background": {
        "color_left": "#FF8C00",
        "color_right": "#FFE600",
        "angle": 0.0,
    },
    "header": {
        "enabled": True,
        "text": "AGREEABLY PRESENTS",
        "color": "#FFFFFF",
        "font": "Arial Black",
        "scale": 1.0,
        "tracking": 0.03,
        "y": 0.115,
        "arc": 0.010,
        "wave_amplitude": 0.0,
        "wave_frequency": 1.5,
        "wave_phase": 0.0,
        "tilt_deg": 0.0,
        "shear_x": 0.0,
        "shadow_enabled": True,
        "shadow_opacity": 0.16,
    },
    "hero": {
        "enabled": True,
        "style": "hero",  # "hero" (Option 2) or "stacked_wave" (Image 2)
        "lines": ["AGREE", "TO", "DISAGREE"],
        "line_scales": [0.88, 0.72, 1.0],
        "line_offsets_x": [0.0, -0.015, 0.0],
        "line_gap": 0.16,
        "aspect_y": 1.10,
        "color": "#FFFFFF",
        "font": "Arial Black",
        "scale": 0.96,
        "tracking": -0.015,
        "shear_x": 0.04,
        "tilt_deg": 4.0,
        "arc": 0.0,
        "wave_amplitude": 0.013,
        "wave_frequency": 1.25,
        "wave_phase": 0.2,
        "repeat_count": 5,
        "y": 0.49,
        "shadow_enabled": True,
        "shadow_opacity": 0.18,
    },
    "megaphones": {
        "enabled": True,
        "color": "#FFFFFF",
        "outline_color": "#EE7B14",
        "accent_color": "#E67212",
        "shadow_enabled": True,
        "shadow_opacity": 0.14,
        "left": {
            "enabled": True,
            "x": 0.125,
            "y": 0.332,
            "scale": 0.165,
            "angle": 18.0,
        },
        "right": {
            "enabled": True,
            "x": 0.870,
            "y": 0.405,
            "scale": 0.172,
            "angle": -22.0,
        },
    },
    "yeahhh_meter": {
        "enabled": True,
        "score": 60.0,  # 0 = hard left (YES), 100 = hard right (NO)
        "needle_angle": None,  # Optional explicit degrees: -80 (YES) .. +80 (NO)
        "left_label": "YES",
        "right_label": "NO",
        "caption_lines": ["YEAHHH METER", "APPROVED"],
        "sticker_color": "#FBF3E0",
        "border_color": "#2F2C27",
        "text_color": "#22201D",
        "needle_color": "#2A2825",
        "segments": ["#3E8E4C", "#CFC42E", "#F0A124", "#D93A2B"],
        "x": 0.258,
        "y": 0.476,
        "scale": 0.166,
        "angle": 11.0,
        "shadow_enabled": True,
        "shadow_opacity": 0.22,
    },
    "sticker": {
        "enabled": True,
        "lines": ["LISTENER", "HOT TAKES", "YOUR OPINIONS"],
        "fill_color": "#DD5226",
        "border_color": "#FBF5E8",
        "outer_border_color": "#C9431C",
        "text_color": "#FFFFFF",
        "font": "Arial Black",
        "x": 0.715,
        "y": 0.772,
        "scale": 0.305,
        "angle": 10.5,
        "shadow_enabled": True,
        "shadow_opacity": 0.24,
    },
    "emojis": [],
    "emoji_shadow_enabled": True,
    "emoji_shadow_opacity": 0.18,
    "footer": {
        "enabled": True,
        "text": "SEND YOUR TAKES \u2022 HELLO@AGREEABLYPODCAST.COM",
        "color": "#FFFFFF",
        "font": "Arial Black",
        "scale": 1.0,
        "tracking": 0.02,
        "y": 0.935,
        "allow_wrap": False,
        "arc": 0.0,
        "wave_amplitude": 0.0,
        "wave_frequency": 1.5,
        "wave_phase": 0.0,
        "tilt_deg": 0.0,
        "shear_x": 0.0,
        "shadow_enabled": True,
        "shadow_opacity": 0.26,
    },
    "layout_overrides": {
        "widescreen": {
            "header": {"y": 0.095, "scale": 0.94},
            "hero": {"y": 0.485, "scale": 0.92, "line_gap": 0.13, "line_scales": [0.88, 0.70, 1.0]},
            "megaphones": {
                "left": {"x": 0.195, "y": 0.335, "scale": 0.178},
                "right": {"x": 0.810, "y": 0.405, "scale": 0.182},
            },
            "yeahhh_meter": {"x": 0.352, "y": 0.488, "scale": 0.172, "angle": 10.0},
            "sticker": {"x": 0.655, "y": 0.782, "scale": 0.305, "angle": 9.5},
            "footer": {"y": 0.93, "scale": 0.94},
        }
    },
}


# ---------------------------------------------------------------------------
# Color, config merge, & font helpers
# ---------------------------------------------------------------------------


def hex_to_rgb(value: Optional[str], default: Tuple[int, int, int] = (255, 255, 255)) -> Tuple[int, int, int]:
    if not value or not isinstance(value, str):
        return default
    cleaned = value.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6:
        return default
    try:
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    except ValueError:
        return default


def deep_merge(base: Dict[str, Any], override: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    result = copy.deepcopy(base)
    if not override:
        return result
    for key, val in override.items():
        if isinstance(val, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], val)
        else:
            result[key] = copy.deepcopy(val)
    return result


def resolve_size(size_spec: str | Tuple[int, int]) -> Tuple[int, int, str]:
    """Return (width, height, slug) for a named preset or WxH string."""
    if isinstance(size_spec, (tuple, list)) and len(size_spec) == 2:
        w, h = int(size_spec[0]), int(size_spec[1])
        return w, h, f"{w}x{h}"

    raw = str(size_spec).strip().lower()
    if raw in SIZE_PRESETS:
        w, h = SIZE_PRESETS[raw]
        slug = raw.replace(":", "x")
        if slug in ("1x1", "1080x1080"):
            slug = "square_1080"
        elif slug == "2048x2048":
            slug = "square_2048"
        elif slug in ("16x9", "1920x1080"):
            slug = "widescreen_1920"
        return w, h, slug

    if "x" in raw:
        parts = raw.split("x", 1)
        try:
            w, h = int(parts[0]), int(parts[1])
            if 64 <= w <= 8192 and 64 <= h <= 8192:
                return w, h, f"{w}x{h}"
        except ValueError:
            pass
    raise ValueError(f"Unknown thumbnail size: {size_spec!r}")


def _resolve_font_candidates(font_name: Optional[str]) -> List[Tuple[str, int]]:
    key = (font_name or "Arial Black").strip().lower()
    user_fonts = os.path.expanduser("~/Library/Fonts")
    user_hits: List[Tuple[str, int]] = []
    if os.path.isdir(user_fonts):
        compact_key = key.replace(" ", "")
        try:
            for fname in sorted(os.listdir(user_fonts)):
                low = fname.lower()
                if low.endswith((".ttf", ".otf")) and compact_key in low.replace("-", "").replace("_", ""):
                    user_hits.append((os.path.join(user_fonts, fname), 0))
        except OSError:
            pass

    aliased = FONT_ALIASES.get(key, [])
    fallbacks = [
        ("/System/Library/Fonts/Supplemental/Arial Black.ttf", 0),
        ("/System/Library/Fonts/Avenir Next.ttc", 8),
        ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
        ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0),
        ("/System/Library/Fonts/Helvetica.ttc", 1),
        ("/Library/Fonts/Arial.ttf", 0),
    ]
    return user_hits + aliased + fallbacks


def load_font(size: int, font_name: Optional[str] = None) -> ImageFont.FreeTypeFont:
    px = max(8, int(round(size)))
    for path, index in _resolve_font_candidates(font_name):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=px, index=index)
            except Exception:
                try:
                    return ImageFont.truetype(path, size=px)
                except Exception:
                    continue
    return ImageFont.load_default()


def load_preset(preset_path: str) -> Dict[str, Any]:
    with open(preset_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return deep_merge(DEFAULT_CONFIG, data)


# ---------------------------------------------------------------------------
# Gradient & warping primitives (pure NumPy, bilinear interpolation)
# ---------------------------------------------------------------------------


def render_gradient(
    width: int,
    height: int,
    color_left: str,
    color_right: str,
    angle_deg: float = 0.0,
) -> Image.Image:
    """Create a smooth linear gradient RGBA image with gentle dithering."""
    c1 = np.array(hex_to_rgb(color_left, (255, 140, 0)), dtype=np.float32)
    c2 = np.array(hex_to_rgb(color_right, (255, 230, 0)), dtype=np.float32)

    rad = math.radians(angle_deg)
    dx = math.cos(rad)
    dy = math.sin(rad)

    xs = np.linspace(-0.5, 0.5, width, dtype=np.float32)[None, :]
    ys = np.linspace(-0.5, 0.5, height, dtype=np.float32)[:, None]

    proj = xs * dx + ys * dy
    p_min = float(proj.min())
    p_max = float(proj.max())
    span = max(1e-6, p_max - p_min)
    t = np.clip((proj - p_min) / span, 0.0, 1.0)[..., None]

    rgb = c1 * (1.0 - t) + c2 * t
    # Tiny deterministic triangular dither removes 8-bit banding on wide orange-yellow fades.
    rng = np.random.default_rng(42)
    dither = (rng.random((height, width, 1), dtype=np.float32) - rng.random((height, width, 1), dtype=np.float32)) * 0.45
    rgb_u8 = np.clip(rgb + dither + 0.5, 0, 255).astype(np.uint8)
    alpha = np.full((height, width, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([rgb_u8, alpha], axis=2), mode="RGBA")


def bilinear_warp_rgba(img: Image.Image, map_x: np.ndarray, map_y: np.ndarray) -> Image.Image:
    """Resample an RGBA image at float source coordinates (map_x, map_y)."""
    arr = np.asarray(img, dtype=np.float32)
    src_h, src_w, _ = arr.shape

    x0 = np.floor(map_x).astype(np.int32)
    y0 = np.floor(map_y).astype(np.int32)
    x1 = x0 + 1
    y1 = y0 + 1

    wx = (map_x - x0)[..., None]
    wy = (map_y - y0)[..., None]

    valid = (map_x >= -0.5) & (map_x <= src_w - 0.5) & (map_y >= -0.5) & (map_y <= src_h - 0.5)

    x0c = np.clip(x0, 0, src_w - 1)
    x1c = np.clip(x1, 0, src_w - 1)
    y0c = np.clip(y0, 0, src_h - 1)
    y1c = np.clip(y1, 0, src_h - 1)

    p00 = arr[y0c, x0c]
    p10 = arr[y0c, x1c]
    p01 = arr[y1c, x0c]
    p11 = arr[y1c, x1c]

    out = (
        p00 * (1.0 - wx) * (1.0 - wy)
        + p10 * wx * (1.0 - wy)
        + p01 * (1.0 - wx) * wy
        + p11 * wx * wy
    )
    out = np.where(valid[..., None], out, 0.0)
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), mode="RGBA")


def warp_layer_wave(
    layer: Image.Image,
    amplitude_px: float,
    frequency: float = 1.35,
    phase: float = 0.0,
    shear_x: float = 0.0,
    arc_px: float = 0.0,
    rotate_deg: float = 0.0,
    pad_y: Optional[int] = None,
    pad_x: Optional[int] = None,
) -> Image.Image:
    """Single-pass smooth wave, parabolic arc, italic shear, and rotation."""
    if (
        abs(amplitude_px) < 1e-3
        and abs(shear_x) < 1e-4
        and abs(arc_px) < 1e-3
        and abs(rotate_deg) < 0.05
    ):
        return layer

    src_w, src_h = layer.size
    rad = math.radians(rotate_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    base_pad_x = int(math.ceil(abs(shear_x) * src_h * 0.55)) + 8 if pad_x is None else pad_x
    base_pad_y = int(math.ceil(abs(amplitude_px) + abs(arc_px))) + 8 if pad_y is None else pad_y
    pre_w = src_w + base_pad_x * 2
    pre_h = src_h + base_pad_y * 2

    # Compute tight rotated destination bounds so nothing is ever clipped.
    dst_w = int(math.ceil(abs(pre_w * cos_a) + abs(pre_h * sin_a))) + 8
    dst_h = int(math.ceil(abs(pre_w * sin_a) + abs(pre_h * cos_a))) + 8

    # Destination grid centered around (0, 0)
    dx = (np.arange(dst_w, dtype=np.float32) - dst_w * 0.5)[None, :]
    dy = (np.arange(dst_h, dtype=np.float32) - dst_h * 0.5)[:, None]

    # Rotate destination coords back into pre-rotated warped space (CCW positive in Pillow)
    rx = dx * cos_a - dy * sin_a + pre_w * 0.5
    ry = dx * sin_a + dy * cos_a + pre_h * 0.5

    nx = rx / max(1.0, pre_w - 1.0)
    wave_y = np.zeros_like(rx)
    if abs(amplitude_px) >= 1e-3:
        wave_y = wave_y + amplitude_px * np.sin(2.0 * math.pi * frequency * nx + phase)
    if abs(arc_px) >= 1e-3:
        centered = (nx - 0.5) * 2.0
        wave_y = wave_y + arc_px * (centered * centered)

    map_y = ry - wave_y - base_pad_y
    map_x = rx + shear_x * (ry - pre_h * 0.5) - base_pad_x
    return bilinear_warp_rgba(layer, map_x, map_y)


def _measure_tracked_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    tracking_px: float,
) -> Tuple[float, float, float]:
    """Return (advance_width, ascent_top, bbox_height) for tracked text."""
    if not text:
        return 0.0, 0.0, 0.0
    total = 0.0
    min_top = 1e9
    max_bot = -1e9
    for idx, ch in enumerate(text):
        adv = draw.textlength(ch, font=font)
        bb = draw.textbbox((0, 0), ch, font=font)
        min_top = min(min_top, bb[1])
        max_bot = max(max_bot, bb[3])
        total += adv + (tracking_px if idx < len(text) - 1 else 0.0)
    if min_top > max_bot:
        min_top, max_bot = 0.0, 0.0
    return total, min_top, max_bot - min_top


def _draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    x: float,
    y_top: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    tracking_px: float,
    baseline_shift: float = 0.0,
) -> None:
    cursor = x
    for idx, ch in enumerate(text):
        draw.text((cursor, y_top - baseline_shift), ch, font=font, fill=fill)
        cursor += draw.textlength(ch, font=font) + (tracking_px if idx < len(text) - 1 else 0.0)


def _apply_soft_shadow(
    base: Image.Image,
    overlay: Image.Image,
    dest_xy: Tuple[int, int],
    opacity: float = 0.14,
    offset_xy: Tuple[int, int] = (0, 6),
    blur_radius: float = 10.0,
    color: Tuple[int, int, int] = (145, 58, 0),
) -> None:
    """Composite overlay onto base with a subtle warm drop shadow underneath."""
    if opacity > 0.005:
        alpha = overlay.getchannel("A")
        if blur_radius > 0:
            alpha = alpha.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        shadow_alpha = alpha.point(lambda p: int(p * opacity))
        shadow = Image.new("RGBA", overlay.size, color + (0,))
        shadow.putalpha(shadow_alpha)
        base.alpha_composite(shadow, dest=(dest_xy[0] + offset_xy[0], dest_xy[1] + offset_xy[1]))
    base.alpha_composite(overlay, dest=dest_xy)


def _paste_centered(
    base: Image.Image,
    overlay: Image.Image,
    cx: float,
    cy: float,
    shadow_opacity: float = 0.14,
    shadow_offset: Tuple[int, int] = (0, 6),
    shadow_blur: float = 10.0,
    shadow_color: Tuple[int, int, int] = (145, 58, 0),
) -> None:
    dx = int(round(cx - overlay.width / 2.0))
    dy = int(round(cy - overlay.height / 2.0))
    _apply_soft_shadow(
        base,
        overlay,
        (dx, dy),
        opacity=shadow_opacity,
        offset_xy=shadow_offset,
        blur_radius=shadow_blur,
        color=shadow_color,
    )


# ---------------------------------------------------------------------------
# Typography layers: Header, Hero, Stacked Wave, Footer
# ---------------------------------------------------------------------------


def _wrap_text_two_lines(text: str) -> List[str]:
    """Split text into two balanced lines near the midpoint word boundary."""
    words = text.split()
    if len(words) < 2:
        return [text]
    best_idx = 1
    best_diff = 10**9
    for i in range(1, len(words)):
        l1 = " ".join(words[:i])
        l2 = " ".join(words[i:])
        diff = abs(len(l1) - len(l2))
        if diff < best_diff:
            best_diff = diff
            best_idx = i
    return [" ".join(words[:best_idx]), " ".join(words[best_idx:])]


def _render_tracked_banner(
    text: str,
    target_max_w: float,
    font_size: float,
    font_name: str,
    color: Tuple[int, int, int],
    tracking_ratio: float,
    arc_ratio: float = 0.0,
    wave_amp_px: float = 0.0,
    wave_freq: float = 1.5,
    wave_phase: float = 0.0,
    tilt_deg: float = 0.0,
    shear_x: float = 0.0,
    allow_wrap: bool = False,
    return_meta: bool = False,
) -> Image.Image | Tuple[Image.Image, bool]:
    ss = 2
    size = max(12, int(round(font_size * ss)))
    font = load_font(size, font_name)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tracking = size * tracking_ratio
    max_w_ss = target_max_w * ss

    lines = [text]
    tw, top, th = _measure_tracked_text(dummy, text, font, tracking)
    was_clamped = False

    if allow_wrap and tw > max_w_ss and " " in text.strip():
        lines = _wrap_text_two_lines(text)
        line_widths = [_measure_tracked_text(dummy, ln, font, tracking)[0] for ln in lines]
        tw = max(line_widths) if line_widths else tw

    if tw > max_w_ss and tw > 0:
        was_clamped = True
        scale = max_w_ss / tw
        size = max(10, int(round(size * scale)))
        font = load_font(size, font_name)
        tracking = size * tracking_ratio

    line_metrics = [_measure_tracked_text(dummy, ln, font, tracking) for ln in lines]
    max_line_w = max((m[0] for m in line_metrics), default=0.0)
    line_gap = size * 0.22
    total_h = sum(m[2] for m in line_metrics) + line_gap * max(0, len(lines) - 1)

    pad_x = int(size * 0.30)
    pad_y = int(size * 0.36)
    cw = max(8, int(math.ceil(max_line_w + pad_x * 2)))
    ch = max(8, int(math.ceil(total_h + pad_y * 2)))
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    curr_y = float(pad_y)
    for ln, (ltw, ltop, lth) in zip(lines, line_metrics):
        lx = (cw - ltw) / 2.0
        _draw_tracked_text(draw, lx, curr_y, ln, font, color + (255,), tracking, baseline_shift=ltop)
        curr_y += lth + line_gap

    if (
        abs(arc_ratio) > 1e-4
        or abs(wave_amp_px) > 1e-3
        or abs(tilt_deg) > 0.05
        or abs(shear_x) > 1e-4
    ):
        canvas = warp_layer_wave(
            canvas,
            amplitude_px=wave_amp_px * ss,
            frequency=wave_freq,
            phase=wave_phase,
            shear_x=shear_x,
            arc_px=arc_ratio * canvas.width,
            rotate_deg=tilt_deg,
        )

    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)

    out_w = max(1, canvas.width // ss)
    out_h = max(1, canvas.height // ss)
    out = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    if return_meta:
        return out, was_clamped
    return out


def _render_hero_block(
    cfg: Dict[str, Any],
    target_w: float,
    target_h: float,
    unit: float,
) -> Image.Image:
    lines = [str(ln).upper() for ln in (cfg.get("lines") or ["AGREE", "TO", "DISAGREE"]) if str(ln).strip()]
    if not lines:
        return Image.new("RGBA", (10, 10), (0, 0, 0, 0))

    style = str(cfg.get("style", "hero")).strip().lower()
    font_name = cfg.get("font", "Arial Black")
    color = hex_to_rgb(cfg.get("color", "#FFFFFF"))
    tracking_ratio = float(cfg.get("tracking", -0.02))
    shear_x = float(cfg.get("shear_x", 0.06))
    tilt_deg = float(cfg.get("tilt_deg", 4.2))
    scale_mul = float(cfg.get("scale", 1.0))

    if style == "stacked_wave":
        repeat_count = max(1, int(cfg.get("repeat_count", 5)))
        base_line = lines[0]
        lines = [base_line] * repeat_count
        line_scales = [1.0] * repeat_count
        line_offsets_x = [0.0] * repeat_count
        line_gap = 0.08
    else:
        raw_scales = cfg.get("line_scales") or []
        line_scales = [float(raw_scales[i]) if i < len(raw_scales) else 1.0 for i in range(len(lines))]
        raw_offsets = cfg.get("line_offsets_x") or []
        line_offsets_x = [float(raw_offsets[i]) if i < len(raw_offsets) else 0.0 for i in range(len(lines))]
        line_gap = float(cfg.get("line_gap", -0.04))

    # Measure at a reference font size (100px) to compute exact auto-fit size.
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ref_size = 100
    max_ref_w = 0.0
    total_ref_h = 0.0
    ref_metrics: List[Tuple[float, float, float, float]] = []

    for i, text in enumerate(lines):
        ls = max(0.25, line_scales[i])
        f_sz = int(round(ref_size * ls))
        font = load_font(f_sz, font_name)
        tw, top, th = _measure_tracked_text(dummy, text, font, f_sz * tracking_ratio)
        ref_metrics.append((tw, top, th, ls))
        max_ref_w = max(max_ref_w, tw)
        total_ref_h += th
        if i < len(lines) - 1:
            total_ref_h += th * line_gap

    if max_ref_w <= 1 or total_ref_h <= 1:
        return Image.new("RGBA", (10, 10), (0, 0, 0, 0))

    fit_scale = min(target_w / max_ref_w, target_h / total_ref_h) * scale_mul
    # Render slightly supersampled; combined single-pass warp handles wave + shear + tilt cleanly.
    ss = 1.6 if unit <= 1200 else 1.2
    aspect_y = max(0.7, min(1.4, float(cfg.get("aspect_y", 1.10))))
    base_font_px = ref_size * fit_scale * ss

    line_fonts: List[ImageFont.FreeTypeFont] = []
    line_metrics: List[Tuple[float, float, float]] = []
    actual_max_w = 0.0
    actual_total_h = 0.0

    for i, text in enumerate(lines):
        f_sz = max(16, int(round(base_font_px * line_scales[i])))
        font = load_font(f_sz, font_name)
        tw, top, th = _measure_tracked_text(dummy, text, font, f_sz * tracking_ratio)
        line_fonts.append(font)
        line_metrics.append((tw, top, th))
        actual_max_w = max(actual_max_w, tw)
        actual_total_h += th
        if i < len(lines) - 1:
            actual_total_h += th * line_gap

    pad_x = int(actual_max_w * 0.05) + 16
    pad_y = int(actual_total_h * 0.08) + 16
    cw = max(16, int(math.ceil(actual_max_w + pad_x * 2)))
    ch = max(16, int(math.ceil(actual_total_h + pad_y * 2)))

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    cursor_y = pad_y
    for i, text in enumerate(lines):
        tw, top, th = line_metrics[i]
        offset_px = line_offsets_x[i] * actual_max_w
        lx = (cw - tw) / 2.0 + offset_px
        f_sz = line_fonts[i].size
        _draw_tracked_text(
            draw,
            lx,
            cursor_y,
            text,
            line_fonts[i],
            color + (255,),
            f_sz * tracking_ratio,
            baseline_shift=top,
        )
        cursor_y += th * (1.0 + line_gap)

    # Slight vertical stretch gives Option 2's punchy condensed display presence.
    if abs(aspect_y - 1.0) > 0.01:
        canvas = canvas.resize(
            (canvas.width, max(1, int(round(canvas.height * aspect_y)))),
            Image.Resampling.LANCZOS,
        )

    # Apply smooth wave distortion, arc, italic shear, AND rotation in one bilinear pass.
    amp_px = float(cfg.get("wave_amplitude", 0.013)) * unit * ss
    freq = float(cfg.get("wave_frequency", 1.25))
    phase = float(cfg.get("wave_phase", 0.2))
    arc_px = float(cfg.get("arc", 0.0)) * canvas.width

    warped = warp_layer_wave(
        canvas,
        amplitude_px=amp_px,
        frequency=freq,
        phase=phase,
        shear_x=shear_x,
        arc_px=arc_px,
        rotate_deg=tilt_deg,
        pad_x=int(abs(shear_x) * canvas.height * 0.55) + 12,
        pad_y=int(abs(amp_px) + abs(arc_px)) + 16,
    )

    # Trim excess transparent border so placement matches true optical center.
    bbox = warped.getbbox()
    if bbox:
        warped = warped.crop(bbox)

    out_w = max(1, int(round(warped.width / ss)))
    out_h = max(1, int(round(warped.height / ss)))
    return warped.resize((out_w, out_h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Vector-drawn overlays: Megaphones, Yeahhh Meter badge, Stepped Sticker
# ---------------------------------------------------------------------------


def _draw_megaphone(
    target_size: float,
    color_hex: str = "#FFFFFF",
    outline_hex: str = "#EE7B14",
    accent_hex: str = "#E67212",
    facing: str = "right",
    angle_deg: float = 18.0,
) -> Image.Image:
    """Render a crisp cartoon megaphone icon matching Option 2."""
    ss = 4
    w = max(64, int(round(target_size * ss)))
    h = int(round(w * 0.88))
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    body = hex_to_rgb(color_hex, (255, 255, 255)) + (255,)
    outline = hex_to_rgb(outline_hex, (238, 123, 20)) + (255,)
    accent = hex_to_rgb(accent_hex, (230, 114, 18)) + (255,)
    sw = max(3, int(round(w * 0.036)))

    # 1. Rear end-cap rounded knob
    cap_box = (w * 0.08, h * 0.40, w * 0.19, h * 0.60)
    draw.ellipse(cap_box, fill=body, outline=outline, width=sw)

    # 2. Handle underneath rear barrel (angled slightly backward/down)
    handle_pts = [
        (w * 0.25, h * 0.56),
        (w * 0.36, h * 0.56),
        (w * 0.30, h * 0.87),
        (w * 0.19, h * 0.85),
    ]
    draw.polygon(handle_pts, fill=body)
    draw.line(handle_pts + [handle_pts[0]], fill=outline, width=sw, joint="curve")
    # Rounded bottom tip of handle
    draw.ellipse((w * 0.19, h * 0.80, w * 0.305, h * 0.90), fill=body, outline=outline, width=sw)

    # 3. Main flared megaphone body (tapered cone) — draw outline first, then seamless white interior
    cone_pts = [
        (w * 0.145, h * 0.365),
        (w * 0.685, h * 0.115),
        (w * 0.685, h * 0.795),
        (w * 0.145, h * 0.625),
    ]
    draw.rounded_rectangle(
        (w * 0.13, h * 0.355, w * 0.36, h * 0.635),
        radius=w * 0.09,
        fill=body,
        outline=outline,
        width=sw,
    )
    draw.polygon(cone_pts, fill=body)
    draw.line([(w * 0.18, h * 0.355), (w * 0.68, h * 0.115)], fill=outline, width=sw)
    draw.line([(w * 0.18, h * 0.632), (w * 0.68, h * 0.795)], fill=outline, width=sw)
    # Cover interior joint seam where handle meets barrel cleanly
    draw.polygon(
        [
            (w * 0.21, h * 0.39),
            (w * 0.65, h * 0.16),
            (w * 0.65, h * 0.75),
            (w * 0.21, h * 0.60),
        ],
        fill=body,
    )
    draw.rounded_rectangle(
        (w * 0.145, h * 0.372, w * 0.34, h * 0.618),
        radius=w * 0.075,
        fill=body,
    )

    # 4. Wide elliptical front rim & orange inner mouth recess
    outer_mouth = (w * 0.56, h * 0.10, w * 0.85, h * 0.81)
    inner_mouth = (w * 0.61, h * 0.18, w * 0.80, h * 0.73)
    draw.ellipse(outer_mouth, fill=body, outline=outline, width=sw)
    draw.ellipse(inner_mouth, fill=accent, outline=outline, width=max(2, sw // 2))
    # Inner dome cone speaker bulb
    draw.ellipse((w * 0.62, h * 0.37, w * 0.71, h * 0.54), fill=body)

    # 5. Three crisp speaker/vent stripes on rear barrel
    for row in range(3):
        yy = h * (0.44 + row * 0.062)
        draw.line(
            [(w * 0.22, yy), (w * 0.33, yy)],
            fill=accent,
            width=max(3, int(round(w * 0.025))),
        )
        draw.ellipse((w * 0.21, yy - w * 0.012, w * 0.23, yy + w * 0.012), fill=accent)
        draw.ellipse((w * 0.32, yy - w * 0.012, w * 0.34, yy + w * 0.012), fill=accent)

    if facing == "left":
        canvas = canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    if abs(angle_deg) > 0.05:
        canvas = canvas.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)

    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)

    out_w = max(1, canvas.width // ss)
    out_h = max(1, canvas.height // ss)
    return canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)


def _draw_yeahhh_meter(
    target_size: float,
    cfg: Dict[str, Any],
) -> Image.Image:
    """Render the retro die-cut Yeahhh Meter dial sticker badge."""
    ss = 4
    w = max(100, int(round(target_size * ss)))
    h = int(round(w * 0.96))
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    sticker_col = hex_to_rgb(cfg.get("sticker_color", "#FBF3E0")) + (255,)
    border_col = hex_to_rgb(cfg.get("border_color", "#2F2C27")) + (255,)
    text_col = hex_to_rgb(cfg.get("text_color", "#22201D")) + (255,)
    needle_col = hex_to_rgb(cfg.get("needle_color", "#2A2825")) + (255,)
    seg_hexes = cfg.get("segments") or ["#3E8E4C", "#CFC42E", "#F0A124", "#D93A2B"]
    seg_colors = [hex_to_rgb(c) + (255,) for c in seg_hexes]
    if not seg_colors:
        seg_colors = [(62, 142, 76, 255), (207, 196, 46, 255), (240, 161, 36, 255), (217, 58, 43, 255)]

    cx = w * 0.50
    cy = h * 0.54
    r_sticker = w * 0.46
    r_rim = w * 0.405
    r_band_out = w * 0.375
    r_band_in = w * 0.175

    # 1. Die-cut cream sticker silhouette (top arch + rounded caption tab)
    tab_top = cy - w * 0.04
    tab_bot = h * 0.92
    tab_pad_x = w * 0.04
    tab_radius = w * 0.075
    sticker_edge = (224, 186, 118, 255)
    e = max(2, int(round(w * 0.008)))
    draw.ellipse(
        (cx - r_sticker - e, cy - r_sticker - e, cx + r_sticker + e, cy + r_sticker + e),
        fill=sticker_edge,
    )
    draw.rounded_rectangle(
        (tab_pad_x - e, tab_top - e, w - tab_pad_x + e, tab_bot + e),
        radius=tab_radius + e,
        fill=sticker_edge,
    )
    draw.ellipse(
        (cx - r_sticker, cy - r_sticker, cx + r_sticker, cy + r_sticker),
        fill=sticker_col,
    )
    draw.rounded_rectangle(
        (tab_pad_x, tab_top, w - tab_pad_x, tab_bot),
        radius=tab_radius,
        fill=sticker_col,
    )

    # 2. Outer charcoal semicircular bezel arc
    rim_width = max(2, int(round(w * 0.017)))
    draw.arc(
        (cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim),
        start=180,
        end=360,
        fill=border_col,
        width=rim_width,
    )
    # Bottom baseline of gauge bezel
    draw.line(
        [(cx - r_rim, cy), (cx + r_rim, cy)],
        fill=sticker_col,
        width=rim_width,
    )

    # 3. Colored semicircular gauge wedges (left = 180 deg, right = 360 deg)
    n_seg = len(seg_colors)
    span = 180.0 / n_seg
    band_bbox = (cx - r_band_out, cy - r_band_out, cx + r_band_out, cy + r_band_out)
    for idx, col in enumerate(seg_colors):
        a0 = 180.0 + idx * span
        a1 = 180.0 + (idx + 1) * span
        draw.pieslice(band_bbox, start=a0, end=a1, fill=col)

    # Inner cream cutout (half-donut)
    draw.pieslice(
        (cx - r_band_in, cy - r_band_in, cx + r_band_in, cy + r_band_in),
        start=176,
        end=364,
        fill=sticker_col,
    )
    # Thin subtle cream separators between segments
    for idx in range(1, n_seg):
        ang_rad = math.radians(180.0 + idx * span)
        p0 = (cx + math.cos(ang_rad) * r_band_in, cy + math.sin(ang_rad) * r_band_in)
        p1 = (cx + math.cos(ang_rad) * r_band_out, cy + math.sin(ang_rad) * r_band_out)
        draw.line([p0, p1], fill=sticker_col, width=max(1, int(round(w * 0.006))))

    # 4. Left / Right labels ("YES" / "NO") tucked cleanly inside end wedges
    left_label = str(cfg.get("left_label", "YES")).upper()
    right_label = str(cfg.get("right_label", "NO")).upper()
    label_font = load_font(int(round(w * 0.062)), "Arial Black")
    r_label = (r_band_in + r_band_out) * 0.50
    for label_txt, deg in ((left_label, 206.0), (right_label, 334.0)):
        if not label_txt:
            continue
        ang_rad = math.radians(deg)
        lx = cx + math.cos(ang_rad) * r_label
        ly = cy + math.sin(ang_rad) * r_label
        bb = draw.textbbox((0, 0), label_txt, font=label_font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((lx - tw / 2.0 - bb[0], ly - th / 2.0 - bb[1]), label_txt, font=label_font, fill=(255, 255, 255, 255))

    # 5. Needle angle (-80 = YES left, 0 = straight up, +80 = NO right)
    explicit_angle = cfg.get("needle_angle")
    if explicit_angle is not None:
        needle_deg = max(-85.0, min(85.0, float(explicit_angle)))
    else:
        score = max(0.0, min(100.0, float(cfg.get("score", 60.0))))
        needle_deg = -75.0 + (score / 100.0) * 150.0

    # Screen angle: -90 deg = straight up (0 needle_deg)
    screen_rad = math.radians(-90.0 + needle_deg)
    perp_rad = screen_rad + math.pi / 2.0
    n_len = r_band_out * 0.87
    n_tail = w * 0.05
    half_base = w * 0.032
    half_tip = w * 0.011

    tip_x = cx + math.cos(screen_rad) * n_len
    tip_y = cy + math.sin(screen_rad) * n_len
    base_x = cx - math.cos(screen_rad) * n_tail
    base_y = cy - math.sin(screen_rad) * n_tail

    needle_poly = [
        (base_x + math.cos(perp_rad) * half_base, base_y + math.sin(perp_rad) * half_base),
        (tip_x + math.cos(perp_rad) * half_tip, tip_y + math.sin(perp_rad) * half_tip),
        (tip_x - math.cos(perp_rad) * half_tip, tip_y - math.sin(perp_rad) * half_tip),
        (base_x - math.cos(perp_rad) * half_base, base_y - math.sin(perp_rad) * half_base),
    ]
    draw.polygon(needle_poly, fill=needle_col)

    # Center pivot cap
    r_piv = w * 0.068
    draw.ellipse((cx - r_piv, cy - r_piv, cx + r_piv, cy + r_piv), fill=needle_col)
    r_pin = w * 0.025
    draw.ellipse((cx - r_pin, cy - r_pin, cx + r_pin, cy + r_pin), fill=sticker_col)

    # 6. Caption lines ("YEAHHH METER" / "APPROVED")
    caption_lines = [str(ln).upper() for ln in (cfg.get("caption_lines") or ["YEAHHH METER", "APPROVED"]) if str(ln).strip()]
    if caption_lines:
        cap_font_sz = int(round(w * 0.092))
        cap_font = load_font(cap_font_sz, "Arial Black")
        max_cap_w = (w - tab_pad_x * 2) * 0.90
        widest = max(draw.textlength(ln, font=cap_font) for ln in caption_lines)
        if widest > max_cap_w and widest > 0:
            cap_font = load_font(int(round(cap_font_sz * max_cap_w / widest)), "Arial Black")

        line_heights = []
        line_bboxes = []
        for ln in caption_lines:
            bb = draw.textbbox((0, 0), ln, font=cap_font)
            line_bboxes.append(bb)
            line_heights.append(bb[3] - bb[1])

        gap = cap_font.size * 0.14
        total_h = sum(line_heights) + gap * (len(caption_lines) - 1)
        start_y = cy + r_piv + ((tab_bot - (cy + r_piv)) - total_h) * 0.45

        curr_y = start_y
        for ln, bb, lh in zip(caption_lines, line_bboxes, line_heights):
            tw = bb[2] - bb[0]
            draw.text((cx - tw / 2.0 - bb[0], curr_y - bb[1]), ln, font=cap_font, fill=text_col)
            curr_y += lh + gap

    angle_deg = float(cfg.get("angle", 11.0))
    if abs(angle_deg) > 0.05:
        canvas = canvas.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)

    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)

    out_w = max(1, canvas.width // ss)
    out_h = max(1, canvas.height // ss)
    return canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)


def _draw_stepped_sticker(
    target_width: float,
    cfg: Dict[str, Any],
) -> Image.Image:
    """Render the tilted stepped red-bordered sticker badge matching Option 2."""
    lines = [str(ln).upper() for ln in (cfg.get("lines") or ["LISTENER", "HOT TAKES", "YOUR OPINIONS"]) if str(ln).strip()]
    if not lines:
        return Image.new("RGBA", (10, 10), (0, 0, 0, 0))

    ss = 3
    w_target = max(120, int(round(target_width * ss)))
    font_name = cfg.get("font", "Arial Black")
    fill_col = hex_to_rgb(cfg.get("fill_color", "#DD5226")) + (255,)
    border_col = hex_to_rgb(cfg.get("border_color", "#FBF5E8")) + (255,)
    outer_col = hex_to_rgb(cfg.get("outer_border_color", "#C9431C")) + (255,)
    text_col = hex_to_rgb(cfg.get("text_color", "#FFFFFF")) + (255,)

    # Assign optical weight: middle line pops larger if there are 3 lines (Option 2 style).
    if len(lines) == 3:
        rel_sizes = [0.76, 1.0, 0.56]
    elif len(lines) == 2:
        rel_sizes = [0.74, 1.0]
    else:
        rel_sizes = [1.0] * len(lines)

    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ref_px = 100
    ref_widths = []
    for ln, rs in zip(lines, rel_sizes):
        f = load_font(int(round(ref_px * rs)), font_name)
        tw, _, _ = _measure_tracked_text(dummy, ln, f, ref_px * rs * 0.02)
        ref_widths.append(tw)

    max_ref_w = max(ref_widths) or 1.0
    fit_px = (w_target * 0.84) / max_ref_w * ref_px

    fonts: List[ImageFont.FreeTypeFont] = []
    metrics: List[Tuple[float, float, float]] = []
    for ln, rs in zip(lines, rel_sizes):
        f = load_font(max(12, int(round(fit_px * rs))), font_name)
        fonts.append(f)
        metrics.append(_measure_tracked_text(dummy, ln, f, f.size * 0.02))

    # Build tiered rounded rectangles (line 0 narrower top tab, remaining lines merged wide body).
    pad_x = fit_px * 0.28
    pad_y_top = fit_px * 0.16
    pad_y_bot = fit_px * 0.18
    line_gap = fit_px * 0.10

    outer_border = max(3, int(round(fit_px * 0.13)))
    white_border = max(2, int(round(fit_px * 0.065)))
    radius = fit_px * 0.22

    # Compute line boxes centered around x=0
    row_boxes: List[Tuple[float, float, float, float]] = []
    curr_y = 0.0
    for idx, (tw, top, th) in enumerate(metrics):
        row_boxes.append((-tw / 2.0 - pad_x, curr_y, tw / 2.0 + pad_x, curr_y + th))
        curr_y += th + (line_gap if idx < len(metrics) - 1 else 0.0)

    # Merge rows into 1 or 2 stepped rounded rectangles
    shapes: List[Tuple[float, float, float, float]] = []
    if len(lines) >= 2 and metrics[0][0] < max(m[0] for m in metrics[1:]) * 0.88:
        top_box = (
            row_boxes[0][0],
            row_boxes[0][1] - pad_y_top,
            row_boxes[0][2],
            row_boxes[1][1] + line_gap * 0.5 + radius * 0.4,
        )
        body_x0 = min(b[0] for b in row_boxes[1:])
        body_x1 = max(b[2] for b in row_boxes[1:])
        body_box = (
            body_x0,
            row_boxes[1][1] - pad_y_top * 0.72,
            body_x1,
            row_boxes[-1][3] + pad_y_bot,
        )
        shapes = [top_box, body_box]
    else:
        body_x0 = min(b[0] for b in row_boxes)
        body_x1 = max(b[2] for b in row_boxes)
        shapes = [(body_x0, row_boxes[0][1] - pad_y_top, body_x1, row_boxes[-1][3] + pad_y_bot)]

    min_x = min(s[0] for s in shapes) - outer_border - white_border - 12
    max_x = max(s[2] for s in shapes) + outer_border + white_border + 12
    min_y = min(s[1] for s in shapes) - outer_border - white_border - 12
    max_y = max(s[3] for s in shapes) + outer_border + white_border + 12

    cw = max(20, int(math.ceil(max_x - min_x)))
    ch = max(20, int(math.ceil(max_y - min_y)))
    ox = -min_x
    oy = -min_y

    def paint_union(expand: float, color: Tuple[int, int, int, int], target: Image.Image) -> None:
        d = ImageDraw.Draw(target)
        for sx0, sy0, sx1, sy1 in shapes:
            d.rounded_rectangle(
                (ox + sx0 - expand, oy + sy0 - expand, ox + sx1 + expand, oy + sy1 + expand),
                radius=radius + expand * 0.65,
                fill=color,
            )

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    # Continuous stepped silhouette: outer red-orange rim -> crisp white border -> solid fill
    paint_union(outer_border + white_border, outer_col, canvas)
    paint_union(white_border, border_col, canvas)
    paint_union(0.0, fill_col, canvas)

    # Crisp centered uppercase text lines
    tdraw = ImageDraw.Draw(canvas)
    for ln, f, (tw, top, th), (_, ry0, _, _) in zip(lines, fonts, metrics, row_boxes):
        _draw_tracked_text(
            tdraw,
            ox - tw / 2.0,
            oy + ry0,
            ln,
            f,
            text_col,
            f.size * 0.02,
            baseline_shift=top,
        )

    angle_deg = float(cfg.get("angle", 11.5))
    if abs(angle_deg) > 0.05:
        canvas = canvas.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)

    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)

    out_w = max(1, canvas.width // ss)
    out_h = max(1, canvas.height // ss)
    return canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Main composition pipeline
# ---------------------------------------------------------------------------


def _draw_emoji(
    emoji_text: str,
    target_size: float,
    angle_deg: float = 0.0,
) -> Optional[Image.Image]:
    """Render a color emoji cleanly using Apple Color Emoji bitmap strikes."""
    text = str(emoji_text or "").strip()
    if not text:
        return None
    emoji_font_paths = [
        "/System/Library/Fonts/Apple Color Emoji.ttc",
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    ]
    font: Optional[ImageFont.FreeTypeFont] = None
    for path in emoji_font_paths:
        if not os.path.exists(path):
            continue
        for strike in (160, 128, 109, 96, 64, 48):
            try:
                font = ImageFont.truetype(path, size=strike)
                break
            except Exception:
                continue
        if font is not None:
            break

    if font is None:
        font = load_font(max(32, int(round(target_size))), "Arial Black")

    base_px = max(120, font.size * 2)
    # Allocate wider box for multi-glyph emoji sequences / ZWJ emojis
    cw = max(base_px, int(base_px * max(1, min(4, len(text) * 0.65))))
    ch = int(base_px * 1.4)
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    try:
        draw.text((base_px * 0.15, base_px * 0.15), text, font=font, embedded_color=True)
    except TypeError:
        draw.text((base_px * 0.15, base_px * 0.15), text, font=font, fill=(255, 255, 255, 255))

    bbox = canvas.getbbox()
    if not bbox:
        return None
    canvas = canvas.crop(bbox)

    # Fit largest dimension to target_size preserving aspect ratio
    max_dim = max(1, max(canvas.width, canvas.height))
    scale = target_size / max_dim
    new_w = max(1, int(round(canvas.width * scale)))
    new_h = max(1, int(round(canvas.height * scale)))
    canvas = canvas.resize((new_w, new_h), Image.Resampling.LANCZOS)

    if abs(angle_deg) > 0.05:
        canvas = canvas.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)
        bbox = canvas.getbbox()
        if bbox:
            canvas = canvas.crop(bbox)
    return canvas


def _shadow_strength(section_cfg: Dict[str, Any], default_opacity: float) -> float:
    if not section_cfg.get("shadow_enabled", True):
        return 0.0
    return max(0.0, min(1.0, float(section_cfg.get("shadow_opacity", default_opacity))))


def _apply_layout_overrides(cfg: Dict[str, Any], width: int, height: int) -> Dict[str, Any]:
    effective = copy.deepcopy(cfg)
    overrides = effective.get("layout_overrides") or {}
    ratio = width / max(1, height)
    if ratio >= 1.35 and isinstance(overrides.get("widescreen"), dict):
        effective = deep_merge(effective, overrides["widescreen"])
    elif ratio < 1.35 and isinstance(overrides.get("square"), dict):
        effective = deep_merge(effective, overrides["square"])
    return effective


def render_thumbnail(
    config: Dict[str, Any],
    size: str | Tuple[int, int] = "square_1080",
    show_safe_margins: bool = False,
    render_scale: float = 1.0,
    meta_out: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    """Render a single Agreeably thumbnail image at the requested size.

    When ``render_scale < 1.0`` (used for fast live previews), the canvas is
    rendered directly at the scaled resolution using identical normalized layout
    math rather than rendering full resolution and downscaling afterward.
    """
    base_w, base_h, _ = resolve_size(size)
    cfg = _apply_layout_overrides(deep_merge(DEFAULT_CONFIG, config), base_w, base_h)
    r_scale = max(0.2, min(1.0, float(render_scale or 1.0)))
    width = max(120, int(round(base_w * r_scale)))
    height = max(120, int(round(base_h * r_scale)))
    is_wide = (base_w / max(1, base_h)) >= 1.35

    unit = min(width, height)
    safe_margin = max(0.0, min(0.2, float(cfg.get("safe_margin", 0.06))))
    safe_x = width * safe_margin
    safe_y = height * safe_margin
    safe_w = width - safe_x * 2
    safe_h = height - safe_y * 2

    # 1. Gradient background
    bg = cfg["background"]
    canvas = render_gradient(
        width,
        height,
        color_left=bg.get("color_left", "#FF8C00"),
        color_right=bg.get("color_right", "#FFE600"),
        angle_deg=float(bg.get("angle", 0.0)),
    )

    # 2. Header ("AGREEABLY PRESENTS")
    hdr = cfg["header"]
    if hdr.get("enabled", True) and str(hdr.get("text", "")).strip():
        header_text = str(hdr["text"]).upper()
        header_img = _render_tracked_banner(
            text=header_text,
            target_max_w=safe_w * 0.90,
            font_size=unit * 0.052 * float(hdr.get("scale", 1.0)),
            font_name=hdr.get("font", "Arial Black"),
            color=hex_to_rgb(hdr.get("color", "#FFFFFF")),
            tracking_ratio=float(hdr.get("tracking", 0.03)),
            arc_ratio=float(hdr.get("arc", 0.010)),
            wave_amp_px=float(hdr.get("wave_amplitude", 0.0)) * unit,
            wave_freq=float(hdr.get("wave_frequency", 1.5)),
            wave_phase=float(hdr.get("wave_phase", 0.0)),
            tilt_deg=float(hdr.get("tilt_deg", 0.0)),
            shear_x=float(hdr.get("shear_x", 0.0)),
        )
        _paste_centered(
            canvas,
            header_img,
            cx=width * 0.5,
            cy=height * float(hdr.get("y", 0.115)),
            shadow_opacity=_shadow_strength(hdr, 0.16),
            shadow_offset=(0, max(2, int(round(unit * 0.004)))),
            shadow_blur=max(3.0, unit * 0.007),
        )

    # 3. Hero Typography ("AGREE / TO / DISAGREE" or stacked wave repeat)
    hero = cfg["hero"]
    if hero.get("enabled", True):
        hero_target_w = safe_w * (0.80 if width > height else 0.94)
        hero_target_h = safe_h * (0.72 if width > height else 0.68)
        hero_img = _render_hero_block(hero, hero_target_w, hero_target_h, unit)
        _paste_centered(
            canvas,
            hero_img,
            cx=width * 0.5,
            cy=height * float(hero.get("y", 0.49)),
            shadow_opacity=_shadow_strength(hero, 0.18),
            shadow_offset=(0, max(3, int(round(unit * 0.006)))),
            shadow_blur=max(4.0, unit * 0.010),
        )

    # 4. Flanking Megaphones
    megas = cfg["megaphones"]
    if megas.get("enabled", True):
        mega_shadow = _shadow_strength(megas, 0.14)
        for side, facing in (("left", "right"), ("right", "left")):
            scfg = megas.get(side, {})
            if not scfg.get("enabled", True):
                continue
            mega_img = _draw_megaphone(
                target_size=unit * float(scfg.get("scale", 0.165)),
                color_hex=megas.get("color", "#FFFFFF"),
                outline_hex=megas.get("outline_color", "#EE7B14"),
                accent_hex=megas.get("accent_color", "#E67212"),
                facing=facing,
                angle_deg=float(scfg.get("angle", 18.0 if side == "left" else -22.0)),
            )
            _paste_centered(
                canvas,
                mega_img,
                cx=width * float(scfg.get("x", 0.125 if side == "left" else 0.870)),
                cy=height * float(scfg.get("y", 0.332 if side == "left" else 0.405)),
                shadow_opacity=mega_shadow,
                shadow_offset=(0, max(3, int(round(unit * 0.005)))),
                shadow_blur=max(4.0, unit * 0.009),
            )

    # 5. Retro Yeahhh Meter Dial Badge
    meter = cfg["yeahhh_meter"]
    if meter.get("enabled", True):
        meter_img = _draw_yeahhh_meter(
            target_size=unit * float(meter.get("scale", 0.166)),
            cfg=meter,
        )
        _paste_centered(
            canvas,
            meter_img,
            cx=width * float(meter.get("x", 0.258)),
            cy=height * float(meter.get("y", 0.476)),
            shadow_opacity=_shadow_strength(meter, 0.22),
            shadow_offset=(0, max(4, int(round(unit * 0.007)))),
            shadow_blur=max(5.0, unit * 0.011),
            shadow_color=(110, 48, 0),
        )

    # 6. Tilted Red-Bordered Stepped Sticker Badge
    sticker = cfg["sticker"]
    if sticker.get("enabled", True):
        sticker_img = _draw_stepped_sticker(
            target_width=unit * float(sticker.get("scale", 0.305)),
            cfg=sticker,
        )
        _paste_centered(
            canvas,
            sticker_img,
            cx=width * float(sticker.get("x", 0.715)),
            cy=height * float(sticker.get("y", 0.772)),
            shadow_opacity=_shadow_strength(sticker, 0.24),
            shadow_offset=(0, max(4, int(round(unit * 0.008)))),
            shadow_blur=max(5.0, unit * 0.012),
            shadow_color=(115, 42, 0),
        )

    # 6b. Custom Emoji Overlays
    emoji_items = cfg.get("emojis") or []
    default_emoji_shadow = float(cfg.get("emoji_shadow_opacity", 0.18)) if cfg.get("emoji_shadow_enabled", True) else 0.0
    for em in emoji_items:
        if not isinstance(em, dict) or not em.get("enabled", True):
            continue
        em_eff = dict(em)
        if is_wide and isinstance(em.get("widescreen"), dict):
            em_eff.update(em["widescreen"])
        em_img = _draw_emoji(
            emoji_text=str(em_eff.get("emoji", "")),
            target_size=unit * max(0.03, float(em_eff.get("scale", 0.12))),
            angle_deg=float(em_eff.get("angle", 0.0)),
        )
        if em_img is None:
            continue
        if "shadow_enabled" in em_eff:
            em_shadow = _shadow_strength(em_eff, float(cfg.get("emoji_shadow_opacity", 0.18)))
        else:
            em_shadow = default_emoji_shadow
        _paste_centered(
            canvas,
            em_img,
            cx=width * float(em_eff.get("x", 0.5)),
            cy=height * float(em_eff.get("y", 0.5)),
            shadow_opacity=em_shadow,
            shadow_offset=(0, max(3, int(round(unit * 0.006)))),
            shadow_blur=max(4.0, unit * 0.010),
            shadow_color=(110, 48, 0),
        )

    # 7. Footer CTA line
    ftr = cfg["footer"]
    if ftr.get("enabled", True) and str(ftr.get("text", "")).strip():
        footer_text = str(ftr["text"]).upper()
        footer_img, footer_clamped = _render_tracked_banner(
            text=footer_text,
            target_max_w=safe_w * 0.98,
            font_size=unit * 0.025 * float(ftr.get("scale", 1.0)),
            font_name=ftr.get("font", "Arial Black"),
            color=hex_to_rgb(ftr.get("color", "#FFFFFF")),
            tracking_ratio=float(ftr.get("tracking", 0.02)),
            arc_ratio=float(ftr.get("arc", 0.0)),
            wave_amp_px=float(ftr.get("wave_amplitude", 0.0)) * unit,
            wave_freq=float(ftr.get("wave_frequency", 1.5)),
            wave_phase=float(ftr.get("wave_phase", 0.0)),
            tilt_deg=float(ftr.get("tilt_deg", 0.0)),
            shear_x=float(ftr.get("shear_x", 0.0)),
            allow_wrap=bool(ftr.get("allow_wrap", False)),
            return_meta=True,
        )
        if meta_out is not None:
            meta_out["footer_clamped"] = footer_clamped
        _paste_centered(
            canvas,
            footer_img,
            cx=width * 0.5,
            cy=height * float(ftr.get("y", 0.935)),
            shadow_opacity=_shadow_strength(ftr, 0.26),
            shadow_offset=(0, max(2, int(round(unit * 0.003)))),
            shadow_blur=max(2.0, unit * 0.005),
        )

    # Optional visual safe-margin guide overlay (for preview UI only)
    if show_safe_margins:
        guide = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(guide)
        gdraw.rectangle(
            (safe_x, safe_y, width - safe_x, height - safe_y),
            outline=(0, 229, 255, 190),
            width=max(2, int(round(unit * 0.003))),
        )
        canvas.alpha_composite(guide)

    return canvas


def save_image(img: Image.Image, output_path: str, fmt: str = "png", quality: int = 95) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    ext = fmt.lower().lstrip(".")
    if ext in ("jpg", "jpeg"):
        img.convert("RGB").save(output_path, format="JPEG", quality=int(quality), optimize=True)
    elif ext == "webp":
        img.convert("RGB").save(output_path, format="WEBP", quality=int(quality))
    else:
        img.save(output_path, format="PNG", optimize=True)
    return output_path


def generate_thumbnails(
    config: Dict[str, Any],
    output_dir: str,
    sizes: Optional[List[str]] = None,
    fmt: Optional[str] = None,
    prefix: Optional[str] = None,
) -> List[str]:
    """Render and save one or more thumbnail sizes, returning output file paths."""
    merged = deep_merge(DEFAULT_CONFIG, config)
    target_sizes = sizes or merged.get("sizes") or list(DEFAULT_SIZES)
    out_fmt = (fmt or merged.get("format") or "png").lower().lstrip(".")
    if out_fmt == "jpeg":
        out_fmt = "jpg"
    quality = int(merged.get("quality", 95))
    raw_prefix = prefix or merged.get("id") or "agreeably_thumbnail"
    safe_prefix = "".join(c for c in raw_prefix if c.isalnum() or c in ("_", "-")).strip("_-") or "thumbnail"

    written: List[str] = []
    for size_spec in target_sizes:
        w, h, slug = resolve_size(size_spec)
        img = render_thumbnail(merged, size=(w, h))
        filename = f"{safe_prefix}_{w}x{h}.{out_fmt}"
        out_path = os.path.join(output_dir, filename)
        save_image(img, out_path, fmt=out_fmt, quality=quality)
        written.append(out_path)
    return written
