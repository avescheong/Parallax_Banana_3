# Hero Kai · Scrolls of Pythonia — v5.5 Modular Standalone Architecture

Production-ready, zero-build-step modular HTML5 + CSS + JS package for the 13-Chapter Dual-Aspect (16:9 + 9:16) Bilingual Parallax Showcase.

## Architecture
- `index.html` — Lean semantic shell (~10 KB, zero inline CSS or JS)
- `css/tokens.css` — Design tokens, palette, typography & reset
- `css/layout.css` — Floating navigation bar, aspect/language/audio/gyro pills & 13-chapter rail
- `css/film.css` — Act 1 13-chapter pinned parallax, ±2° 3D tilt, spotlight bloom, cue cards & 9:16 portrait overrides
- `css/studio.css` — Act 2 Dual-Aspect 3D Drag-to-Orbit Exploded Layer Studio
- `css/atlas.css` — Act 3 82-Layer Lightbox Atlas, Live Netlify Portals & responsive rules
- `js/data.js` — 82-asset manifest, 13 bilingual chapter configs & `UI_I18N` dictionary
- `js/i18n.js` — Dynamic 13-scene DOM builder & EN / 繁中 language switcher
- `js/audio.js` — Mute-by-default procedural Web Audio biome synthesizer & spell chimes
- `js/engine.js` — Dual-Aspect switcher, sliding-window GPU virtualization, scroll/mouse/gyroscope tilt, cursor spotlight, particles & Python spell console
- `js/studio.js` — Act 2 Dual-Aspect 3D Drag-to-Orbit Exploded Studio controller
- `js/atlas.js` — Act 3 82-Layer virtualized Lightbox Atlas
- `assets/` — 82 LANCZOS WebP layers (60 desktop 16:9 + 22 native mobile 9:16)

## Quick Start & Deploy
- **Verify locally:** `node scripts/verify_studio.js`
- **Preview locally:** `python3 -m http.server 8080` then open `http://localhost:8080` (or open `index.html` directly)
- **Deploy to Netlify:** Drag and drop this entire folder onto [Netlify Drop](https://app.netlify.com/drop)
