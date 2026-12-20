import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app
from backend.thumbnail_generator import (
    DEFAULT_CONFIG,
    deep_merge,
    generate_thumbnails,
    load_preset,
    render_thumbnail,
)


def test_gradient_and_sizes():
    cfg = deep_merge(DEFAULT_CONFIG, None)
    for size, expected in (
        ("square_1080", (1080, 1080)),
        ("square_2048", (2048, 2048)),
        ("widescreen_1920", (1920, 1080)),
    ):
        img = render_thumbnail(cfg, size=size)
        assert img.size == expected
        # Left edge should be orange-ish, right edge should be yellow-ish
        left_px = img.getpixel((10, expected[1] // 2))[:3]
        right_px = img.getpixel((expected[0] - 10, expected[1] // 2))[:3]
        assert left_px[0] > 230 and right_px[0] > 230
        assert right_px[1] > left_px[1] + 50, f"Expected yellow right vs orange left: {left_px} vs {right_px}"


def test_overlays_and_stacked_wave_mode():
    base = deep_merge(DEFAULT_CONFIG, None)
    stripped = deep_merge(
        base,
        {
            "megaphones": {"enabled": False},
            "yeahhh_meter": {"enabled": False},
            "sticker": {"enabled": False},
            "header": {"enabled": False},
            "footer": {"enabled": False},
        },
    )
    img_full = render_thumbnail(base, size=(540, 540))
    img_stripped = render_thumbnail(stripped, size=(540, 540))
    assert img_full.tobytes() != img_stripped.tobytes()

    # Stacked wave repeat mode (Image 2 style)
    stacked = deep_merge(
        base,
        {
            "hero": {
                "style": "stacked_wave",
                "lines": ["AGREEABLY"],
                "repeat_count": 5,
                "shear_x": 0.14,
                "tilt_deg": 0.0,
                "wave_amplitude": 0.025,
            },
            "megaphones": {"enabled": False},
            "yeahhh_meter": {"enabled": False},
            "sticker": {"enabled": False},
        },
    )
    img_stacked = render_thumbnail(stacked, size=(540, 540))
    assert img_stacked.size == (540, 540)

    # Meter needle angle changes rendered image
    meter_yes = deep_merge(base, {"yeahhh_meter": {"score": 10, "needle_angle": None}})
    meter_no = deep_merge(base, {"yeahhh_meter": {"score": 90, "needle_angle": None}})
    assert render_thumbnail(meter_yes, size=(540, 540)).tobytes() != render_thumbnail(meter_no, size=(540, 540)).tobytes()


def test_wave_emoji_shadows_and_footer_scale():
    base = deep_merge(DEFAULT_CONFIG, None)

    # 1. Header & footer wave controls change rendered output
    wavy = deep_merge(
        base,
        {
            "header": {"wave_amplitude": 0.02, "wave_frequency": 2.0, "wave_phase": 0.5, "tilt_deg": -2.0},
            "footer": {"wave_amplitude": 0.015, "wave_frequency": 2.0, "arc": -0.01},
        },
    )
    assert render_thumbnail(base, size=(540, 540)).tobytes() != render_thumbnail(wavy, size=(540, 540)).tobytes()

    # 2. Drop shadow toggles on text & images change rendered output
    no_text_sh = deep_merge(
        base,
        {
            "header": {"shadow_enabled": False},
            "hero": {"shadow_enabled": False},
            "footer": {"shadow_enabled": False},
        },
    )
    no_img_sh = deep_merge(
        base,
        {
            "megaphones": {"shadow_enabled": False},
            "yeahhh_meter": {"shadow_enabled": False},
            "sticker": {"shadow_enabled": False},
        },
    )
    img_base = render_thumbnail(base, size=(540, 540)).tobytes()
    assert img_base != render_thumbnail(no_text_sh, size=(540, 540)).tobytes()
    assert img_base != render_thumbnail(no_img_sh, size=(540, 540)).tobytes()

    # 3. Emoji overlay renders visibly
    with_emoji = deep_merge(
        base,
        {
            "emojis": [
                {"id": "e1", "emoji": "🔥", "x": 0.85, "y": 0.22, "scale": 0.14, "angle": 12.0, "enabled": True}
            ]
        },
    )
    assert img_base != render_thumbnail(with_emoji, size=(540, 540)).tobytes()

    # 4. Footer text size scaling changes rendered output
    big_footer = deep_merge(base, {"footer": {"scale": 1.6}})
    assert img_base != render_thumbnail(big_footer, size=(540, 540)).tobytes()


def test_preset_and_cli_generation(tmp_path: Path):
    preset_path = os.path.join(os.path.dirname(__file__), "..", "presets", "agree_to_disagree.json")
    cfg = load_preset(preset_path)
    assert cfg["header"]["text"] == "AGREEABLY PRESENTS"
    assert cfg["hero"]["lines"] == ["AGREE", "TO", "DISAGREE"]

    out_dir = tmp_path / "thumbs"
    proc = subprocess.run(
        [
            sys.executable,
            "generate_thumbnails.py",
            preset_path,
            "--output-dir",
            str(out_dir),
            "--sizes",
            "1080x1080,1920x1080",
            "--sticker",
            "LISTENER|HOT TAKES|EP. 99",
            "--meter-score",
            "25",
            "--format",
            "png",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Generated:" in proc.stdout
    sq = out_dir / "agree_to_disagree_1080x1080.png"
    wide = out_dir / "agree_to_disagree_1920x1080.png"
    assert sq.exists() and wide.exists()
    with Image.open(sq) as im:
        assert im.size == (1080, 1080)
    with Image.open(wide) as im:
        assert im.size == (1920, 1080)


def test_api_thumbnail_endpoints():
    client = TestClient(app)

    r_list = client.get("/api/thumbnails/presets")
    assert r_list.status_code == 200
    presets = r_list.json()
    assert any(p["id"] == "agree_to_disagree" for p in presets)

    r_get = client.get("/api/thumbnails/presets/agree_to_disagree")
    assert r_get.status_code == 200
    cfg = r_get.json()
    assert cfg["footer"]["text"].startswith("SEND YOUR TAKES")

    r_prev = client.post(
        "/api/thumbnails/preview",
        json={"config": cfg, "size": "square_1080", "show_safe_margins": True, "preview_scale": 0.4},
    )
    assert r_prev.status_code == 200
    assert r_prev.headers["content-type"] == "image/png"
    with Image.open(io.BytesIO(r_prev.content)) as im:
        assert im.size == (432, 432)

    r_exp = client.post(
        "/api/thumbnails/export",
        json={"config": cfg, "sizes": ["square_1080"], "format": "png", "prefix": "pytest_thumb"},
    )
    assert r_exp.status_code == 200
    files = r_exp.json()["files"]
    assert len(files) == 1
    assert files[0]["url"].startswith("/exports/thumbnails/")
    # Clean up temporary exported test artifact
    export_path = os.path.join(os.path.dirname(__file__), "..", "data", "exports", "thumbnails", files[0]["filename"])
    if os.path.exists(export_path):
        os.remove(export_path)


if __name__ == "__main__":
    test_gradient_and_sizes()
    test_overlays_and_stacked_wave_mode()
    test_wave_emoji_shadows_and_footer_scale()
    with tempfile.TemporaryDirectory() as td:
        test_preset_and_cli_generation(Path(td))
    test_api_thumbnail_endpoints()
    print("All thumbnail generator tests passed!")
