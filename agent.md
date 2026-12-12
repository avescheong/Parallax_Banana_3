# agent.md — Parallax Banana 3 Continuity Router

**Workspace:** `Parallax Banana 3` (Google Drive SSOT)  
**Project:** `parallax-banana-3` — Open-source GitHub repository for one-shot Scrollcraft-style multi-plane parallax scroll banners powered by Google Gemini (Nano Banana) + deterministic Python WebP/HTML compiler.  
**Flagship Demo:** Hero Kai · Scrolls of Pythonia (Zero-Drift 4.0H Canon via `@pythonia-world-assets-sdk`).

## Mandatory Operating Rules

1. **Single Handover File:** Always read `HANDOVER_CURRENT.md` at session start and update `HANDOVER_CURRENT.md` in place after every milestone or structural change. Never create proliferating dated handover files in the root folder.
2. **Unzipped Working State:** Keep all repository files unpacked in their exact GitHub folder hierarchy (`scripts/`, `templates/`, `colab/`, `examples/`) during active audit and iteration. Do **not** package or upload a final release ZIP until the user explicitly confirms finalization.
3. **Archive, Never Delete:** Move superseded drafts or preliminary archives into `99_Archive/`.
4. **3 Next Steps Rule:** End every task response with **3 concrete, prioritized next steps** so the user can steer the next iteration effortlessly.
5. **Dual-Aspect Standard (In Design):** Both `16:9` (Desktop) and `9:16` (Mobile) versions are built together as first-class targets.

## Repository Folder Map

| Path | Role |
| --- | --- |
| `agent.md` | This continuity router (read first every session) |
| `HANDOVER_CURRENT.md` | Single live handover state, decisions, audit checklist & changelog |
| `parallax_banana.py` | 1-command CLI generator (Art Director JSON → 5/10 Nano Banana layers → Alpha Clean → WebP/HTML) |
| `scripts/alpha_clean.py` | Native RGBA check, auto chroma-key extraction + edge de-spill, spatial clearance audit |
| `scripts/build_banner.py` | Lanczos WebP optimizer & dual-target HTML compiler (`single` + `split`) |
| `templates/studio_3act.html` | Full 3-Act Scrollcraft engine + Atmosphere Switcher + 3D Exploded Layer Inspector |
| `templates/banner_only.html` | Clean menu-free drop-in scroll banner |
| `colab/Parallax_Banana_3.ipynb` | 1-click Google Colab generator for non-coders |
| `examples/hero-kai-pythonia/` | Live Hero Kai flagship demo (`index.html`, `scene.json`, `assets/*.webp`) |
| `README.md`, `SKILL.md`, `AGENTS.md` | GitHub docs + portable AI agent skill instructions |
| `99_Archive/` | Preliminary/superseded builds |
