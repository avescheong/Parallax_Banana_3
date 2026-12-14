// Hero Kai · Pythonia v5.5 Modular — Scene DOM Builder & Bilingual Engine (EN | 繁中)
// =========================================================
// BUILD ALL 13 FILM SCENES, NAV JUMP SELECT, RAIL & STUDIO TABS
// =========================================================
const filmRoot = document.getElementById('film-root');
const chapterSelect = document.getElementById('chapter-select');
const chapterRail = document.getElementById('chapter-rail');
const studioTabs = document.getElementById('studio-tabs');

CHAPTERS.forEach((ch, idx) => {
  const hasB = Boolean(ch.d.b);
  const hasMid = Boolean(ch.d.mid);
  const hideMidMobile = hasMid && !ch.m.mid;

  // 1. Film Scene DOM
  const MOB_ADAPT = {
    4:  { tx: '-17%', h: '52%', bottom: '17%' },
    5:  { tx: '-18%', h: '48%', bottom: '18%' },
    6:  { tx: '-19%', h: '62%', bottom: '16%' },
    7:  { tx: '-19%', h: '50%', bottom: '18%' },
    9:  { tx: '-10%', h: '50%', bottom: '17%' },
    10: { tx: '-12%', h: '52%', bottom: '17%' },
    11: { tx: '-19%', h: '53%', bottom: '17%' }
  };
  const sec = document.createElement('section');
  sec.id = 'ch-' + idx;
  sec.className = 'film-scene' + (MOB_ADAPT[idx] ? ' mobile-adapted' : '');
  if (MOB_ADAPT[idx]) {
    sec.style.setProperty('--mob-tx', MOB_ADAPT[idx].tx);
    sec.style.setProperty('--mob-h', MOB_ADAPT[idx].h);
    sec.style.setProperty('--mob-bottom', MOB_ADAPT[idx].bottom);
  }
  sec.dataset.biome = ch.biome;
  sec.dataset.idx = String(idx);
  sec.innerHTML = `
    <div class="scene-sticky">
      <div class="scene-frame">
        <div class="phone-preview-badge" data-i18n="phone_badge">9:16 Mobile Preview</div>
        <div class="stage-layer ${hasB ? 'layer-bg-a' : 'layer-bg-warm'}">
          <img data-asset-16="${ch.d.a}" data-asset-9="${ch.m.a}" alt="${ch.en.title} backdrop" ${idx === 0 ? 'fetchpriority="high"' : (idx > 1 ? 'loading="lazy"' : '')} />
        </div>
        ${hasB ? `<div class="stage-layer layer-bg-b"><img data-asset-16="${ch.d.b}" data-asset-9="${ch.m.b}" alt="${ch.en.title} relight" ${idx > 1 ? 'loading="lazy"' : ''} /></div>` : ''}
        <div class="layer-headline">
          <div class="scene-kicker" data-ch-kicker="${idx}">${ch.en.kicker}</div>
          ${idx === 0 ? `<h1 class="scene-title" data-ch-title="${idx}">${ch.en.title}</h1>` : `<h2 class="scene-title" data-ch-title="${idx}">${ch.en.title}</h2>`}
          <p class="scene-sub" data-ch-sub="${idx}">${ch.en.sub}</p>
        </div>
        ${hasMid ? `<div class="stage-layer layer-mid ${hideMidMobile ? 'hide-on-mobile' : ''}"><img data-asset-16="${ch.d.mid}" data-asset-9="${ch.m.mid || ''}" alt="${ch.en.title} midground" ${idx > 1 ? 'loading="lazy"' : ''} /></div>` : ''}
        <div class="stage-layer layer-hero">
          <img data-asset-16="${ch.d.hero}" data-asset-9="${ch.m.hero}" alt="${ch.en.title} hero" ${idx === 0 ? 'fetchpriority="high"' : (idx > 1 ? 'loading="lazy"' : '')} />
        </div>
        <div class="stage-layer layer-fg">
          <img data-asset-16="${ch.d.fg}" data-asset-9="${ch.m.fg}" alt="${ch.en.title} foreground" ${idx > 1 ? 'loading="lazy"' : ''} />
        </div>
        <div class="cursor-spotlight" aria-hidden="true"></div>
        <canvas class="particle-canvas"></canvas>
        <div class="scene-vignette"></div>
        <div class="cue-wrap">
          <div class="cue-card">
            <div class="cue-header">
              <span class="cue-badge" data-ch-badge="${idx}">${ch.en.badge}</span>
              <span class="cue-progress" data-pct>0%</span>
            </div>
            <h3 data-ch-cardh="${idx}">${ch.en.cardH}</h3>
            <p data-ch-cardp="${idx}">${ch.en.cardP}</p>
            <div class="spell-bar">
              <input class="spell-input" id="spell-in-${idx}" type="text" value='${ch.spell.replace(/'/g, "&apos;")}' aria-label="Chapter ${ch.code} Python Spell" />
              <button class="spell-run-btn" data-cast="${idx}" type="button" data-i18n="cast_btn">▶ Cast</button>
            </div>
            <div class="spell-out" id="spell-out-${idx}"></div>
          </div>
        </div>
        ${idx === 0 ? '<div class="scroll-cue" data-i18n="scroll_cue">Scroll ↓</div>' : ''}
      </div>
    </div>
  `;
  filmRoot.appendChild(sec);

  // 2. Top Jump Select option
  const opt = document.createElement('option');
  opt.value = '#ch-' + idx;
  opt.textContent = ch.en.short;
  chapterSelect.appendChild(opt);

  // 3. Right Rail Dot
  const dot = document.createElement('a');
  dot.href = '#ch-' + idx;
  dot.className = 'rail-dot' + (idx === 0 ? ' active' : '');
  dot.dataset.rail = 'ch-' + idx;
  dot.title = ch.en.short;
  dot.textContent = ch.code;
  chapterRail.appendChild(dot);

  // 4. Studio Tab
  const tab = document.createElement('button');
  tab.type = 'button';
  tab.className = 'scene-tab' + (idx === 0 ? ' active' : '');
  tab.dataset.scene = String(idx);
  tab.textContent = ch.en.short;
  studioTabs.appendChild(tab);
});

chapterSelect.addEventListener('change', () => {
  const target = document.querySelector(chapterSelect.value);
  if (target) target.scrollIntoView({ behavior: 'smooth' });
});

// =========================================================
// BILINGUAL ENGINE (EN | 繁中)
// =========================================================
let curLang = 'en';
function applyLanguage(lang) {
  curLang = lang;
  document.documentElement.lang = lang === 'zh' ? 'zh-Hant' : 'en';
  const ui = UI_I18N[lang];
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const k = el.getAttribute('data-i18n');
    if (ui[k]) el.textContent = ui[k];
  });
  CHAPTERS.forEach((ch, idx) => {
    const t = ch[lang];
    const kEl = document.querySelector(`[data-ch-kicker="${idx}"]`);
    const tEl = document.querySelector(`[data-ch-title="${idx}"]`);
    const sEl = document.querySelector(`[data-ch-sub="${idx}"]`);
    const bEl = document.querySelector(`[data-ch-badge="${idx}"]`);
    const hEl = document.querySelector(`[data-ch-cardh="${idx}"]`);
    const pEl = document.querySelector(`[data-ch-cardp="${idx}"]`);
    if (kEl) kEl.textContent = t.kicker;
    if (tEl) tEl.textContent = t.title;
    if (sEl) sEl.textContent = t.sub;
    if (bEl) bEl.textContent = t.badge;
    if (hEl) hEl.textContent = t.cardH;
    if (pEl) pEl.textContent = t.cardP;
    if (chapterSelect.options[idx]) chapterSelect.options[idx].textContent = t.short;
    const tab = studioTabs.querySelector(`[data-scene="${idx}"]`);
    if (tab) tab.textContent = t.short;
  });
  document.querySelectorAll('[data-lang]').forEach(b => b.classList.toggle('lang-active', b.dataset.lang === lang));
  btnExplode.textContent = isExploded ? ui.btn_collapse : ui.btn_explode;
  updateAudioBtnLabel();
  renderStudio();
  renderAtlasFilters();
  renderAtlas(curAtlasFilter);
}
document.querySelectorAll('[data-lang]').forEach(btn => btn.addEventListener('click', () => applyLanguage(btn.dataset.lang)));
