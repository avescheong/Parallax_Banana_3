#!/usr/bin/env python3
"""
build_banner.py — Dual-Aspect (16:9 Desktop + 9:16 Mobile) WebP Optimizer & MWG v1.0.4 HTML Compiler
Part of Parallax Banana 3 (layered-scroll-landing-studio).

Supports BOTH:
- 10-layer Dual-Aspect `scene.json` (`layers.desktop` + `layers.mobile`) for true responsive
  auto-switching between computer (16:9) and handphone (9:16) with zero ugly cropping.
- Legacy 5-layer single-aspect `scene.json` (backward compatible).

Deterministically:
1. Audits & cleans RGBA transparency on all transparent planes (L2, L3, L4) via `alpha_clean.py`.
2. Converts desktop planes to Lanczos WebP (`1600x900` scenery/framing, `1440x810` hero)
   and mobile planes to Lanczos WebP (`900x1600` scenery/framing, `810x1440` hero).
3. Compiles BOTH:
   - `split/`: Production GitHub Pages / Netlify responsive bundle (`index.html` < 50 KB
     + `assets/desktop/*.webp` + `assets/mobile/*.webp`). Lazy-hydrates only the active orientation!
   - `single/`: Self-contained single-file responsive HTML with deduplicated `const ASSETS = { desktop, mobile }`.
4. Sanitizes HTML/CSS/JSON script injections, slug path traversal, and URL schemes.
5. Validates zero unreplaced `{{PLACEHOLDER}}` tokens and prints complete size + alpha audit metrics.
"""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Literal, Tuple

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import alpha_clean  # noqa: E402


REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_STUDIO_TEMPLATE = REPO_ROOT / "templates" / "studio_3act.html"
DEFAULT_BANNER_TEMPLATE = REPO_ROOT / "templates" / "banner_only.html"
DEFAULT_REPO_URL = "https://github.com/avescheong/Parallax_Banana_3"

CSS_COLOR_RE = re.compile(
    r"^(?:#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})"
    r"|(?:rgb|rgba|hsl|hsla)\(\s*[0-9.%\s,/+-]+\))$",
)

ASPECT_SPECS: Dict[str, Dict[str, Dict[str, Any]]] = {
    "desktop": {
        "bgDay": {
            "file_key": "layer_1a_day",
            "size": (1600, 900),
            "quality": 85,
            "alpha": False,
            "role": "generic",
            "webp_name": "layer_1a_day.webp",
        },
        "bgDusk": {
            "file_key": "layer_1b_dusk",
            "size": (1600, 900),
            "quality": 85,
            "alpha": False,
            "role": "generic",
            "webp_name": "layer_1b_dusk.webp",
        },
        "midground": {
            "file_key": "layer_2_midground",
            "size": (1600, 900),
            "quality": 84,
            "alpha": True,
            "role": "midground",
            "webp_name": "layer_2_midground.webp",
        },
        "hero": {
            "file_key": "layer_3_hero",
            "size": (1440, 810),
            "quality": 86,
            "alpha": True,
            "role": "hero",
            "webp_name": "layer_3_hero.webp",
        },
        "foreground": {
            "file_key": "layer_4_foreground",
            "size": (1600, 900),
            "quality": 83,
            "alpha": True,
            "role": "foreground",
            "webp_name": "layer_4_foreground.webp",
        },
    },
    "mobile": {
        "bgDay": {
            "file_key": "layer_1a_day",
            "size": (900, 1600),
            "quality": 84,
            "alpha": False,
            "role": "generic",
            "webp_name": "layer_1a_day.webp",
        },
        "bgDusk": {
            "file_key": "layer_1b_dusk",
            "size": (900, 1600),
            "quality": 84,
            "alpha": False,
            "role": "generic",
            "webp_name": "layer_1b_dusk.webp",
        },
        "midground": {
            "file_key": "layer_2_midground",
            "size": (900, 1600),
            "quality": 83,
            "alpha": True,
            "role": "midground",
            "webp_name": "layer_2_midground.webp",
        },
        "hero": {
            "file_key": "layer_3_hero",
            "size": (810, 1440),
            "quality": 85,
            "alpha": True,
            "role": "hero",
            "webp_name": "layer_3_hero.webp",
        },
        "foreground": {
            "file_key": "layer_4_foreground",
            "size": (900, 1600),
            "quality": 82,
            "alpha": True,
            "role": "foreground",
            "webp_name": "layer_4_foreground.webp",
        },
    },
}


def sanitize_slug(raw_slug: Any) -> str:
    """Restrict slug to safe filename characters (prevents path traversal)."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(raw_slug or "").strip()).strip("-_")
    return cleaned[:64] or "parallax-banana-banner"


def sanitize_css_color(value: Any, default: str) -> str:
    """Allow only valid hex/rgb/rgba/hsl/hsla color tokens to prevent CSS injection."""
    if not isinstance(value, str):
        return default
    candidate = value.strip()
    if CSS_COLOR_RE.match(candidate):
        return candidate
    return default


def sanitize_url(value: Any, default: str = DEFAULT_REPO_URL) -> str:
    """Allow only http:// or https:// URLs (blocks javascript:, data:, etc.)."""
    if not isinstance(value, str):
        return default
    candidate = value.strip()
    if candidate.startswith(("https://", "http://")):
        return candidate
    return default


def safe_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script> embedding (blocks </script> breakout)."""
    raw = json.dumps(obj, indent=2, ensure_ascii=False)
    return (
        raw.replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def resolve_layer_path(layers_map: Dict[str, Any], scene_dir: Path, file_key: str) -> Path:
    raw = layers_map.get(file_key)
    if not raw:
        raise KeyError(f"Missing `{file_key}` in scene.json layers block")
    p = Path(raw)
    if not p.is_absolute():
        p = (scene_dir / p).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Layer image not found for `{file_key}`: {p}")
    return p


def optimize_to_webp(
    src_path: Path,
    dest_path: Path,
    target_size: Tuple[int, int],
    quality: int,
    keep_alpha: bool,
) -> int:
    """Center-crop to target aspect if slightly off, Lanczos resize, save WebP (method=6)."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as raw_img:
        img = raw_img.convert("RGBA" if keep_alpha else "RGB")

    tw, th = target_size
    target_ratio = tw / th
    w, h = img.size
    cur_ratio = w / h
    if abs(cur_ratio - target_ratio) > 0.015:
        if cur_ratio > target_ratio:
            new_w = int(round(h * target_ratio))
            x0 = (w - new_w) // 2
            img = img.crop((x0, 0, x0 + new_w, h))
        else:
            new_h = int(round(w / target_ratio))
            y0 = (h - new_h) // 2
            img = img.crop((0, y0, w, y0 + new_h))

    if img.size != target_size:
        img = img.resize(target_size, Image.Resampling.LANCZOS)

    img.save(dest_path, format="WEBP", quality=quality, method=6)
    return dest_path.stat().st_size


def encode_webp_data_uri(webp_path: Path) -> str:
    raw = webp_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/webp;base64,{b64}"


def build_dual_assets_js(
    webp_map: Dict[str, Dict[str, Path]],
    mode: Literal["single", "split"],
    assets_rel: str = "assets",
) -> str:
    """
    Build deduplicated `const ASSETS = { desktop: {...}, mobile: {...} };`.
    - single mode: each WebP base64-inlined ONCE.
    - split mode: relative paths (`assets/desktop/...`, `assets/mobile/...`).
    """
    payload: Dict[str, Dict[str, str]] = {}
    for aspect, files in webp_map.items():
        payload[aspect] = {}
        for key, path in files.items():
            if mode == "single":
                payload[aspect][key] = encode_webp_data_uri(path)
            else:
                payload[aspect][key] = f"{assets_rel}/{aspect}/{path.name}"
    return safe_json_for_script(payload)


def validate_html(html_text: str, out_path: Path) -> None:
    leftovers = re.findall(r"\{\{[A-Z0-9_]+\}\}", html_text)
    if leftovers:
        raise ValueError(
            f"Unreplaced template placeholders in {out_path}: {sorted(set(leftovers))}"
        )
    if "const ASSETS =" not in html_text:
        raise ValueError(f"Missing `const ASSETS =` hydration block in {out_path}")
    if "const SCENE_CONFIG =" not in html_text:
        raise ValueError(f"Missing `const SCENE_CONFIG =` block in {out_path}")


def normalize_scene_config(scene: Dict[str, Any], has_mobile: bool) -> Dict[str, Any]:
    palette = scene.get("palette") if isinstance(scene.get("palette"), dict) else {}
    atmo = scene.get("atmospheres") if isinstance(scene.get("atmospheres"), dict) else {}
    cues = scene.get("cues") if isinstance(scene.get("cues"), list) else []
    layers_meta = scene.get("layer_cards") if isinstance(scene.get("layer_cards"), list) else []

    if not cues:
        cues = [
            {
                "at": 0.14,
                "eyebrow": "01 · INTERLEAVED DEPTH",
                "title": "The Horizon Awakens",
                "body": "Display typography sits at Z=2 so it slides cleanly behind the midground ridge at Z=3 on scroll.",
            },
            {
                "at": 0.50,
                "eyebrow": "02 · PIXEL-LOCKED DUSK",
                "title": "Twilight Crossfade",
                "body": "Layer 1B preserves every silhouette pixel-for-pixel while foreground cutouts grade in sync.",
            },
            {
                "at": 0.84,
                "eyebrow": "03 · DUAL-ASPECT CRAFT",
                "title": "16:9 + 9:16 Auto-Switch",
                "body": "Independent desktop and mobile plates swap automatically for crisp framing on computer and phone.",
            },
        ]

    if not layers_meta:
        layers_meta = [
            {
                "key": "bgDay",
                "z": "Z = 1",
                "name": "Layer 1A/1B · Background Plate",
                "tag": "Opaque 16:9 & 9:16 · Pixel-Locked Crossfade",
                "desc": "Wide scenic vista + tall mobile panorama with uncluttered upper sky and pixel-locked twilight relight.",
            },
            {
                "key": "midground",
                "z": "Z = 3",
                "name": "Layer 2 · Midground Ridge",
                "tag": "RGBA Transparent · Occludes Headline",
                "desc": "Isolated terrain in the lower 40–45% so editorial typography slips naturally behind it.",
            },
            {
                "key": "hero",
                "z": "Z = 4",
                "name": "Layer 3 · Hero Subject",
                "tag": "RGBA Transparent · Breathing Motion",
                "desc": "Dedicated desktop & mobile hero cutouts isolated on clean alpha with synchronized dusk grading.",
            },
            {
                "key": "foreground",
                "z": "Z = 6",
                "name": "Layer 4 · Foreground Framing",
                "tag": "RGBA Transparent · Fastest Parallax",
                "desc": "Edge-framing botanicals or architecture leaving the center 75% completely clear.",
            },
        ]

    return {
        "slug": sanitize_slug(scene.get("slug", "parallax-banana-banner")),
        "title": str(scene.get("title", "PARALLAX BANANA")),
        "headline": str(scene.get("headline", scene.get("title", "PARALLAX BANANA"))),
        "eyebrow": str(scene.get("eyebrow", "PARALLAX BANANA 3 · DUAL-ASPECT STUDIO")),
        "subtitle": str(
            scene.get(
                "subtitle",
                "Responsive 16:9 desktop + 9:16 mobile parallax with interleaved typography and pixel-locked lighting.",
            )
        ),
        "hasMobile": has_mobile,
        "particleMode": str(scene.get("particle_mode", "pollen-to-fireflies")),
        "palette": {
            "bg": sanitize_css_color(palette.get("bg"), "#0b1416"),
            "surface": sanitize_css_color(palette.get("surface"), "#122126"),
            "accent": sanitize_css_color(palette.get("accent"), "#f2c14e"),
            "accent2": sanitize_css_color(palette.get("accent2"), "#52d1a0"),
            "ink": sanitize_css_color(palette.get("ink"), "#f4f7f5"),
            "headlineDay": sanitize_css_color(palette.get("headline_day"), "#fffdf7"),
            "headlineDusk": sanitize_css_color(palette.get("headline_dusk"), "#ffd782"),
        },
        "atmospheres": {
            "day": str(atmo.get("day", "Morning")),
            "golden": str(atmo.get("golden", "Golden Hour")),
            "dusk": str(atmo.get("dusk", "Twilight")),
        },
        "cues": cues,
        "layerCards": layers_meta,
        "colophon": str(
            scene.get(
                "colophon",
                "Built in one shot with Parallax Banana 3 · Dual-Aspect 16:9 + 9:16 MWG v1.0.4 Engine.",
            )
        ),
        "repoUrl": sanitize_url(scene.get("repo_url"), DEFAULT_REPO_URL),
    }


def extract_aspect_layer_maps(raw_scene: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Support both dual-aspect `layers: {desktop, mobile}` and legacy flat `layers: {...}`."""
    layers = raw_scene.get("layers")
    if not isinstance(layers, dict) or not layers:
        raise ValueError("scene.json must contain a non-empty `layers` object.")
    if "desktop" in layers or "mobile" in layers:
        result: Dict[str, Dict[str, Any]] = {}
        if "desktop" in layers:
            if not isinstance(layers["desktop"], dict):
                raise ValueError("scene.json `layers.desktop` must be an object.")
            result["desktop"] = layers["desktop"]
        if "mobile" in layers:
            if not isinstance(layers["mobile"], dict):
                raise ValueError("scene.json `layers.mobile` must be an object.")
            result["mobile"] = layers["mobile"]
        return result
    # Legacy flat 5-layer format -> treat as desktop
    return {"desktop": layers}


def compile_banner(
    scene_path: Path,
    output_dir: Path,
    template_kind: Literal["studio", "banner"] = "studio",
    mode: Literal["single", "split", "both"] = "both",
    auto_clean: bool = True,
    clean_mode: alpha_clean.CleanMode = "auto",
) -> Dict[str, Any]:
    if not scene_path.exists():
        raise FileNotFoundError(f"Scene file not found: {scene_path}")

    scene_dir = scene_path.resolve().parent
    raw_scene = json.loads(scene_path.read_text(encoding="utf-8"))
    if not isinstance(raw_scene, dict):
        raise ValueError(f"scene.json root must be a JSON object: {scene_path}")

    aspect_maps = extract_aspect_layer_maps(raw_scene)
    has_mobile = "mobile" in aspect_maps
    cfg = normalize_scene_config(raw_scene, has_mobile=has_mobile)

    template_path = (
        DEFAULT_STUDIO_TEMPLATE if template_kind == "studio" else DEFAULT_BANNER_TEMPLATE
    )
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")
    template_html = template_path.read_text(encoding="utf-8")

    cleaned_dir = output_dir / "_cleaned_png"
    split_dir = output_dir / "split"
    single_dir = output_dir / "single"

    audit_results: Dict[str, Dict[str, Any]] = {}
    webp_map: Dict[str, Dict[str, Path]] = {}
    webp_sizes_kb: Dict[str, Dict[str, float]] = {}
    total_bytes = 0

    for aspect, lmap in aspect_maps.items():
        specs = ASPECT_SPECS[aspect]
        audit_results[aspect] = {}
        webp_map[aspect] = {}
        webp_sizes_kb[aspect] = {}
        aspect_assets_dir = split_dir / "assets" / aspect

        for key, spec in specs.items():
            src = resolve_layer_path(lmap, scene_dir, spec["file_key"])
            working_src = src

            if spec["alpha"]:
                cleaned_out = cleaned_dir / aspect / f"{spec['file_key']}_clean.png"
                report = alpha_clean.process_layer(
                    input_path=src,
                    output_path=cleaned_out if auto_clean else None,
                    role=spec["role"],
                    mode=clean_mode if auto_clean else "alpha-only",
                )
                audit_results[aspect][key] = {
                    "status": report.status,
                    "transparent_pct": report.transparent_pct,
                    "top_45_clear_pct": report.top_45_clear_pct,
                    "center_50_clear_pct": report.center_50_clear_pct,
                    "action": report.action_taken,
                }
                if report.status == "FAIL":
                    raise RuntimeError(
                        f"Alpha audit FAILED for {aspect}.{key} ({src}): {'; '.join(report.notes)}"
                    )
                if auto_clean:
                    working_src = cleaned_out

            webp_dest = aspect_assets_dir / spec["webp_name"]
            size_bytes = optimize_to_webp(
                src_path=working_src,
                dest_path=webp_dest,
                target_size=spec["size"],
                quality=spec["quality"],
                keep_alpha=spec["alpha"],
            )
            webp_map[aspect][key] = webp_dest
            webp_sizes_kb[aspect][key] = round(size_bytes / 1024.0, 1)
            total_bytes += size_bytes

    def render_html(build_mode: Literal["single", "split"]) -> str:
        assets_js = build_dual_assets_js(webp_map, build_mode)
        scene_js = safe_json_for_script(cfg)
        escaped_title = html_lib.escape(cfg["title"], quote=True)
        html = template_html
        html = html.replace("{{PAGE_TITLE}}", escaped_title)
        html = html.replace("{{BG_COLOR}}", cfg["palette"]["bg"])
        html = html.replace("{{SURFACE_COLOR}}", cfg["palette"]["surface"])
        html = html.replace("{{ACCENT_COLOR}}", cfg["palette"]["accent"])
        html = html.replace("{{ACCENT2_COLOR}}", cfg["palette"]["accent2"])
        html = html.replace("{{INK_COLOR}}", cfg["palette"]["ink"])
        html = html.replace("{{HEADLINE_DAY}}", cfg["palette"]["headlineDay"])
        html = html.replace("{{HEADLINE_DUSK}}", cfg["palette"]["headlineDusk"])
        html = html.replace("{{SCENE_CONFIG_JSON}}", scene_js)
        html = html.replace("{{ASSETS_JSON}}", assets_js)
        return html

    outputs: Dict[str, Any] = {}

    if mode in ("split", "both"):
        split_dir.mkdir(parents=True, exist_ok=True)
        split_html_path = split_dir / "index.html"
        split_html = render_html("split")
        validate_html(split_html, split_html_path)
        split_html_path.write_text(split_html, encoding="utf-8")
        outputs["split_html"] = str(split_html_path)
        outputs["split_html_kb"] = round(split_html_path.stat().st_size / 1024.0, 1)

    if mode in ("single", "both"):
        single_dir.mkdir(parents=True, exist_ok=True)
        single_html_path = single_dir / f"{cfg['slug']}.html"
        single_html = render_html("single")
        validate_html(single_html, single_html_path)
        single_html_path.write_text(single_html, encoding="utf-8")
        outputs["single_html"] = str(single_html_path)
        outputs["single_html_mb"] = round(
            single_html_path.stat().st_size / (1024.0 * 1024.0), 2
        )

    return {
        "slug": cfg["slug"],
        "template": template_kind,
        "aspects_built": list(aspect_maps.keys()),
        "webp_sizes_kb": webp_sizes_kb,
        "total_webp_kb": round(total_bytes / 1024.0, 1),
        "alpha_audit": audit_results,
        "outputs": outputs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Optimize Dual-Aspect (16:9 + 9:16) parallax layers to WebP and compile responsive HTML."
    )
    parser.add_argument("scene", type=Path, help="Path to scene.json")
    parser.add_argument(
        "-o", "--output-dir", type=Path, default=Path("dist"), help="Output directory"
    )
    parser.add_argument(
        "--template",
        choices=["studio", "banner"],
        default="studio",
        help="HTML template: full 3-Act studio or menu-free banner_only.",
    )
    parser.add_argument(
        "--mode",
        choices=["both", "single", "split"],
        default="both",
        help="Build single-file HTML, split-asset GitHub Pages folder, or both.",
    )
    parser.add_argument("--no-clean", action="store_true", help="Audit only.")
    parser.add_argument(
        "--clean-mode",
        choices=["auto", "alpha-only", "chroma", "rembg"],
        default="auto",
    )
    args = parser.parse_args()

    summary = compile_banner(
        scene_path=args.scene,
        output_dir=args.output_dir,
        template_kind=args.template,
        mode=args.mode,
        auto_clean=not args.no_clean,
        clean_mode=args.clean_mode,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
