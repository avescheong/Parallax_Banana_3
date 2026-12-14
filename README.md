# Parallax Banana 3

[![Live Showcase Hub](https://img.shields.io/badge/Live_Showcase-GitHub_Pages-f2c14e?style=for-the-badge)](https://avescheong.github.io/Parallax_Banana_3/)
[![CI](https://github.com/avescheong/Parallax_Banana_3/actions/workflows/ci.yml/badge.svg)](https://github.com/avescheong/Parallax_Banana_3/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/avescheong/Parallax_Banana_3/blob/main/colab/Parallax_Banana_3.ipynb)
[![License: MIT](https://img.shields.io/badge/License-MIT-52d1a0.svg)](LICENSE)

Create Scrollcraft-style **responsive 10-layer parallax scroll banners** (`16:9` desktop + `9:16` mobile auto-switching) with depth-interleaved typography, pixel-locked day-to-dusk lighting crossfades, live ambient particles, a **Live Day↔Dusk X-Ray Curtain Slider**, and an interactive **3D Drag-to-Orbit Layer Studio** — in **one shot**.

Powered by **Google Gemini (Nano Banana)** for cohesive dual-aspect art generation and a **hardened, deterministic Python compiler** (`alpha_clean.py` + `build_banner.py`) that guarantees clean RGBA transparency, Lanczos WebP optimization, **MWG v1.0.4** runtime compliance, XSS/CSS/path-traversal sanitization, and zero-CDN HTML output.

## About

**Parallax Banana 3** is an open-source, single-prompt parallax landing page engine and showcase suite. It turns a single scene description (and optional character or product reference) into a responsive 10-layer `16:9` desktop + `9:16` mobile web experience—supporting both **3-Act Studio banners** (with Day↔Dusk X-Ray Curtain and 3D Drag-to-Orbit Layer Inspector) and **multi-chapter product scroll journeys** such as *Hero Kai & the Eleven Spells of Kindness*.

By separating **creative generation** (Google Gemini / Nano Banana) from **deterministic engineering** (alpha extraction, Lanczos WebP sizing, input sanitization, and zero-CDN HTML compilation), every generated page ships ready to drop onto GitHub Pages, Netlify, or any static host.

- **Explore the Live Hub:** [https://avescheong.github.io/Parallax_Banana_3/](https://avescheong.github.io/Parallax_Banana_3/)
- **Aves Cheong Ecosystem Hub:** [https://avescheong.github.io/GitHub_Aves_Cheong/](https://avescheong.github.io/GitHub_Aves_Cheong/)

## Why Parallax Banana 3 Works in One Shot

Raw AI prompts usually fail on parallax banners because image APIs return opaque backgrounds, mismatched lighting between frames, broken phone framing when cropping `16:9` to `9:16`, or bloated base64 HTML. Parallax Banana 3 separates **creative generation** from **deterministic engineering**:

1. **Dual-Aspect Art Director Pass (`scene.json`)**: Expands a single sentence into **10 independent planes** by default (`--aspect both`): 5 landscape `16:9` desktop plates plus 5 portrait `9:16` mobile plates conditioned on the desktop plates for consistent art direction and zero subject drift.
2. **Pixel-Locked Lighting Edit**: Generates Layer 1B via image-to-image editing of Layer 1A in both aspects so morning-to-twilight (or rain-to-midnight) crossfades align pixel-for-pixel.
3. **Guaranteed Transparency (`scripts/alpha_clean.py`)**: Detects native RGBA or strips auto-selected chroma green/magenta backdrops with edge de-spill and audits >45% transparent coverage + spatial clear zones across all 6 transparent planes (`midground`, `hero`, `foreground` × desktop & mobile).
4. **Hardened MWG v1.0.4 Compiler (`scripts/build_banner.py`)**: Converts all 10 planes to Lanczos WebP (`desktop`: `1600×900` / `1440×810`, `mobile`: `900×1600` / `810×1440`), sanitizes HTML/script-tag/CSS/URL/slug inputs, and builds **both**:
   - `dist/single/<slug>.html` — self-contained single-file app (~2.5–3.1 MB, deduplicated `ASSETS` dictionary, zero external CDN dependencies)
   - `dist/split/` — lightweight production folder (`index.html` ~63 KB for 3-Act Studio / ~11 KB for Banner-Only + `assets/desktop/*.webp` + `assets/mobile/*.webp`) ready for GitHub Pages or Netlify.
5. **Automatic Responsive Switching & MWG v1.0.4 Guardrails**: Uses `matchMedia("(orientation: portrait), (max-width: 768px)")` to swap native `16:9` and `9:16` planes seamlessly on desktop and phone, plus manual Desktop/Mobile preview toggles in Acts II & III, `overflow-x: clip`, `100svh`/`100dvh`, `fetchpriority="high"`, `content-visibility: auto`, `visibilitychange` + `IntersectionObserver` rAF/audio auto-pause, and `prefers-reduced-motion` Calm Mode.

## Live Showcase Gallery (3 Live Demos)

All demos ship unpacked and GitHub Pages-ready under `examples/`, linked from the [Live Showcase Hub](https://avescheong.github.io/Parallax_Banana_3/):

| Showcase | Live Demo | Genre & Palette | Day → Dusk Lighting | Hero Subject (Z=4) | Particle Engine (Z=5) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`examples/eleven-spells-of-kindness/`** *(Main Flagship)* | [Launch Demo](https://avescheong.github.io/Parallax_Banana_3/examples/eleven-spells-of-kindness/) | 13-Chapter v5.5 Modular Architecture | 13 Per-Chapter Day → Dusk Transitions | 82 Verified WebP Plates (60 16:9 + 22 9:16) | 3D Tilt, Spotlight, Gyro & Biome Audio |
| **`examples/hero-kai-pythonia/`** | [Launch Demo](https://avescheong.github.io/Parallax_Banana_3/examples/hero-kai-pythonia/) | Sunlit Anime Watercolor Fantasy | Emerald Morning → Firefly Twilight | Zero-Drift Hero Kai (4.0H Canon) | Pollen → Fireflies |
| **`examples/neon-kyoto-alley/`** | [Launch Demo](https://avescheong.github.io/Parallax_Banana_3/examples/neon-kyoto-alley/) | Rainy Cyber-Watercolor Nocturne | Blue-Hour Rain → Midnight Neon Lanterns | Calico Lantern Cat on Cobblestone Bridge | Rain → Neon Sparks |

- **Hero Kai · Scrolls of Pythonia (13-Chapter v5.5 Modular) — Main Flagship ([Live](https://avescheong.github.io/Parallax_Banana_3/examples/eleven-spells-of-kindness/) · [`examples/eleven-spells-of-kindness/index.html`](examples/eleven-spells-of-kindness/index.html)):** Zero-build modular architecture (`10 KB` HTML shell + split `css/` & `js/`) featuring 82 verified WebP layers (`60` Desktop `16:9` + `22` Portrait `9:16`), 3D mouse/gyro tilt & cursor spotlight, procedural Web Audio biome synth, bilingual EN / 繁中 UI, an Act 2 Dual-Aspect 3D Orbit Studio, and an Act 3 82-Layer Lightbox Atlas.
- **Hero Kai · Scrolls of Pythonia ([Live](https://avescheong.github.io/Parallax_Banana_3/examples/hero-kai-pythonia/) · [`examples/hero-kai-pythonia/index.html`](examples/hero-kai-pythonia/index.html)):** Sunlit valley 10-layer demo with interleaved `PYTHONIA` headline tucking behind a stone bridge ridge (`Z=3`), Hero Kai (`Z=4`), sun-dappled oak & fern foreground (`Z=6`), plus the Live Morning↔Twilight X-Ray Curtain Slider and 3D Drag-to-Orbit Exploded Layer Studio.
- **Neon Kyoto Rain · Lantern Cat Alley ([Live](https://avescheong.github.io/Parallax_Banana_3/examples/neon-kyoto-alley/) · [`examples/neon-kyoto-alley/index.html`](examples/neon-kyoto-alley/index.html)):** Moody nocturnal rain showcase proving clean alpha extraction (`6/6` native RGBA pass) on wet cobblestone midground (`Z=3`), Calico Lantern Cat (`Z=4`), and rain-beaded crimson autumn maple & glowing red paper lantern framing (`Z=6`).

## Quickstart (3 Ways to Run in One Shot)

### Option 1: 1-Command CLI (Gemini / Nano Banana API)

```bash
git clone https://github.com/avescheong/Parallax_Banana_3.git
cd Parallax_Banana_3
pip install -r requirements.txt

export GEMINI_API_KEY="your-gemini-api-key"

# Generate a brand-new 10-layer dual-aspect (16:9 + 9:16) parallax banner + 3D Studio
python parallax_banana.py "A misty bamboo forest with a glowing lantern bridge" \
  --title "BAMBOO MIST" \
  --style "Studio Ghibli hand-painted watercolor" \
  --aspect both
```

Lock a specific character, mascot, or product into Layer 3:

```bash
python parallax_banana.py "Hero Kai overlooking the emerald valley of Pythonia" \
  --character-ref ./character_turnaround.jpg \
  --title "PYTHONIA" \
  --aspect both \
  --template studio
```

Useful CLI flags:
- `--aspect both|16:9|9:16` — `both` (default) builds independent 10-layer responsive banners; choose `16:9` or `9:16` for single-aspect 5-layer builds.
- `--template studio|banner` — `studio` (3-Act + X-Ray Curtain + 3D Layer Studio) or `banner` (clean menu-free drop-in hero section).
- `--mode both|single|split` — build standalone single-file HTML, split-asset GitHub Pages folder, or both.
- `--resume` — checkpoint-safe recovery: reuses existing valid `raw_layers/*.png` plates and `scene.json` if a run was interrupted by rate limits or network drops.
- `--dry-run` — preview the generated `scene.json` plan and prompt chain without calling the image API.
- `--rebuild-only path/to/scene.json` — skip generation and deterministically recompile existing layers.

### Option 2: AI Coding Agent One-Shot (Gemini / Antigravity / Cursor / Claude Code)

This repo ships with `SKILL.md` and `AGENTS.md` at the root. Open the repo in your AI agent and prompt:

> *"Use SKILL.md to create a dual-aspect 10-layer parallax scroll banner of a rainy neon Kyoto alley with a lantern cat mascot."*

Your agent will generate all 10 layers (`16:9` + `9:16`), run `scripts/alpha_clean.py` across all 6 transparent planes, and compile `dist/single/` + `dist/split/` via `scripts/build_banner.py`.

### Option 3: Zero-Install Google Colab Notebook

Open [`colab/Parallax_Banana_3.ipynb`](https://colab.research.google.com/github/avescheong/Parallax_Banana_3/blob/main/colab/Parallax_Banana_3.ipynb) in Google Colab, paste your Gemini API key, pick `both` (`16:9` + `9:16`), type one sentence, and download the compiled single-file HTML + GitHub Pages bundle directly to your device.

## Repository Structure

```text
Parallax_Banana_3/
├── .github/workflows/ci.yml        # Automated py_compile, unittest & rebuild smoke CI
├── README.md
├── LICENSE                         # MIT License
├── index.html                      # GitHub Pages live showcase hub
├── SKILL.md                        # Portable AI Agent Skill (10-layer dual-aspect)
├── AGENTS.md                       # Auto-rules for coding agents
├── agent.md                        # Workspace continuity router
├── HANDOVER_CURRENT.md             # Single rolling handover file
├── parallax_banana.py              # 1-command CLI (Prompt -> 10 Layers -> Responsive HTML + --resume)
├── requirements.txt
├── scripts/
│   ├── alpha_clean.py              # Chroma-key extraction, edge de-spill & RGBA audit
│   ├── build_banner.py             # Dual-aspect Lanczos WebP optimizer & hardened MWG HTML compiler
│   └── qa_capture_dual.py          # Headless Chromium desktop + mobile visual QA capture
├── templates/
│   ├── studio_3act.html            # MWG v1.0.4 3-Act Scrollcraft + X-Ray Curtain + 3D Orbit Studio
│   └── banner_only.html            # MWG v1.0.4 clean menu-free drop-in scroll banner
├── tests/
│   └── test_pipeline.py            # 11 automated tests (chroma, 5L/10L compiler, dry-run, XSS/traversal hardening)
├── colab/
│   └── Parallax_Banana_3.ipynb     # 1-click browser generator (both / 16:9 / 9:16)
└── examples/
    ├── hero-kai-pythonia/          # Flagship #1: Sunlit Fantasy 10-layer demo (GitHub Pages ready)
    │   ├── index.html
    │   ├── scene.json
    │   └── assets/{desktop,mobile}/*.webp
    ├── neon-kyoto-alley/           # Showcase #2: Rainy Cyber-Watercolor 10-layer demo (GitHub Pages ready)
    │   ├── index.html
    │   ├── scene.json
    │   └── assets/{desktop,mobile}/*.webp
    └── eleven-spells-of-kindness/  # Main Flagship: v5.5 Modular 13-chapter showcase (82 WebP layers)
        ├── index.html
        ├── README.md
        ├── css/
        ├── js/
        ├── assets/*.webp
        └── scripts/verify_studio.js
```

## Rebuilding, Testing & Visual QA

Compile your own custom 10-layer (or legacy 5-layer) `scene.json` deterministically without calling any API:

```bash
python3 scripts/build_banner.py path/to/scene.json -o dist --template studio --mode both
```

Run the automated pipeline, chroma-key, and security hardening test suite (**11/11 tests**):

```bash
python3 -m unittest discover -s tests -v
```

Run dual-viewport (`1440×900` desktop + `390×844` mobile) headless Chromium visual QA (pass `--allow-single-aspect` for legacy 5-layer builds):

```bash
python3 scripts/qa_capture_dual.py examples/hero-kai-pythonia/index.html -o qa_kai
python3 scripts/qa_capture_dual.py examples/neon-kyoto-alley/index.html -o qa_kyoto
```

## License

MIT — free to fork, remix, and deploy on GitHub Pages or Netlify.
