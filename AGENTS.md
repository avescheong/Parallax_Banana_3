# AGENTS.md — Parallax Banana 3

When a user asks you to build or modify a parallax scroll banner in this repository:

1. Read `SKILL.md` first (and `agent.md` + `HANDOVER_CURRENT.md` if resuming workspace work).
2. Default to **10-layer dual-aspect generation (`--aspect both`)**: 5 independent `16:9` desktop planes + 5 conditioned `9:16` mobile planes so the responsive `matchMedia` auto-switcher frames cleanly on both computers and phones.
3. Never duplicate base64 strings inside HTML templates — always compile via `scripts/build_banner.py` so `const ASSETS = { desktop: {...}, mobile: {...} }` hydrates all `<img data-asset="...">` tags from a single dictionary.
4. Always run `scripts/alpha_clean.py` on all 6 transparent planes (Layers 2, 3, and 4 for both desktop and mobile) before compiling so opaque chroma backgrounds are cleanly stripped and de-spilled.
5. Maintain **MWG v1.0.4** compliance in `templates/studio_3act.html` and `templates/banner_only.html`: zero external CDN runtime scripts, `overflow-x: clip` (never `overflow: hidden` with `position: sticky`), `100svh`/`100dvh`, `fetchpriority="high"` on LCP backdrop, `content-visibility: auto`, `visibilitychange` + `IntersectionObserver` rAF/audio auto-pause, `prefers-reduced-motion` Calm Mode, `structuredClone`, and `event.isComposing`.
6. Verify zero unreplaced `{{PLACEHOLDER}}` tokens, run `python3 -m unittest discover -s tests -v`, and run `scripts/qa_capture_dual.py` (`1440×900` + `390×844`) before declaring done.
