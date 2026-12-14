// Hero Kai · Pythonia v5.5 Modular — Act 3: 82-Layer Virtualized Lightbox Atlas
// =========================================================
// ACT 3: 82-LAYER ATLAS + LIGHTBOX
// =========================================================
const ATLAS_ITEMS = [];
const ROLE_LABELS = {
  a: { en: 'Z=1A · Background Day', zh: 'Z=1A · 遠景白晝', opaque: true },
  b: { en: 'Z=1B · Relight Dusk/Dawn', zh: 'Z=1B · 像素鎖定重打光', opaque: true },
  mid: { en: 'Z=3 · Midground RGBA', zh: 'Z=3 · 中景透明層', opaque: false },
  hero: { en: 'Z=4 · Hero 4.0H Cutout', zh: 'Z=4 · 勇者凱 4.0H 角色層', opaque: false },
  fg: { en: 'Z=5 · Foreground Frame', zh: 'Z=5 · 前景邊框層', opaque: false }
};
const seenAtlas = new Set();
CHAPTERS.forEach(ch => {
  ['a', 'b', 'mid', 'hero', 'fg'].forEach(slot => {
    const k16 = ch.d[slot];
    if (k16 && !seenAtlas.has(k16)) {
      seenAtlas.add(k16);
      ATLAS_ITEMS.push({ key: k16, ch: ch.code, ar: '16:9', slot, titleEn: `${ch.en.title} (${slot.toUpperCase()})`, titleZh: `${ch.zh.title} (${slot.toUpperCase()})`, opaque: ROLE_LABELS[slot].opaque });
    }
    const k9 = ch.m[slot];
    if (k9 && k9 !== k16 && !seenAtlas.has(k9)) {
      seenAtlas.add(k9);
      ATLAS_ITEMS.push({ key: k9, ch: ch.code, ar: '9:16', slot, titleEn: `${ch.en.title} Portrait (${slot.toUpperCase()})`, titleZh: `${ch.zh.title} 直式 (${slot.toUpperCase()})`, opaque: ROLE_LABELS[slot].opaque });
    }
  });
});

let curAtlasFilter = 'all';
const atlasFiltersEl = document.getElementById('atlas-filters');
const atlasGrid = document.getElementById('atlas-grid');
const lightbox = document.getElementById('lightbox');

function renderAtlasFilters() {
  const ui = UI_I18N[curLang];
  const btns = [
    { val: 'all', label: ui.flt_all },
    { val: '16:9', label: ui.flt_16 },
    { val: '9:16', label: ui.flt_9 },
    ...CHAPTERS.map(c => ({ val: c.code, label: `Ch.${c.code}` }))
  ];
  atlasFiltersEl.innerHTML = '';
  btns.forEach(b => {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = 'filter-btn' + (curAtlasFilter === b.val ? ' active' : '');
    el.textContent = b.label;
    el.addEventListener('click', () => {
      curAtlasFilter = b.val;
      renderAtlasFilters();
      renderAtlas(curAtlasFilter);
    });
    atlasFiltersEl.appendChild(el);
  });
}

let atlasCardIO = null;
function renderAtlas(filter) {
  if (atlasCardIO) { atlasCardIO.disconnect(); atlasCardIO = null; }
  atlasGrid.innerHTML = '';
  const items = ATLAS_ITEMS.filter(it => {
    if (filter === 'all') return true;
    if (filter === '16:9' || filter === '9:16') return it.ar === filter;
    return it.ch === filter;
  });
  if ('IntersectionObserver' in window) {
    atlasCardIO = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        const img = entry.target.querySelector('img[data-atlas-key]');
        if (!img) return;
        const k = img.dataset.atlasKey;
        if (entry.isIntersecting) {
          if (img.dataset.loaded !== '1' && ASSETS[k]) {
            img.src = ASSETS[k];
            img.dataset.loaded = '1';
          }
        } else if (img.dataset.loaded === '1') {
          img.src = BLANK_PX;
          img.dataset.loaded = '0';
        }
      });
    }, { rootMargin: '250px 0px' });
  }
  items.forEach(it => {
    const isMob = it.ar === '9:16';
    const role = ROLE_LABELS[it.slot][curLang];
    const title = curLang === 'zh' ? it.titleZh : it.titleEn;
    const card = document.createElement('article');
    card.className = 'atlas-card';
    card.innerHTML = `
      <div class="atlas-thumb ${it.opaque && !isMob ? 'opaque' : ''} ${isMob ? 'portrait' : ''}">
        <img data-atlas-key="${it.key}" data-loaded="0" alt="${title}" loading="lazy" />
        <span class="atlas-aspect-chip ${isMob ? 'mobile' : ''}">${it.ar}</span>
      </div>
      <div class="atlas-meta">
        <div class="atlas-tag">CH.${it.ch} · ${role}</div>
        <div class="atlas-title">${title}</div>
      </div>
    `;
    const initImg = card.querySelector("img"); if (initImg) initImg.src = BLANK_PX;
    if (atlasCardIO) {
      atlasCardIO.observe(card);
    } else {
      const thumbImg = card.querySelector('img');
      if (thumbImg && ASSETS[it.key]) thumbImg.src = ASSETS[it.key];
    }
    card.addEventListener('click', () => {
      document.getElementById('lb-img').src = ASSETS[it.key];
      document.getElementById('lb-tag').textContent = `CH.${it.ch} · ${it.ar} · ${role}`;
      document.getElementById('lb-title').textContent = title;
      document.getElementById('lb-desc').textContent = curLang === 'zh' ? '零漂移 Normal 4.0H 認證圖層' : 'Verified Zero-Drift Normal 4.0H Layer';
      lightbox.classList.add('open');
    });
    atlasGrid.appendChild(card);
  });
}

document.getElementById('lb-close').addEventListener('click', () => lightbox.classList.remove('open'));
lightbox.addEventListener('click', e => { if (e.target === lightbox) lightbox.classList.remove('open'); });
window.addEventListener('keydown', e => { if (e.isComposing) return; if (e.key === 'Escape') lightbox.classList.remove('open'); });

renderAtlasFilters();
renderAtlas('all');
