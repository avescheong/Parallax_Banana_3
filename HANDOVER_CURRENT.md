# HANDOVER_CURRENT — Parallax Banana 3

- **Updated:** 2026-12-12 (MYT)
- **Workspace:** `Parallax Banana 3` (`Google Drive SSOT (private)`)
- **Packaging Rule:** **UNZIPPED** until user explicitly approves final release. Archive superseded Drive files into `99_Archive/`.
- **Continuity Rule (`agent.md`):** Maintain this single handover file and recommend 3 next steps after every task.

## Current Verified State (v2.8 — Final Audit Passed & GitHub Release Plumbing Complete)

### 1. Final Repo Audit (`v2.8`)
- **Zero Issues:** 0 secrets/API keys, 0 unreplaced `{{PLACEHOLDER}}` tokens, 100% valid JSON/ipynb, 100% clean `py_compile`.
- **Unit Tests:** `python3 -m unittest discover -s tests -v` — **11/11 PASS** (chroma, 5L/10L compiler, dry-run, XSS/CSS/slug/URL hardening, `particleMode` presets).
- **Dual-Viewport Chromium QA:** Both `examples/hero-kai-pythonia/index.html` AND `examples/neon-kyoto-alley/index.html` passed `qa_capture_dual.py` (`all_passed: true`, 0 console/page errors, `overflow_x: false` on `1440×900` & `390×844`), and root `index.html` hub verified cleanly across desktop + mobile.

### 2. GitHub Release Plumbing (`v2.8`)
- **`LICENSE`:** MIT License (2026 Aves Cheong · Parallax Banana 3).
- **`.gitignore`:** Python caches, local `output/`/`dist/`/`qa_out/`, `.env`, OS/IDE metadata.
- **`.github/workflows/ci.yml`:** GitHub Actions CI running `py_compile`, `11/11` unit tests, and cold-start `--rebuild-only` smoke checks on both live 10-layer demos on every push/PR.
- **`index.html` (Root Showcase Hub):** Zero-CDN MWG v1.0.4 GitHub Pages landing page linking `examples/hero-kai-pythonia/index.html` and `examples/neon-kyoto-alley/index.html` with live WebP thumbnails and 1-click CLI copy.

### 3. Core Engine & Live Showcases (`v2.5–v2.7`)
- **Hardened Python Pipeline:** `parallax_banana.py` (`--resume`, schema validation, jittered backoff, `--character-ref` preflight), `scripts/alpha_clean.py`, `scripts/build_banner.py` (XSS/CSS/slug/URL sanitization), `scripts/qa_capture_dual.py`, `colab/Parallax_Banana_3.ipynb`.
- **4-Preset Particle Engine:** `pollen-to-fireflies`, `rain-to-neon`, `snow-to-embers`, `petals-to-sparks` wired across `templates/studio_3act.html` & `templates/banner_only.html`.

## Next Recommended Steps
1. **Final Sign-Off & GitHub Push:** Push the repository to `https://github.com/avescheong/Parallax_Banana_3` and enable GitHub Pages on `main` (root `/`) so `index.html` and both live demos go live immediately.
2. **Optional Release ZIP Archive:** Once GitHub push is confirmed, package a versioned `parallax-banana-3-v1.0.zip` release archive in Drive if you want a portable snapshot.
3. **Live API Smoke Test (`--aspect both`):** Run one end-to-end live Gemini API call (locally or in Colab) on a fresh prompt to showcase a 3rd community-created banner in the gallery.
