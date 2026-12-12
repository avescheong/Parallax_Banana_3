---
name: parallax-banana-3
description: One-shot generator for responsive 10-layer (16:9 desktop + 9:16 mobile) Scrollcraft-style multi-plane parallax scroll banners with depth-interleaved typography, pixel-locked day-to-dusk crossfades, live ambient particles, MWG v1.0.4 compliance, and an interactive 3D Exploded Layer Studio.
---

# Parallax Banana 3 — One-Shot Dual-Aspect Agent Skill

Follow these exact steps whenever a user asks to create a multi-plane parallax scroll banner from a one-line prompt (with optional character/product reference image).

## Step 1: Plan the 10 Cohesive Dual-Aspect Planes (`--aspect both` default)

Create a `scene.json` with one unified art style (100% text-free, zero watermarks) and two aspect groups: `layers.desktop` (`16:9`) and `layers.mobile` (`9:16`). (Flat 5-layer `layers` remains supported for single-aspect builds.)

### Desktop (`16:9`) — 5 Landscape Planes
1. **Layer 1A (`desktop/layer_1a_day`, opaque `16:9`):** Wide scenic vista. Upper 50% MUST be calm, uncluttered sky so display typography reads cleanly.
2. **Layer 1B (`desktop/layer_1b_dusk`, opaque `16:9`):** Image-to-image relight of Desktop 1A into a contrasting atmosphere (Golden Hour or Twilight). Keep every silhouette and horizon line pixel-for-pixel identical.
3. **Layer 2 (`desktop/layer_2_midground`, transparent RGBA `16:9`):** Isolated terrain/ridge/bridge occupying ONLY the bottom 45% of the frame. Upper 55% completely transparent so the headline slides behind it.
4. **Layer 3 (`desktop/layer_3_hero`, transparent RGBA `16:9`):** Focal subject positioned slightly right of center (~58% horizontal width) on transparent background (or flat chroma backdrop if the image tool outputs opaque RGB). Zero sky, zero ground shadow rectangle.
5. **Layer 4 (`desktop/layer_4_foreground`, transparent RGBA `16:9`):** Corner and bottom-edge botanical/architectural framing hugging ONLY the outer edges and bottom 15%. Center 75% completely empty.

### Mobile (`9:16`) — 5 Portrait Planes (Conditioned on Desktop Plates)
Generate 5 dedicated vertical `9:16` plates using each corresponding Desktop `16:9` plate (plus character reference for Layer 3) as visual conditioning so palette, brushwork, and character identity remain zero-drift while reframing natively for phones:
1. **Layer 1A (`mobile/layer_1a_day`, opaque `9:16`):** Tall sky upper 52% for stacked mobile headline; horizon lower.
2. **Layer 1B (`mobile/layer_1b_dusk`, opaque `9:16`):** Pixel-locked image-to-image relight of Mobile 1A.
3. **Layer 2 (`mobile/layer_2_midground`, transparent RGBA `9:16`):** Bottom 45% ridge/bridge; upper 55% completely clear.
4. **Layer 3 (`mobile/layer_3_hero`, transparent RGBA `9:16`):** Centered hero occupying lower-middle third so upper sky remains clear for typography.
5. **Layer 4 (`mobile/layer_4_foreground`, transparent RGBA `9:16`):** Corner and bottom-edge framing leaving center 50%+ completely unobstructed.

## Step 2: Audit & Clean Alpha Transparency (All 6 Transparent Planes)

Run the deterministic alpha auditor on Layers 2, 3, and 4 for both `desktop` and `mobile`:

```bash
for aspect in desktop mobile; do
  python3 scripts/alpha_clean.py raw_layers/${aspect}/layer_2_midground.png -o cleaned/${aspect}/l2.png --role midground
  python3 scripts/alpha_clean.py raw_layers/${aspect}/layer_3_hero.png -o cleaned/${aspect}/l3.png --role hero
  python3 scripts/alpha_clean.py raw_layers/${aspect}/layer_4_foreground.png -o cleaned/${aspect}/l4.png --role foreground
done
```

Ensure every plane passes (`transparent_pct >= 45%`, `midground` `top_45_clear_pct >= 60%`, `foreground` `center_50_clear_pct >= 70%`).

## Step 3: Compile Responsive WebP + MWG v1.0.4 HTML Outputs

Never hand-code duplicate base64 strings. Compile deterministically using `scripts/build_banner.py`:

```bash
python3 scripts/build_banner.py scene.json -o dist --template studio --mode both
```

- Use `--template banner` if the user requested a clean menu-free hero banner.
- Output includes responsive `matchMedia("(orientation: portrait), (max-width: 768px)")` auto-switching and MWG v1.0.4 guardrails (`overflow-x: clip`, `100svh`/`100dvh`, `fetchpriority="high"`, `content-visibility: auto`, `visibilitychange` + `IntersectionObserver` pause, `prefers-reduced-motion` Calm Mode).
- Deliver `dist/single/<slug>.html` for single-file sharing and `dist/split/` (`index.html` + `assets/desktop/*.webp` + `assets/mobile/*.webp`) for GitHub Pages / Netlify deployment.

## Step 4: Verify Before Delivery

```bash
python3 -m unittest discover -s tests -v
python3 scripts/qa_capture_dual.py dist/split/index.html -o qa_out
```

Confirm 0 console/runtime errors, 0 horizontal overflow on both `1440×900` and `390×844`, and visually inspect the captured `0% / 50% / 100%` scroll frames.
