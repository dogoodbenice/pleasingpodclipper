#!/usr/bin/env python3
"""Single-command CLI for generating Agreeably episode thumbnails.

Usage examples:
  ./venv/bin/python generate_thumbnails.py
  ./venv/bin/python generate_thumbnails.py presets/agree_to_disagree.json
  ./venv/bin/python generate_thumbnails.py --sticker "LISTENER|HOT TAKES|EP. 42" --meter-score 25
  ./venv/bin/python generate_thumbnails.py --sizes 1080x1080,1920x1080 --out data/exports/thumbnails
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any, Dict, List

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.thumbnail_generator import (
    DEFAULT_CONFIG,
    DEFAULT_SIZES,
    deep_merge,
    generate_thumbnails,
    load_preset,
)

DEFAULT_PRESET_PATH = os.path.join(BASE_DIR, "presets", "agree_to_disagree.json")
DEFAULT_OUT_DIR = os.path.join(BASE_DIR, "data", "exports", "thumbnails")


def _split_lines(raw: str) -> List[str]:
    normalized = raw.replace("\\n", "|").replace("\n", "|")
    return [part.strip() for part in normalized.split("|") if part.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate Agreeably 'Agree to Disagree' episode thumbnails."
    )
    parser.add_argument(
        "preset",
        nargs="?",
        default=DEFAULT_PRESET_PATH,
        help="Path to a JSON preset file (default: presets/agree_to_disagree.json)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default=DEFAULT_OUT_DIR,
        help="Output directory (default: data/exports/thumbnails)",
    )
    parser.add_argument(
        "--sizes",
        default=None,
        help="Comma-separated sizes (e.g. square_1080,square_2048,widescreen_1920 or 1080x1080,1920x1080)",
    )
    parser.add_argument(
        "--format",
        choices=["png", "jpg", "jpeg", "webp"],
        default=None,
        help="Output image format (default: from preset, png)",
    )
    parser.add_argument("--prefix", default=None, help="Output filename prefix")
    parser.add_argument("--header", default=None, help="Override header text")
    parser.add_argument(
        "--title",
        default=None,
        help="Override hero lines separated by '|' or '\\n' (e.g. 'AGREE|TO|DISAGREE')",
    )
    parser.add_argument(
        "--hero-style",
        choices=["hero", "stacked_wave"],
        default=None,
        help="Hero layout style: 'hero' (Option 2) or 'stacked_wave' (repeated wave)",
    )
    parser.add_argument(
        "--sticker",
        default=None,
        help="Override sticker lines separated by '|' (e.g. 'LISTENER|HOT TAKES|EP. 42')",
    )
    parser.add_argument("--footer", default=None, help="Override footer text")
    parser.add_argument("--footer-scale", type=float, default=None, help="Footer text size scale (e.g. 1.2)")
    parser.add_argument("--meter-score", type=float, default=None, help="Yeahhh Meter score (0=YES, 100=NO)")
    parser.add_argument(
        "--meter-angle",
        type=float,
        default=None,
        help="Explicit Yeahhh Meter needle angle in degrees (-80=YES, 0=UP, +80=NO)",
    )
    parser.add_argument(
        "--emoji",
        action="append",
        default=None,
        help="Add emoji overlay formatted as 'EMOJI:x:y[:scale[:angle]]' (repeatable)",
    )
    parser.add_argument("--color-left", default=None, help="Left gradient hex color")
    parser.add_argument("--color-right", default=None, help="Right gradient hex color")
    parser.add_argument("--no-text-shadows", action="store_true", help="Disable drop shadow on all text")
    parser.add_argument("--no-image-shadows", action="store_true", help="Disable drop shadow on all icons/badges/emojis")
    parser.add_argument("--no-megaphones", action="store_true", help="Hide megaphone icons")
    parser.add_argument("--no-meter", action="store_true", help="Hide Yeahhh Meter badge")
    parser.add_argument("--no-sticker", action="store_true", help="Hide sticker badge")
    parser.add_argument("--no-header", action="store_true", help="Hide header line")
    parser.add_argument("--no-footer", action="store_true", help="Hide footer line")
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if os.path.exists(args.preset):
        config: Dict[str, Any] = load_preset(args.preset)
    elif args.preset == DEFAULT_PRESET_PATH:
        config = deep_merge(DEFAULT_CONFIG, None)
    else:
        print(f"Error: Preset file not found: {args.preset}", file=sys.stderr)
        return 1

    if args.header is not None:
        config["header"]["text"] = args.header
    if args.no_header:
        config["header"]["enabled"] = False
    if args.title is not None:
        lines = _split_lines(args.title)
        if lines:
            config["hero"]["lines"] = lines
            config["hero"]["line_scales"] = [1.0] * len(lines) if len(lines) != 3 else [0.9, 0.72, 1.0]
            config["hero"]["line_offsets_x"] = [0.0] * len(lines)
    if args.hero_style is not None:
        config["hero"]["style"] = args.hero_style
    if args.sticker is not None:
        lines = _split_lines(args.sticker)
        if lines:
            config["sticker"]["lines"] = lines
    if args.no_sticker:
        config["sticker"]["enabled"] = False
    if args.footer is not None:
        config["footer"]["text"] = args.footer
    if args.footer_scale is not None:
        config["footer"]["scale"] = args.footer_scale
        wide_ftr = config.get("layout_overrides", {}).get("widescreen", {}).get("footer")
        if isinstance(wide_ftr, dict):
            wide_ftr["scale"] = args.footer_scale
    if args.no_footer:
        config["footer"]["enabled"] = False
    if args.no_text_shadows:
        for sec in ("header", "hero", "footer"):
            config[sec]["shadow_enabled"] = False
    if args.no_image_shadows:
        for sec in ("megaphones", "yeahhh_meter", "sticker"):
            config[sec]["shadow_enabled"] = False
        config["emoji_shadow_enabled"] = False
    if args.emoji:
        emojis = list(config.get("emojis") or [])
        for idx, spec in enumerate(args.emoji):
            parts = [p.strip() for p in spec.split(":")]
            if len(parts) < 3:
                parser.error(f"Invalid --emoji format {spec!r}; expected 'EMOJI:x:y[:scale[:angle]]'")
            emojis.append({
                "id": f"cli_emoji_{idx}",
                "emoji": parts[0],
                "x": float(parts[1]),
                "y": float(parts[2]),
                "scale": float(parts[3]) if len(parts) > 3 and parts[3] else 0.12,
                "angle": float(parts[4]) if len(parts) > 4 and parts[4] else 0.0,
                "enabled": True,
            })
        config["emojis"] = emojis
    if args.no_megaphones:
        config["megaphones"]["enabled"] = False
    if args.no_meter:
        config["yeahhh_meter"]["enabled"] = False
    if args.meter_score is not None:
        config["yeahhh_meter"]["score"] = args.meter_score
        config["yeahhh_meter"]["needle_angle"] = None
    if args.meter_angle is not None:
        config["yeahhh_meter"]["needle_angle"] = args.meter_angle
    if args.color_left is not None:
        config["background"]["color_left"] = args.color_left
    if args.color_right is not None:
        config["background"]["color_right"] = args.color_right

    sizes = (
        [s.strip() for s in args.sizes.split(",") if s.strip()]
        if args.sizes
        else (config.get("sizes") or list(DEFAULT_SIZES))
    )

    outputs = generate_thumbnails(
        config,
        output_dir=args.output_dir,
        sizes=sizes,
        fmt=args.format,
        prefix=args.prefix,
    )
    for path in outputs:
        print(f"Generated: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
