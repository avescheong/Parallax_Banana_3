// Hero Kai · Pythonia v5.5 Modular — Act 2: 13-Chapter 3D Drag-to-Orbit Exploded Studio
// =========================================================
// ACT 2: 13-CHAPTER DUAL-ASPECT 3D STUDIO + DRAG ORBIT
// =========================================================
let curStudio = 0, studioAspect = detectPortraitViewport() ? '9:16' : '16:9';
let isExploded = false, rotX = 15, rotY = -24;
const studioShell = document.getElementById('studio-shell');
const studioVP = document.getElementById('studio-viewport');
const stackEl = document.getElementById('studio-stack');
const spBgA = document.getElementById('sp-bg-a'), spBgB = document.getElementById('sp-bg-b');
const spTypo = document.getElementById('sp-typo'), spMid = document.getElementById('sp-mid');
const spHero = document.getElementById('sp-hero'), spFg = document.getElementById('sp-fg');
const rowMid = document.getElementById('row-mid');
const rngAtmo = document.getElementById('rng-atmo'), rngDepth = document.getElementById('rng-depth');
const valAtmo = document.getElementById('val-atmo'), valDepth = document.getElementById('val-depth');
const lblAtmo = document.getElementById('lbl-atmo');
const btnExplode = document.getElementById('btn-explode'), btnReset = document.getElementById('btn-reset');
const visState = { bg: true, typo: true, mid: true, hero: true, fg: true };

function applyStackTransform() {
  stackEl.style.transform = isExploded
    ? `rotateX(${rotX.toFixed(1)}deg) rotateY(${rotY.toFixed(1)}deg) scale(0.74) translateX(2%)`
    : 'none';
}
let isDragging = false, dragStartX = 0, dragStartY = 0;
studioShell.addEventListener('pointerdown', e => {
  isDragging = true; dragStartX = e.clientX; dragStartY = e.clientY;
  if (!isExploded) {
    isExploded = true; stackEl.classList.add('exploded');
    btnExplode.textContent = UI_I18N[curLang].btn_collapse;
    renderStudio();
  }
  stackEl.classList.add('dragging');
});
window.addEventListener('pointermove', e => {
  if (!isDragging) return;
  rotY = Math.max(-52, Math.min(52, rotY + (e.clientX - dragStartX) * 0.28));
  rotX = Math.max(-28, Math.min(36, rotX - (e.clientY - dragStartY) * 0.22));
  dragStartX = e.clientX; dragStartY = e.clientY;
  applyStackTransform();
});
window.addEventListener('pointerup', () => { isDragging = false; stackEl.classList.remove('dragging'); });

function setStudioAspect(next) {
  studioAspect = next;
  studioVP.classList.toggle('portrait', studioAspect === '9:16');
  document.querySelectorAll('.studio-aspect-btn').forEach(b => b.classList.toggle('active', b.dataset.studioAspect === studioAspect));
  renderStudio();
}
function renderStudio() {
  const ch = CHAPTERS[curStudio];
  const cfg = studioAspect === '9:16' ? ch.m : ch.d;
  const atmo = Number(rngAtmo.value) / 100;
  const depth = (Number(rngDepth.value) - 50) / 50;
  valAtmo.textContent = rngAtmo.value + '%';
  valDepth.textContent = rngDepth.value + '%';
  lblAtmo.textContent = ch[curLang].atmo;

  const STUDIO_ADAPT = {
    4:  { tx: '-17%', h: '56%', bottom: '10%' },
    5:  { tx: '-18%', h: '52%', bottom: '10%' },
    6:  { tx: '-19%', h: '66%', bottom: '8%'  },
    7:  { tx: '-19%', h: '54%', bottom: '10%' },
    9:  { tx: '-10%', h: '54%', bottom: '10%' },
    10: { tx: '-12%', h: '56%', bottom: '10%' },
    11: { tx: '-19%', h: '56%', bottom: '10%' }
  };
  const sadapt = studioAspect === '9:16' ? STUDIO_ADAPT[curStudio] : null;
  studioVP.classList.toggle('adapted', Boolean(sadapt));
  if (sadapt) {
    studioVP.style.setProperty('--mob-tx', sadapt.tx);
    studioVP.style.setProperty('--mob-h', sadapt.h);
    studioVP.style.setProperty('--mob-bottom', sadapt.bottom);
  }
  document.getElementById('sp-img-a').src = ASSETS[cfg.a];
  document.getElementById('sp-img-hero').src = ASSETS[cfg.hero];
  document.getElementById('sp-img-fg').src = ASSETS[cfg.fg];
  document.getElementById('sp-typo-text').textContent = ch[curLang].title;

  if (cfg.b) {
    document.getElementById('sp-img-b').src = ASSETS[cfg.b];
    spBgB.style.display = 'block'; spBgB.style.opacity = visState.bg ? atmo : 0; spBgA.style.filter = 'none';
  } else {
    spBgB.style.display = 'none';
    spBgA.style.filter = `brightness(${(0.88 + atmo * 0.28).toFixed(2)}) saturate(${(0.92 + atmo * 0.28).toFixed(2)})`;
  }
  if (cfg.mid) {
    document.getElementById('sp-img-mid').src = ASSETS[cfg.mid];
    spMid.style.display = 'block'; rowMid.classList.remove('disabled');
  } else {
    spMid.style.display = 'none'; rowMid.classList.add('disabled');
  }

  spBgA.style.opacity = visState.bg ? 1 : 0;
  spTypo.style.opacity = visState.typo ? 1 : 0;
  spMid.style.opacity = (visState.mid && cfg.mid) ? 1 : 0;
  spHero.style.opacity = visState.hero ? 1 : 0;
  spFg.style.opacity = visState.fg ? 1 : 0;

  [
    { el: spBgA, z: 0, dx: 6 }, { el: spBgB, z: 22, dx: 6 }, { el: spTypo, z: 75, dx: 14 },
    { el: spMid, z: 128, dx: 20 }, { el: spHero, z: 185, dx: 28 }, { el: spFg, z: 245, dx: 40 }
  ].forEach(pl => {
    pl.el.style.transform = `translate3d(${(depth * pl.dx).toFixed(1)}px, 0, ${isExploded ? pl.z : 0}px)`;
  });
  applyStackTransform();
}

studioTabs.addEventListener('click', e => {
  const btn = e.target.closest('.scene-tab');
  if (!btn) return;
  studioTabs.querySelectorAll('.scene-tab').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  curStudio = Number(btn.dataset.scene);
  renderStudio();
});
document.querySelectorAll('.studio-aspect-btn').forEach(b => b.addEventListener('click', () => setStudioAspect(b.dataset.studioAspect)));
btnExplode.addEventListener('click', () => {
  isExploded = !isExploded; stackEl.classList.toggle('exploded', isExploded);
  btnExplode.textContent = isExploded ? UI_I18N[curLang].btn_collapse : UI_I18N[curLang].btn_explode;
  renderStudio();
});
btnReset.addEventListener('click', () => {
  isExploded = false; rotX = 15; rotY = -24; stackEl.classList.remove('exploded');
  btnExplode.textContent = UI_I18N[curLang].btn_explode;
  rngAtmo.value = 35; rngDepth.value = 50;
  Object.keys(visState).forEach(k => visState[k] = true);
  document.querySelectorAll('[data-toggle]').forEach(cb => cb.checked = true);
  renderStudio();
});
rngAtmo.addEventListener('input', renderStudio);
rngDepth.addEventListener('input', renderStudio);
document.querySelectorAll('[data-toggle]').forEach(cb => cb.addEventListener('change', () => { visState[cb.dataset.toggle] = cb.checked; renderStudio(); }));
setStudioAspect(studioAspect);
