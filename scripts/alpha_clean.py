#!/usr/bin/env python3
"""
alpha_clean.py — Deterministic Alpha Audit, Chroma-Key Extraction & Edge De-Spill
Part of Parallax Banana 3 (layered-scroll-landing-studio).

Solves the #1 failure mode of one-shot AI parallax pipelines:
public image generation APIs frequently return opaque RGB PNGs (or fake
gray/white checkerboards) even when asked for a transparent background.

This module provides:
1. Native RGBA verification & stray-island cleanup.
2. Automatic chroma-key extraction (#00FF00 green or #FF00FF magenta) with
   soft HSV/Euclidean matte feathering and edge color de-spill.
3. Optional neural matting fallback via `rembg` when installed.
4. Spatial composition audits tailored to each parallax plane:
   - Layer 2 (Midground Ridge): verifies upper sky area stays clear.
   - Layer 3 (Hero Subject): verifies substantial transparent margin.
   - Layer 4 (Foreground Framing): verifies center viewport stays unobstructed.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal, Optional, Tuple

import numpy as np
from PIL import Image, ImageFilter


LayerRole = Literal["midground", "hero", "foreground", "generic"]
CleanMode = Literal["auto", "alpha-only", "chroma", "rembg"]


@dataclass
class AlphaAuditReport:
    path: str
    role: str
    width: int
    height: int
    mode: str
    transparent_pct: float
    semi_transparent_pct: float
    opaque_pct: float
    top_45_clear_pct: float
    center_50_clear_pct: float
    chroma_detected: Optional[str]
    action_taken: str
    status: Literal["PASS", "WARN", "FAIL"]
    notes: list[str]


def _classify_chroma_patch(patch_rgb: np.ndarray) -> Optional[Tuple[str, np.ndarray]]:
    """Classify a single uniform patch as chroma green, magenta, or blue."""
    if patch_rgb.size == 0:
        return None
    flat = patch_rgb.reshape(-1, 3).astype(np.float32)
    mean_c = flat.mean(axis=0)
    std_c = flat.std(axis=0).mean()
    if std_c > 28.0:
        return None
    r, g, b = mean_c
    if g > 140 and (g - max(r, b)) > 55:
        return ("green", mean_c)
    if r > 140 and b > 140 and (min(r, b) - g) > 55:
        return ("magenta", mean_c)
    if b > 150 and (b - max(r, g)) > 65:
        return ("blue", mean_c)
    return None


def detect_corner_chroma(rgb: np.ndarray) -> Optional[Tuple[str, np.ndarray]]:
    """
    Inspect 5 candidate patches (4 corners + center) so midground (opaque bottom
    corners) and foreground (opaque edge/corner framing, clear center) detect
    solid chroma screens reliably. Requires >= 15% total image coverage matching
    the detected chroma key to prevent false positives on scenic photos.
    """
    h, w, _ = rgb.shape
    if h < 4 or w < 4:
        return None
    patch = min(max(8, min(h, w) // 40), min(h, w) // 2)
    patch = max(1, patch)
    cy, cx = h // 2, w // 2
    candidates = [
        rgb[:patch, :patch],
        rgb[:patch, -patch:],
        rgb[-patch:, :patch],
        rgb[-patch:, -patch:],
        rgb[max(0, cy - patch):min(h, cy + patch), max(0, cx - patch):min(w, cx + patch)],
    ]

    matches: dict[str, list[np.ndarray]] = {}
    for cand in candidates:
        res = _classify_chroma_patch(cand)
        if res is not None:
            label, mean_c = res
            matches.setdefault(label, []).append(mean_c)

    if not matches:
        return None

    # Pick the chroma label with the most matching uniform patches
    best_label = max(matches.keys(), key=lambda k: len(matches[k]))
    mean_c = np.mean(matches[best_label], axis=0).astype(np.float32)

    # Confirm at least 15% of the image pixels are close to the detected chroma key
    rgb_f = rgb.astype(np.float32)
    dist = np.sqrt(
        (rgb_f[..., 0] - mean_c[0]) ** 2
        + (rgb_f[..., 1] - mean_c[1]) ** 2
        + (rgb_f[..., 2] - mean_c[2]) ** 2
    )
    if float((dist < 75.0).mean()) < 0.15:
        return None
    return (best_label, mean_c)


def chroma_key_and_despill(
    rgba: np.ndarray,
    key_label: str,
    key_rgb: np.ndarray,
    tolerance: float = 68.0,
    softness: float = 34.0,
) -> np.ndarray:
    """
    Remove a chroma-key backdrop with smooth anti-aliased edges and
    despill foreground boundary pixels so hair/foliage never show green/magenta halos.
    """
    if tolerance < 0.0:
        raise ValueError(f"tolerance must be >= 0 (got {tolerance})")
    if softness <= 0.0:
        raise ValueError(f"softness must be > 0 (got {softness})")

    out = rgba.astype(np.float32).copy()
    r, g, b, a = out[..., 0], out[..., 1], out[..., 2], out[..., 3]

    # Euclidean distance in RGB plus channel-dominance score
    dist = np.sqrt(
        (r - key_rgb[0]) ** 2 + (g - key_rgb[1]) ** 2 + (b - key_rgb[2]) ** 2
    )

    if key_label == "green":
        dominance = g - np.maximum(r, b)
        key_mask_strength = np.clip(
            (tolerance - dist) / max(softness, 1.0), 0.0, 1.0
        )
        # Boost removal where green clearly dominates and is close to key color
        dom_boost = np.clip((dominance - 22.0) / 48.0, 0.0, 1.0) * np.clip(
            (135.0 - dist) / 70.0, 0.0, 1.0
        )
        removal = np.maximum(key_mask_strength, dom_boost)
        # De-spill: clamp green channel on semi-transparent & edge pixels
        spill = np.maximum(0.0, g - np.maximum(r, b))
        edge_zone = (removal > 0.01) | (spill > 18.0)
        g = np.where(edge_zone, g - spill * 0.85, g)

    elif key_label == "magenta":
        dominance = np.minimum(r, b) - g
        key_mask_strength = np.clip(
            (tolerance - dist) / max(softness, 1.0), 0.0, 1.0
        )
        dom_boost = np.clip((dominance - 22.0) / 48.0, 0.0, 1.0) * np.clip(
            (135.0 - dist) / 70.0, 0.0, 1.0
        )
        removal = np.maximum(key_mask_strength, dom_boost)
        # De-spill magenta: pull R and B down toward G+neutral on edge pixels
        spill = np.maximum(0.0, np.minimum(r, b) - g)
        edge_zone = (removal > 0.01) | (spill > 18.0)
        r = np.where(edge_zone, r - spill * 0.65, r)
        b = np.where(edge_zone, b - spill * 0.65, b)

    else:  # blue
        dominance = b - np.maximum(r, g)
        key_mask_strength = np.clip(
            (tolerance - dist) / max(softness, 1.0), 0.0, 1.0
        )
        dom_boost = np.clip((dominance - 25.0) / 50.0, 0.0, 1.0) * np.clip(
            (135.0 - dist) / 70.0, 0.0, 1.0
        )
        removal = np.maximum(key_mask_strength, dom_boost)
        spill = np.maximum(0.0, b - np.maximum(r, g))
        edge_zone = (removal > 0.01) | (spill > 18.0)
        b = np.where(edge_zone, b - spill * 0.85, b)

    new_alpha = a * (1.0 - removal)
    # Clean near-zero alpha haze (< 10/255)
    new_alpha = np.where(new_alpha < 10.0, 0.0, new_alpha)

    out[..., 0] = np.clip(r, 0, 255)
    out[..., 1] = np.clip(g, 0, 255)
    out[..., 2] = np.clip(b, 0, 255)
    out[..., 3] = np.clip(new_alpha, 0, 255)

    # Gentle 0.5px alpha feather on boundaries to prevent harsh jagged aliasing
    pil_img = Image.fromarray(out.astype(np.uint8), mode="RGBA")
    alpha_ch = pil_img.getchannel("A")
    soft_alpha = alpha_ch.filter(ImageFilter.GaussianBlur(radius=0.5))
    # Preserve solid interior, soften only transitions
    a_orig = np.array(alpha_ch, dtype=np.float32)
    a_soft = np.array(soft_alpha, dtype=np.float32)
    a_final = np.where(a_orig > 245, a_orig, np.minimum(a_orig, a_soft))
    a_final = np.where(a_final < 8, 0, a_final)
    out[..., 3] = np.clip(a_final, 0, 255)
    return out.astype(np.uint8)


def run_rembg_fallback(img: Image.Image) -> Image.Image:
    """Optional neural background removal if `rembg` is installed."""
    try:
        from rembg import remove  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Opaque image without chroma key detected, and `rembg` is not installed. "
            "Install with `pip install rembg` or regenerate on a chroma green/magenta backdrop."
        ) from exc
    return remove(img).convert("RGBA")


def audit_rgba(
    rgba: np.ndarray,
    path: str,
    role: LayerRole,
    chroma_detected: Optional[str],
    action_taken: str,
) -> AlphaAuditReport:
    """Compute alpha coverage & spatial layout metrics for a parallax plane."""
    h, w, _ = rgba.shape
    if h == 0 or w == 0:
        raise ValueError(f"Cannot audit empty image: {path}")

    alpha = rgba[..., 3]
    total = float(h * w)

    transparent_pct = float((alpha < 12).sum()) / total * 100.0
    opaque_pct = float((alpha > 240).sum()) / total * 100.0
    semi_pct = max(0.0, 100.0 - transparent_pct - opaque_pct)

    # Top 45% sky clearance (critical for Layer 2 Midground so headline slides behind)
    top_end = max(1, int(h * 0.45))
    top_slice = alpha[:top_end, :]
    top_45_clear_pct = float((top_slice < 12).sum()) / float(max(1, top_slice.size)) * 100.0

    # Center 50% viewport clearance (critical for Layer 4 Foreground Framing)
    y0, y1 = int(h * 0.25), max(int(h * 0.25) + 1, int(h * 0.75))
    x0, x1 = int(w * 0.25), max(int(w * 0.25) + 1, int(w * 0.75))
    center_slice = alpha[y0:y1, x0:x1]
    center_50_clear_pct = (
        float((center_slice < 12).sum()) / float(max(1, center_slice.size)) * 100.0
    )

    notes: list[str] = []
    status: Literal["PASS", "WARN", "FAIL"] = "PASS"

    if transparent_pct < 20.0:
        status = "FAIL"
        notes.append(
            f"Only {transparent_pct:.1f}% transparent — background was likely not removed."
        )
    elif transparent_pct < 45.0:
        status = "WARN"
        notes.append(
            f"Transparent area is {transparent_pct:.1f}% (recommended >= 45% for clean parallax depth)."
        )

    if role == "midground" and top_45_clear_pct < 60.0:
        if status == "PASS":
            status = "WARN"
        notes.append(
            f"Midground upper sky is only {top_45_clear_pct:.1f}% clear (recommended >= 60% so display text can tuck behind)."
        )

    if role == "foreground" and center_50_clear_pct < 70.0:
        if status == "PASS":
            status = "WARN"
        notes.append(
            f"Foreground center viewport is only {center_50_clear_pct:.1f}% clear (recommended >= 70% so the hero isn't blocked)."
        )

    if not notes:
        notes.append("Clean RGBA transparency and composition confirmed.")

    return AlphaAuditReport(
        path=path,
        role=role,
        width=w,
        height=h,
        mode="RGBA",
        transparent_pct=round(transparent_pct, 2),
        semi_transparent_pct=round(semi_pct, 2),
        opaque_pct=round(opaque_pct, 2),
        top_45_clear_pct=round(top_45_clear_pct, 2),
        center_50_clear_pct=round(center_50_clear_pct, 2),
        chroma_detected=chroma_detected,
        action_taken=action_taken,
        status=status,
        notes=notes,
    )


def process_layer(
    input_path: Path,
    output_path: Optional[Path] = None,
    role: LayerRole = "generic",
    mode: CleanMode = "auto",
    tolerance: float = 68.0,
    softness: float = 34.0,
) -> AlphaAuditReport:
    """Inspect and optionally clean a parallax layer image, saving RGBA PNG."""
    if not input_path.exists():
        raise FileNotFoundError(f"Input layer image not found: {input_path}")
    if tolerance < 0.0:
        raise ValueError(f"tolerance must be >= 0 (got {tolerance})")
    if softness <= 0.0:
        raise ValueError(f"softness must be > 0 (got {softness})")

    with Image.open(input_path) as src_img:
        img = src_img.convert("RGBA")
        rgba = np.array(img)

    initial_transparent_pct = float((rgba[..., 3] < 12).sum()) / float(
        max(1, rgba.shape[0] * rgba.shape[1])
    ) * 100.0

    chroma = detect_corner_chroma(rgba[..., :3])
    chroma_label = chroma[0] if chroma else None
    action = "kept-native-rgba"

    if mode == "alpha-only":
        action = "audit-only"
    elif mode == "chroma":
        if chroma is None:
            # Force green key if explicitly requested
            chroma = ("green", np.array([0.0, 255.0, 0.0], dtype=np.float32))
            chroma_label = "green"
        rgba = chroma_key_and_despill(rgba, chroma[0], chroma[1], tolerance, softness)
        action = f"chroma-keyed-{chroma[0]}"
    elif mode == "rembg":
        img_clean = run_rembg_fallback(img)
        rgba = np.array(img_clean)
        action = "rembg-neural-matte"
    else:  # auto
        if initial_transparent_pct >= 25.0:
            # Already a true transparent PNG; clean micro alpha dust (< 8/255)
            rgba[..., 3] = np.where(rgba[..., 3] < 8, 0, rgba[..., 3])
            action = "kept-native-rgba"
        elif chroma is not None:
            rgba = chroma_key_and_despill(
                rgba, chroma[0], chroma[1], tolerance, softness
            )
            action = f"auto-chroma-keyed-{chroma[0]}"
        else:
            # Try rembg if installed, otherwise audit as-is and flag FAIL
            try:
                img_clean = run_rembg_fallback(img)
                rgba = np.array(img_clean)
                action = "auto-rembg-neural-matte"
            except RuntimeError:
                action = "opaque-no-chroma-detected"

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgba, mode="RGBA").save(output_path, format="PNG")

    return audit_rgba(
        rgba,
        path=str(output_path or input_path),
        role=role,
        chroma_detected=chroma_label,
        action_taken=action,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit and clean alpha transparency for Parallax Banana 3 layers."
    )
    parser.add_argument("input", type=Path, help="Input PNG/WebP layer image.")
    parser.add_argument(
        "-o", "--output", type=Path, default=None, help="Output RGBA PNG path."
    )
    parser.add_argument(
        "--role",
        choices=["midground", "hero", "foreground", "generic"],
        default="generic",
        help="Parallax plane role for spatial composition checks.",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "alpha-only", "chroma", "rembg"],
        default="auto",
        help="Alpha extraction strategy (default: auto).",
    )
    parser.add_argument("--tolerance", type=float, default=68.0)
    parser.add_argument("--softness", type=float, default=34.0)
    parser.add_argument("--json", action="store_true", help="Print JSON report.")
    args = parser.parse_args()

    report = process_layer(
        input_path=args.input,
        output_path=args.output,
        role=args.role,
        mode=args.mode,
        tolerance=args.tolerance,
        softness=args.softness,
    )

    if args.json:
        print(json.dumps(asdict(report), indent=2))
    else:
        print(
            f"[{report.status}] {report.path} ({report.width}x{report.height}) | "
            f"transparent={report.transparent_pct}% | top45={report.top_45_clear_pct}% | "
            f"center50={report.center_50_clear_pct}% | action={report.action_taken}"
        )
        for note in report.notes:
            print(f"  - {note}")

    return 0 if report.status != "FAIL" else 1


if __name__ == "__main__":
    sys.exit(main())
