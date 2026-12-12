#!/usr/bin/env python3
"""Automated test suite for Parallax Banana 3 pipeline.

Covers:
1. alpha_clean.py — chroma green (midground & foreground), chroma magenta (hero), native RGBA, tiny-image guard
2. build_banner.py — legacy 5-layer flat scene.json & 10-layer dual-aspect (studio + banner)
3. parallax_banana.py — --dry-run across --aspect both, 16:9, and 9:16 + schema/ref validation
4. Security & Hardening — HTML/script XSS escaping, CSS color sanitization, slug path-traversal confinement, URL scheme allowlisting, QA traversal guard
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
ALPHA_CLEAN = REPO_ROOT / "scripts" / "alpha_clean.py"
BUILD_BANNER = REPO_ROOT / "scripts" / "build_banner.py"
CLI_SCRIPT = REPO_ROOT / "parallax_banana.py"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

import alpha_clean  # noqa: E402
import build_banner  # noqa: E402
import parallax_banana  # noqa: E402
import qa_capture_dual  # noqa: E402


def make_synthetic_chroma_layer(path: Path, size: tuple[int, int], chroma_rgb: tuple[int, int, int], role: str) -> None:
    """Create a synthetic RGB image with a flat chroma backdrop and opaque foreground shape."""
    w, h = size
    img = Image.new("RGB", (w, h), chroma_rgb)
    draw = ImageDraw.Draw(img)
    if role == "midground":
        # Ridge occupying only bottom 35% so top 45% is 100% clear
        draw.polygon(
            [(0, h), (0, int(h * 0.72)), (int(w * 0.35), int(h * 0.65)), (int(w * 0.7), int(h * 0.70)), (w, int(h * 0.66)), (w, h)],
            fill=(64, 92, 58),
        )
    elif role == "hero":
        # Compact centered character silhouette (~18% area)
        draw.ellipse(
            [int(w * 0.42), int(h * 0.35), int(w * 0.62), int(h * 0.75)],
            fill=(210, 140, 75),
        )
    elif role == "foreground":
        # Corner frames only so center 50% is 100% clear
        draw.rectangle([0, 0, int(w * 0.12), int(h * 0.25)], fill=(35, 60, 42))
        draw.rectangle([int(w * 0.88), 0, w, int(h * 0.25)], fill=(35, 60, 42))
        draw.rectangle([0, int(h * 0.88), w, h], fill=(35, 60, 42))
    else:
        draw.rectangle([0, 0, w, int(h * 0.55)], fill=(120, 175, 225))
        draw.rectangle([0, int(h * 0.55), w, h], fill=(80, 130, 75))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def make_synthetic_rgba_layer(path: Path, size: tuple[int, int], role: str) -> None:
    """Create a native RGBA image with transparent background."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if role == "midground":
        draw.rectangle([0, int(h * 0.68), w, h], fill=(70, 95, 65, 255))
    elif role == "hero":
        draw.ellipse([int(w * 0.42), int(h * 0.35), int(w * 0.62), int(h * 0.75)], fill=(195, 120, 60, 255))
    elif role == "foreground":
        draw.rectangle([0, 0, int(w * 0.12), int(h * 0.22)], fill=(30, 52, 36, 255))
        draw.rectangle([0, int(h * 0.90), w, h], fill=(30, 52, 36, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


class TestAlphaClean(unittest.TestCase):
    def test_chroma_green_midground_and_foreground(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for role in ("midground", "foreground"):
                src = tmp_path / f"{role}_green.png"
                dst = tmp_path / f"{role}_clean.png"
                make_synthetic_chroma_layer(src, (320, 180), (0, 255, 0), role)
                proc = subprocess.run(
                    [sys.executable, str(ALPHA_CLEAN), str(src), "-o", str(dst), "--role", role, "--json"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                report = json.loads(proc.stdout)
                self.assertEqual(report["status"], "PASS", f"Expected PASS for {role}: {report}")
                self.assertEqual(report["chroma_detected"], "green")
                self.assertGreaterEqual(report["transparent_pct"], 50.0)
                if role == "midground":
                    self.assertGreaterEqual(report["top_45_clear_pct"], 95.0)
                if role == "foreground":
                    self.assertGreaterEqual(report["center_50_clear_pct"], 95.0)
                self.assertTrue(dst.exists())
                with Image.open(dst) as cleaned:
                    self.assertEqual(cleaned.mode, "RGBA")

    def test_chroma_magenta_hero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "hero_magenta.png"
            dst = tmp_path / "hero_clean.png"
            make_synthetic_chroma_layer(src, (320, 180), (255, 0, 255), "hero")
            proc = subprocess.run(
                [sys.executable, str(ALPHA_CLEAN), str(src), "-o", str(dst), "--role", "hero", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "PASS", f"Expected PASS for magenta hero: {report}")
            self.assertEqual(report["chroma_detected"], "magenta")
            self.assertGreaterEqual(report["transparent_pct"], 70.0)
            self.assertTrue(dst.exists())

    def test_native_rgba_passthrough(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "hero_rgba.png"
            dst = tmp_path / "hero_rgba_out.png"
            make_synthetic_rgba_layer(src, (320, 180), "hero")
            proc = subprocess.run(
                [sys.executable, str(ALPHA_CLEAN), str(src), "-o", str(dst), "--role", "hero", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "PASS", f"Expected PASS for native RGBA: {report}")
            self.assertGreaterEqual(report["transparent_pct"], 70.0)

    def test_tiny_image_no_zero_division(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tiny = Path(tmp) / "tiny.png"
            Image.new("RGBA", (2, 2), (0, 0, 0, 0)).save(tiny)
            report = alpha_clean.process_layer(tiny, role="foreground", mode="alpha-only")
            self.assertEqual(report.status, "PASS")
            self.assertEqual(report.transparent_pct, 100.0)


class TestBuildBanner(unittest.TestCase):
    def _base_meta(self, slug: str) -> dict:
        return {
            "slug": slug,
            "title": "Test Valley",
            "headline": "TEST VALLEY",
            "eyebrow": "AUTOMATED TEST SUITE",
            "subtitle": "Deterministic Compiler Check",
            "particle_mode": "pollen-to-fireflies",
            "palette": {
                "bg": "#0b1416",
                "surface": "#122126",
                "accent": "#f2c14e",
                "accent2": "#52d1a0",
                "ink": "#f4f7f5",
                "headline_day": "#fffdf7",
                "headline_dusk": "#ffd782",
            },
            "atmospheres": {"day": "Morning", "golden": "Golden", "dusk": "Twilight"},
            "cues": [
                {"at": 0.14, "eyebrow": "01", "title": "Cue One", "body": "Depth test."},
                {"at": 0.50, "eyebrow": "02", "title": "Cue Two", "body": "Lighting test."},
                {"at": 0.84, "eyebrow": "03", "title": "Cue Three", "body": "Dual-aspect test."},
            ],
            "layer_cards": [
                {"key": "bgDay", "z": "Z = 1", "name": "Backdrop", "tag": "Opaque", "desc": "Sky."},
                {"key": "midground", "z": "Z = 3", "name": "Midground", "tag": "RGBA", "desc": "Ridge."},
                {"key": "hero", "z": "Z = 4", "name": "Hero", "tag": "RGBA", "desc": "Subject."},
                {"key": "foreground", "z": "Z = 6", "name": "Foreground", "tag": "RGBA", "desc": "Frame."},
            ],
            "colophon": "Parallax Banana 3 Automated Test",
            "repo_url": "https://github.com/avescheong/Parallax_Banana_3",
        }

    def test_legacy_5layer_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw = tmp_path / "raw"
            make_synthetic_chroma_layer(raw / "l1a.png", (320, 180), (120, 175, 225), "bg")
            make_synthetic_chroma_layer(raw / "l1b.png", (320, 180), (35, 45, 85), "bg")
            make_synthetic_rgba_layer(raw / "l2.png", (320, 180), "midground")
            make_synthetic_rgba_layer(raw / "l3.png", (320, 180), "hero")
            make_synthetic_rgba_layer(raw / "l4.png", (320, 180), "foreground")

            scene = self._base_meta("legacy-5layer")
            scene["layers"] = {
                "layer_1a_day": str(raw / "l1a.png"),
                "layer_1b_dusk": str(raw / "l1b.png"),
                "layer_2_midground": str(raw / "l2.png"),
                "layer_3_hero": str(raw / "l3.png"),
                "layer_4_foreground": str(raw / "l4.png"),
            }
            scene_path = tmp_path / "scene.json"
            scene_path.write_text(json.dumps(scene), encoding="utf-8")

            dist = tmp_path / "dist"
            subprocess.run(
                [sys.executable, str(BUILD_BANNER), str(scene_path), "-o", str(dist), "--template", "studio", "--mode", "both"],
                check=True,
                capture_output=True,
                text=True,
            )
            single_html = (dist / "single" / "legacy-5layer.html").read_text(encoding="utf-8")
            split_html = (dist / "split" / "index.html").read_text(encoding="utf-8")
            self.assertNotRegex(single_html, r"\{\{[A-Z0-9_]+\}\}")
            self.assertNotRegex(split_html, r"\{\{[A-Z0-9_]+\}\}")

    def test_dual_10layer_studio_and_banner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw_d = tmp_path / "raw" / "desktop"
            raw_m = tmp_path / "raw" / "mobile"

            for raw, size in ((raw_d, (320, 180)), (raw_m, (180, 320))):
                make_synthetic_chroma_layer(raw / "l1a.png", size, (120, 175, 225), "bg")
                make_synthetic_chroma_layer(raw / "l1b.png", size, (35, 45, 85), "bg")
                make_synthetic_chroma_layer(raw / "l2.png", size, (0, 255, 0), "midground")
                make_synthetic_chroma_layer(raw / "l3.png", size, (255, 0, 255), "hero")
                make_synthetic_chroma_layer(raw / "l4.png", size, (0, 255, 0), "foreground")

            scene = self._base_meta("dual-10layer")
            scene["layers"] = {
                "desktop": {
                    "layer_1a_day": str(raw_d / "l1a.png"),
                    "layer_1b_dusk": str(raw_d / "l1b.png"),
                    "layer_2_midground": str(raw_d / "l2.png"),
                    "layer_3_hero": str(raw_d / "l3.png"),
                    "layer_4_foreground": str(raw_d / "l4.png"),
                },
                "mobile": {
                    "layer_1a_day": str(raw_m / "l1a.png"),
                    "layer_1b_dusk": str(raw_m / "l1b.png"),
                    "layer_2_midground": str(raw_m / "l2.png"),
                    "layer_3_hero": str(raw_m / "l3.png"),
                    "layer_4_foreground": str(raw_m / "l4.png"),
                },
            }
            scene_path = tmp_path / "scene.json"
            scene_path.write_text(json.dumps(scene), encoding="utf-8")

            for tpl in ("studio", "banner"):
                dist = tmp_path / f"dist_{tpl}"
                subprocess.run(
                    [sys.executable, str(BUILD_BANNER), str(scene_path), "-o", str(dist), "--template", tpl, "--mode", "both"],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                split_html = (dist / "split" / "index.html").read_text(encoding="utf-8")
                single_html = (dist / "single" / "dual-10layer.html").read_text(encoding="utf-8")

                self.assertNotRegex(split_html, r"\{\{[A-Z0-9_]+\}\}")
                self.assertNotRegex(single_html, r"\{\{[A-Z0-9_]+\}\}")
                self.assertEqual(len(list((dist / "split" / "assets" / "desktop").glob("*.webp"))), 5)
                self.assertEqual(len(list((dist / "split" / "assets" / "mobile").glob("*.webp"))), 5)

                for html in (split_html, single_html):
                    self.assertIn("orientation: portrait", html)
                    self.assertIn("overflow-x: clip", html)
                    self.assertIn("100svh", html)
                    self.assertIn("visibilitychange", html)
                    self.assertIn("prefers-reduced-motion", html)
                    self.assertIn("rain-to-neon", html)
                    self.assertIn("snow-to-embers", html)
                    self.assertIn("petals-to-sparks", html)


class TestHardening(unittest.TestCase):
    def test_xss_css_slug_and_url_sanitization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw = tmp_path / "raw"
            make_synthetic_chroma_layer(raw / "l1a.png", (160, 90), (120, 175, 225), "bg")
            make_synthetic_chroma_layer(raw / "l1b.png", (160, 90), (35, 45, 85), "bg")
            make_synthetic_rgba_layer(raw / "l2.png", (160, 90), "midground")
            make_synthetic_rgba_layer(raw / "l3.png", (160, 90), "hero")
            make_synthetic_rgba_layer(raw / "l4.png", (160, 90), "foreground")

            evil_scene = {
                "slug": "../../escape-attempt",
                "title": 'Kai & </title><script>alert(1)</script>',
                "subtitle": "</script><img src=x onerror=alert(1)>",
                "palette": {
                    "bg": "#0b1416; } body { display:none",
                    "accent": "rgb(242, 193, 78)",
                },
                "repo_url": "javascript:alert(1)",
                "layers": {
                    "layer_1a_day": str(raw / "l1a.png"),
                    "layer_1b_dusk": str(raw / "l1b.png"),
                    "layer_2_midground": str(raw / "l2.png"),
                    "layer_3_hero": str(raw / "l3.png"),
                    "layer_4_foreground": str(raw / "l4.png"),
                },
            }
            scene_path = tmp_path / "evil.json"
            scene_path.write_text(json.dumps(evil_scene), encoding="utf-8")

            dist = tmp_path / "dist"
            summary = build_banner.compile_banner(scene_path, dist, template_kind="studio", mode="both")
            single_path = Path(summary["outputs"]["single_html"]).resolve()
            self.assertTrue(single_path.is_relative_to((dist / "single").resolve()))
            self.assertEqual(summary["slug"], "escape-attempt")

            html_text = single_path.read_text(encoding="utf-8")
            self.assertNotIn("</title><script>", html_text)
            self.assertNotIn("</script><img", html_text)
            self.assertIn("<\\/script>", html_text)
            self.assertNotIn("display:none", html_text)
            self.assertIn("rgb(242, 193, 78)", html_text)
            self.assertNotIn("javascript:alert", html_text)

    def test_qa_inline_webp_blocks_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            site_dir = tmp_path / "site"
            site_dir.mkdir()
            secret_webp = tmp_path / "secret.webp"
            Image.new("RGB", (8, 8), (10, 20, 30)).save(secret_webp, format="WEBP")

            html = 'const ASSETS = {"desktop": {"bgDay": "assets/../../secret.webp"}};'
            result = qa_capture_dual.inline_relative_webps(html, site_dir)
            self.assertNotIn("data:image/webp;base64,", result)
            self.assertIn("assets/../../secret.webp", result)

    def test_cli_missing_character_ref_fails_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(CLI_SCRIPT),
                    "A misty valley",
                    "--character-ref",
                    str(Path(tmp) / "does_not_exist.png"),
                    "--dry-run",
                    "-o",
                    tmp,
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Character reference image not found", proc.stderr)

    def test_plan_schema_validation_rejects_incomplete_plan(self) -> None:
        with self.assertRaises(ValueError):
            parallax_banana.validate_plan_schema({"prompts": {"desktop": {"layer_1a_day": "ok"}}}, "both")


class TestCliDryRun(unittest.TestCase):
    def test_dry_run_all_aspects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for aspect in ("both", "16:9", "9:16"):
                out_dir = Path(tmp) / f"run_{aspect.replace(':', 'x')}"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(CLI_SCRIPT),
                        "A misty bamboo forest with a glowing lantern bridge",
                        "--title",
                        "BAMBOO MIST",
                        "--aspect",
                        aspect,
                        "--dry-run",
                        "-o",
                        str(out_dir),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertEqual(proc.returncode, 0)
                plan_path = out_dir / "scene.json"
                self.assertTrue(plan_path.exists(), f"Missing scene.json for --aspect {aspect}")
                plan = json.loads(plan_path.read_text(encoding="utf-8"))
                layers = plan.get("layers", {})
                if aspect == "both":
                    self.assertIn("desktop", layers)
                    self.assertIn("mobile", layers)
                elif aspect == "16:9":
                    self.assertTrue("desktop" in layers or "layer_1a_day" in layers)
                elif aspect == "9:16":
                    self.assertTrue("mobile" in layers or "layer_1a_day" in layers)


if __name__ == "__main__":
    unittest.main()
