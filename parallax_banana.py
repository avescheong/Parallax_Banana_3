#!/usr/bin/env python3
"""
parallax_banana.py — One-Shot Dual-Aspect (16:9 + 9:16) Multi-Plane Parallax Generator
Powered by Google Gemini (Nano Banana Image Generation) + deterministic MWG v1.0.4 compiler.

Generates a fully independent 10-layer responsive bundle in ONE command:
  - 5 Desktop 16:9 plates (Layer 1A Day, 1B Pixel-Locked Dusk, 2 Midground, 3 Hero, 4 Foreground)
  - 5 Mobile  9:16 plates (conditioned on the 16:9 plates so both screens share the exact same world!)
  - Auto-switching responsive HTML (computer 16:9 <-> handphone 9:16) with 3D Exploded Layer Studio.

Usage:
    export GEMINI_API_KEY="your-api-key"
    python parallax_banana.py "A sunlit emerald fantasy valley with a young explorer on a stone bridge" \
        --title "PYTHONIA" \
        --style "Studio Ghibli hand-painted watercolor" \
        --aspect both
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import json
import os
import random
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPTS_SUBDIR = SCRIPT_DIR / "scripts"
if str(SCRIPTS_SUBDIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_SUBDIR))

import build_banner  # noqa: E402


DEFAULT_TEXT_MODEL = "gemini-2.5-flash"
DEFAULT_IMAGE_MODEL = "gemini-2.5-flash-image"
REQUIRED_PROMPT_KEYS = (
    "layer_1a_day",
    "layer_1b_dusk_edit",
    "layer_2_midground",
    "layer_3_hero",
    "layer_4_foreground",
)


ART_DIRECTOR_SYSTEM_PROMPT = """You are a senior art director for dual-aspect (16:9 Desktop + 9:16 Mobile) Scrollcraft parallax web banners.
Given a user's one-line scene idea, return ONLY a valid JSON object (no markdown fences) describing a cohesive 10-layer parallax scene (5 Desktop 16:9 + 5 Mobile 9:16).

STRICT SPATIAL RULES:
1. Every layer across both aspects must share ONE unified art style and lighting direction, 100% text-free, no logos, no watermarks.
2. Desktop Layer 1A: Wide 16:9 panoramic vista. Upper 50% MUST be calm uncluttered sky for display typography.
3. Layer 1B dusk edit: Short image-to-image relighting instruction keeping camera, horizon, and geometry pixel-for-pixel identical.
4. Desktop Layer 2: Midground terrain/bridge occupying ONLY the bottom 45% of 16:9; upper 55% empty chroma backdrop.
5. Desktop Layer 3: Focal hero subject positioned slightly right of center (~58% width, ~72% height) on chroma backdrop.
6. Desktop Layer 4: Outer corner & bottom-15% framing elements; center 75% completely empty chroma backdrop.
7. Mobile 9:16 prompts recompose the exact same world into tall vertical 9:16 framing:
   - Mobile 1A: Tall uncluttered upper 48% sky for vertical title, valley/landmarks in lower half.
   - Mobile 2: Terrain/bridge occupying ONLY the bottom 40% of 9:16; upper 60% empty chroma backdrop.
   - Mobile 3: Hero centered horizontally in lower-middle (~54% height) with generous headroom above for the title.
   - Mobile 4: Upper corners + thin side edges + bottom 14% framing; center 75% completely empty chroma backdrop.
8. Choose `chroma_color` as `"magenta"` (for green/nature scenes) or `"green"` (for magenta/purple/neon scenes).

Return this exact JSON schema:
{
  "slug": "kebab-case-slug",
  "title": "SHORT DISPLAY TITLE",
  "headline": "2-3 WORD HERO HEADLINE",
  "eyebrow": "SHORT UPPERCASE SUB-TAG",
  "subtitle": "One crisp evocative sentence under 18 words.",
  "art_style": "Detailed unified art style description",
  "chroma_color": "magenta" | "green",
  "particle_mode": "pollen-to-fireflies" | "rain-to-neon" | "snow-to-embers" | "petals-to-sparks",
  "palette": {
    "bg": "#0b1416",
    "surface": "#122126",
    "accent": "#f2c14e",
    "accent2": "#52d1a0",
    "ink": "#f4f7f5",
    "headline_day": "#fffdf7",
    "headline_dusk": "#ffd782"
  },
  "atmospheres": { "day": "Morning", "golden": "Golden Hour", "dusk": "Twilight" },
  "cues": [
    {"at": 0.14, "eyebrow": "01 · ...", "title": "...", "body": "1-2 short sentences."},
    {"at": 0.50, "eyebrow": "02 · ...", "title": "...", "body": "1-2 short sentences."},
    {"at": 0.84, "eyebrow": "03 · ...", "title": "...", "body": "1-2 short sentences."}
  ],
  "prompts": {
    "desktop": {
      "layer_1a_day": "...",
      "layer_1b_dusk_edit": "...",
      "layer_2_midground": "...",
      "layer_3_hero": "...",
      "layer_4_foreground": "..."
    },
    "mobile": {
      "layer_1a_day": "...",
      "layer_1b_dusk_edit": "...",
      "layer_2_midground": "...",
      "layer_3_hero": "...",
      "layer_4_foreground": "..."
    }
  }
}
"""


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:48] or "parallax-banner"


def chroma_instruction(chroma_color: str) -> str:
    if chroma_color == "magenta":
        return (
            "CRITICAL BACKGROUND LOCK: Place the isolated subject on a 100% flat, uniform, "
            "unlit pure chroma magenta (#FF00FF) studio screen background with zero gradients, "
            "zero shadows cast onto the magenta backdrop, zero sky, and zero floor rectangle."
        )
    return (
        "CRITICAL BACKGROUND LOCK: Place the isolated subject on a 100% flat, uniform, "
        "unlit pure chroma green (#00FF00) studio screen background with zero gradients, "
        "zero shadows cast onto the green backdrop, zero sky, and zero floor rectangle."
    )


def validate_character_ref(ref_path: Optional[Path]) -> Optional[Path]:
    """Fail fast before API calls if --character-ref is missing or unreadable."""
    if ref_path is None:
        return None
    resolved = ref_path.resolve()
    if not resolved.exists() or not resolved.is_file():
        raise FileNotFoundError(f"Character reference image not found: {ref_path}")
    try:
        with Image.open(resolved) as im:
            im.verify()
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Invalid or unreadable --character-ref image ({ref_path}): {exc}") from exc
    return resolved


def validate_plan_schema(plan: Any, aspect: str) -> Dict[str, Any]:
    """Ensure LLM art-director JSON contains all required aspect prompt keys."""
    if not isinstance(plan, dict):
        raise ValueError("Art-director response must be a JSON object.")
    prompts = plan.get("prompts")
    if not isinstance(prompts, dict):
        raise ValueError("Art-director JSON is missing `prompts` object.")

    required_aspects = []
    if aspect in ("both", "16:9"):
        required_aspects.append("desktop")
    if aspect in ("both", "9:16"):
        required_aspects.append("mobile")

    for asp in required_aspects:
        block = prompts.get(asp)
        if not isinstance(block, dict):
            raise ValueError(f"Art-director JSON is missing `prompts.{asp}`.")
        missing = [k for k in REQUIRED_PROMPT_KEYS if not isinstance(block.get(k), str) or not block[k].strip()]
        if missing:
            raise ValueError(f"Art-director JSON `prompts.{asp}` missing required keys: {missing}")
    return plan


def is_valid_image_file(path: Path) -> bool:
    if not path.exists() or path.stat().st_size == 0:
        return False
    try:
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:  # noqa: BLE001
        return False


def load_genai_client(api_key: Optional[str]):
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError(
            "Missing Gemini API key. Set GEMINI_API_KEY in your environment or pass --api-key."
        )
    try:
        from google import genai  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Missing `google-genai` package. Install with: pip install -r requirements.txt"
        ) from exc
    return genai.Client(api_key=key)


def plan_scene_with_gemini(
    client: Any,
    user_prompt: str,
    style: Optional[str],
    title: Optional[str],
    subtitle: Optional[str],
    chroma_override: str,
    text_model: str,
    has_character_ref: bool,
    aspect: str = "both",
    max_retries: int = 2,
) -> Dict[str, Any]:
    from google.genai import types  # type: ignore

    brief_parts = [f"Scene idea: {user_prompt}"]
    if style:
        brief_parts.append(f"Preferred art style: {style}")
    if title:
        brief_parts.append(f"Preferred display title/headline: {title}")
    if subtitle:
        brief_parts.append(f"Preferred subtitle: {subtitle}")
    if has_character_ref:
        brief_parts.append(
            "A character/subject reference image will be supplied for Layer 3 (both 16:9 and 9:16); keep Layer 3 prompts focused on pose, framing, and matching the reference image faithfully."
        )

    last_err: Optional[Exception] = None
    plan: Optional[Dict[str, Any]] = None
    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model=text_model,
                contents="\n".join(brief_parts),
                config=types.GenerateContentConfig(
                    system_instruction=ART_DIRECTOR_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    temperature=0.7,
                ),
            )
            raw_text = (getattr(response, "text", None) or "").strip()
            if not raw_text:
                raise ValueError("Empty response text from art-director model.")
            raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL)
            parsed = json.loads(raw_text)
            plan = validate_plan_schema(parsed, aspect)
            break
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < max_retries:
                wait_s = 1.5 * attempt + random.uniform(0.1, 0.5)
                print(
                    f"  [plan retry {attempt}/{max_retries}] {exc} (sleeping {wait_s:.1f}s)",
                    file=sys.stderr,
                )
                time.sleep(wait_s)

    if plan is None:
        raise RuntimeError(f"Failed to plan scene JSON after {max_retries} attempts: {last_err}")

    if title:
        plan["title"] = title
        plan["headline"] = title.upper()
    if subtitle:
        plan["subtitle"] = subtitle
    if chroma_override in ("green", "magenta"):
        plan["chroma_color"] = chroma_override
    if not plan.get("slug"):
        plan["slug"] = slugify(plan.get("title", user_prompt))

    return plan


def generate_single_image(
    client: Any,
    image_model: str,
    prompt: str,
    out_path: Path,
    aspect_ratio: str = "16:9",
    ref_images: Optional[List[Path]] = None,
    max_retries: int = 3,
    resume: bool = False,
) -> Path:
    if resume and is_valid_image_file(out_path):
        print(f"  [resume] Reusing existing {out_path}")
        return out_path

    from google.genai import types  # type: ignore

    contents: List[Any] = []
    if ref_images:
        for rp in ref_images:
            if rp and rp.exists():
                with Image.open(rp) as im:
                    contents.append(im.convert("RGB"))
    contents.append(prompt)

    last_err: Optional[Exception] = None
    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model=image_model,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                    image_config=types.ImageConfig(aspect_ratio=aspect_ratio),
                ),
            )
            for candidate in getattr(response, "candidates", []) or []:
                for part in getattr(candidate.content, "parts", []) or []:
                    inline = getattr(part, "inline_data", None)
                    if inline and getattr(inline, "data", None):
                        with Image.open(io.BytesIO(inline.data)) as img:
                            out_path.parent.mkdir(parents=True, exist_ok=True)
                            img.save(out_path, format="PNG")
                        return out_path
            raise RuntimeError(f"Model returned no image bytes for {out_path.name}")
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < max_retries:
                wait_s = (2.0 ** attempt) + random.uniform(0.1, 0.7)
                print(
                    f"  [retry {attempt}/{max_retries}] {out_path.name}: {exc} (sleeping {wait_s:.1f}s)",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
    raise RuntimeError(f"Failed to generate {out_path.name}: {last_err}")


def build_offline_dry_run_plan(
    user_prompt: str, style: Optional[str], title: Optional[str], chroma_override: str
) -> Dict[str, Any]:
    chosen_style = style or "Lush hand-painted anime watercolor and gouache storybook art"
    chosen_title = title or "PARALLAX BANANA"
    chroma = chroma_override if chroma_override in ("green", "magenta") else "magenta"

    def aspect_prompts(ratio_label: str, sky_pct: str, ridge_pct: str, hero_pos: str) -> Dict[str, str]:
        return {
            "layer_1a_day": (
                f"Panoramic {ratio_label} background vista for: {user_prompt}. Style: {chosen_style}. "
                f"Upper {sky_pct} is calm uncluttered sky for display typography. Zero characters, 100% text-free."
            ),
            "layer_1b_dusk_edit": (
                f"Relight this exact {ratio_label} scene into a luminous twilight / dusk mood with warm glowing lanterns "
                "and deep indigo-violet sky. Keep every silhouette, horizon, and architectural line pixel-for-pixel identical."
            ),
            "layer_2_midground": (
                f"Isolated {ratio_label} midground terrain ridge for: {user_prompt}. Style: {chosen_style}. "
                f"Terrain occupies ONLY the bottom {ridge_pct} of the frame; upper area completely empty. 100% text-free."
            ),
            "layer_3_hero": (
                f"Isolated {ratio_label} focal hero subject for: {user_prompt}. Style: {chosen_style}. "
                f"Positioned {hero_pos}. Zero sky, zero ground rectangle, 100% text-free."
            ),
            "layer_4_foreground": (
                f"Foreground {ratio_label} corner and bottom-edge botanical/architectural framing for: {user_prompt}. "
                f"Style: {chosen_style}. Center 75% completely empty. 100% text-free."
            ),
        }

    return {
        "slug": slugify(chosen_title),
        "title": chosen_title,
        "headline": chosen_title.upper(),
        "eyebrow": "PARALLAX BANANA 3 · DUAL-ASPECT 16:9 + 9:16",
        "subtitle": user_prompt,
        "art_style": chosen_style,
        "chroma_color": chroma,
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
        "atmospheres": {"day": "Morning", "golden": "Golden Hour", "dusk": "Twilight"},
        "prompts": {
            "desktop": aspect_prompts("16:9 landscape", "50%", "45%", "slightly right of center"),
            "mobile": aspect_prompts("9:16 portrait", "48%", "40%", "centered in lower-middle with generous sky above"),
        },
    }


def generate_aspect_batch(
    client: Any,
    image_model: str,
    aspect_name: str,
    aspect_ratio: str,
    prompts: Dict[str, str],
    out_dir: Path,
    chroma_lock: str,
    character_ref: Optional[Path],
    style_refs: Optional[Dict[str, Path]] = None,
    resume: bool = False,
) -> Dict[str, Path]:
    """Generate 4 planes in parallel, then pixel-locked Layer 1B from Layer 1A."""
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "layer_1a_day": out_dir / "layer_1a_day.png",
        "layer_1b_dusk": out_dir / "layer_1b_dusk.png",
        "layer_2_midground": out_dir / "layer_2_midground.png",
        "layer_3_hero": out_dir / "layer_3_hero.png",
        "layer_4_foreground": out_dir / "layer_4_foreground.png",
    }

    srefs = style_refs or {}
    hero_refs = [r for r in [character_ref, srefs.get("layer_3_hero")] if r is not None]

    jobs = [
        ("layer_1a_day", prompts["layer_1a_day"], files["layer_1a_day"], [srefs["layer_1a_day"]] if "layer_1a_day" in srefs else None),
        ("layer_2_midground", f"{prompts['layer_2_midground']} {chroma_lock}", files["layer_2_midground"], [srefs["layer_2_midground"]] if "layer_2_midground" in srefs else None),
        ("layer_3_hero", f"{prompts['layer_3_hero']} {chroma_lock}", files["layer_3_hero"], hero_refs or None),
        ("layer_4_foreground", f"{prompts['layer_4_foreground']} {chroma_lock}", files["layer_4_foreground"], [srefs["layer_4_foreground"]] if "layer_4_foreground" in srefs else None),
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = {
            pool.submit(
                generate_single_image, client, image_model, p, out, aspect_ratio, refs, 3, resume
            ): name
            for name, p, out, refs in jobs
        }
        for fut in concurrent.futures.as_completed(futs):
            name = futs[fut]
            out = fut.result()
            print(f"  [{aspect_name}] Ready {name} -> {out}")

    dusk_refs = [files["layer_1a_day"]]
    if "layer_1b_dusk" in srefs:
        dusk_refs.append(srefs["layer_1b_dusk"])

    generate_single_image(
        client=client,
        image_model=image_model,
        prompt=prompts["layer_1b_dusk_edit"],
        out_path=files["layer_1b_dusk"],
        aspect_ratio=aspect_ratio,
        ref_images=dusk_refs,
        resume=resume,
    )
    print(f"  [{aspect_name}] Ready pixel-locked layer_1b_dusk -> {files['layer_1b_dusk']}")
    return files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Parallax Banana 3 — One-Shot Dual-Aspect (16:9 + 9:16) Parallax Generator."
    )
    parser.add_argument("prompt", nargs="?", default="", help="One-line scene description.")
    parser.add_argument("--title", default=None, help="Hero display title / headline.")
    parser.add_argument("--subtitle", default=None, help="Short subtitle.")
    parser.add_argument("--style", default=None, help="Unified art style lock.")
    parser.add_argument("--character-ref", type=Path, default=None, help="Optional reference image for Layer 3.")
    parser.add_argument(
        "--aspect",
        choices=["both", "16:9", "9:16"],
        default="both",
        help="Generate 10-layer dual-aspect (both, default) or single aspect.",
    )
    parser.add_argument("--chroma-color", choices=["auto", "green", "magenta"], default="auto")
    parser.add_argument("--template", choices=["studio", "banner"], default="studio")
    parser.add_argument("--mode", choices=["both", "single", "split"], default="both")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path("output"))
    parser.add_argument("--text-model", default=DEFAULT_TEXT_MODEL)
    parser.add_argument("--image-model", default=DEFAULT_IMAGE_MODEL)
    parser.add_argument("--api-key", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse existing valid raw_layers PNGs and scene.json blueprint if present.",
    )
    parser.add_argument("--rebuild-only", type=Path, default=None)
    args = parser.parse_args()

    if args.rebuild_only:
        summary = build_banner.compile_banner(
            scene_path=args.rebuild_only,
            output_dir=args.output_dir / "dist",
            template_kind=args.template,
            mode=args.mode,
            auto_clean=True,
        )
        print(json.dumps(summary, indent=2))
        return 0

    if not args.prompt.strip():
        parser.error("Provide a scene prompt or pass --rebuild-only <scene.json>.")

    character_ref = validate_character_ref(args.character_ref)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = args.output_dir / "raw_layers"
    scene_path = args.output_dir / "scene.json"

    if args.dry_run:
        print(f"[1/4] Dry-run mode (aspect={args.aspect}): generating dual-aspect scene.json...")
        plan = build_offline_dry_run_plan(args.prompt, args.style, args.title, args.chroma_color)
        plan["layers"] = {}
        if args.aspect in ("both", "16:9"):
            plan["layers"]["desktop"] = {
                k: f"raw_layers/desktop/{k}.png"
                for k in ("layer_1a_day", "layer_1b_dusk", "layer_2_midground", "layer_3_hero", "layer_4_foreground")
            }
        if args.aspect in ("both", "9:16"):
            plan["layers"]["mobile"] = {
                k: f"raw_layers/mobile/{k}.png"
                for k in ("layer_1a_day", "layer_1b_dusk", "layer_2_midground", "layer_3_hero", "layer_4_foreground")
            }
        scene_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote dry-run blueprint to {scene_path}")
        return 0

    client = load_genai_client(args.api_key)
    if args.resume and scene_path.exists():
        print(f"[1/4] Resuming from existing blueprint: {scene_path}")
        plan = validate_plan_schema(json.loads(scene_path.read_text(encoding="utf-8")), args.aspect)
    else:
        print(f"[1/4] Planning dual-aspect art direction with {args.text_model}...")
        plan = plan_scene_with_gemini(
            client=client,
            user_prompt=args.prompt,
            style=args.style,
            title=args.title,
            subtitle=args.subtitle,
            chroma_override=args.chroma_color,
            text_model=args.text_model,
            has_character_ref=character_ref is not None,
            aspect=args.aspect,
        )
        plan["layers"] = {}
        scene_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")

    chroma_color = plan.get("chroma_color", "magenta")
    chroma_lock = chroma_instruction(chroma_color)
    plan.setdefault("layers", {})

    desktop_files: Optional[Dict[str, Path]] = None
    if args.aspect in ("both", "16:9"):
        print(f"[2/4] Generating 5 Desktop 16:9 plates with {args.image_model}...")
        desktop_files = generate_aspect_batch(
            client=client,
            image_model=args.image_model,
            aspect_name="desktop-16x9",
            aspect_ratio="16:9",
            prompts=plan["prompts"]["desktop"],
            out_dir=raw_dir / "desktop",
            chroma_lock=chroma_lock,
            character_ref=character_ref,
            resume=args.resume,
        )
        plan["layers"]["desktop"] = {
            k: v.relative_to(args.output_dir).as_posix() for k, v in desktop_files.items()
        }
        scene_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.aspect in ("both", "9:16"):
        print(f"[3/4] Generating 5 Mobile 9:16 plates conditioned on 16:9 world...")
        mobile_files = generate_aspect_batch(
            client=client,
            image_model=args.image_model,
            aspect_name="mobile-9x16",
            aspect_ratio="9:16",
            prompts=plan["prompts"]["mobile"],
            out_dir=raw_dir / "mobile",
            chroma_lock=chroma_lock,
            character_ref=character_ref,
            style_refs=desktop_files,
            resume=args.resume,
        )
        plan["layers"]["mobile"] = {
            k: v.relative_to(args.output_dir).as_posix() for k, v in mobile_files.items()
        }
        scene_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")

    print("[4/4] Auditing alpha, optimizing WebP, and compiling responsive MWG v1.0.4 HTML...")
    summary = build_banner.compile_banner(
        scene_path=scene_path,
        output_dir=args.output_dir / "dist",
        template_kind=args.template,
        mode=args.mode,
        auto_clean=True,
        clean_mode="auto",
    )
    print("\n=== DUAL-ASPECT BUILD COMPLETE ===")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
