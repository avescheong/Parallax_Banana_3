// Hero Kai · Pythonia v5.5 Modular — Dual-Aspect GPU Windowing, Scroll/Mouse/Gyro Tilt, Spotlight & Spell Console
// =========================================================
// DUAL-ASPECT RESPONSIVE + ZERO-CRASH WINDOWED GPU ENGINE
// =========================================================
const BLANK_PX = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';
let userAspectPref = 'auto';
let currentAspectMode = '16:9';
let activeChapterIdx = 0;

function detectPortraitViewport() {
  const w = window.innerWidth || 1280, h = window.innerHeight || 800;
  return (w / Math.max(1, h)) < 0.98 || w <= 768;
}
function hydrateSceneImages(sceneEl, aspect, shouldLoad) {
  sceneEl.querySelectorAll('img[data-asset-16]').forEach(img => {
    if (!shouldLoad) {
      if (img.dataset.hydrated !== '0') {
        img.src = BLANK_PX;
        img.dataset.hydrated = '0';
        img.dataset.hydratedKey = '';
      }
      return;
    }
    const k9 = img.getAttribute('data-asset-9');
    const k16 = img.getAttribute('data-asset-16');
    const key = (aspect === '9:16' && k9) ? k9 : k16;
    const nextSrc = (key && ASSETS[key]) ? ASSETS[key] : BLANK_PX;
    if (img.dataset.hydratedKey !== key || img.dataset.hydrated !== '1') {
      img.src = nextSrc;
      img.dataset.hydrated = '1';
      img.dataset.hydratedKey = key || '';
    }
  });
}
function syncSceneWindow(centerIdx, forceAspectRefresh) {
  activeChapterIdx = centerIdx;
  if (typeof sceneState === 'undefined') return;
  sceneState.forEach(st => {
    const dist = Math.abs(st.idx - centerIdx);
    const isNear = dist <= 1;
    const isActive = dist === 0;
    st.el.classList.toggle('is-near', isNear);
    st.el.classList.toggle('is-active', isActive);
    if (forceAspectRefresh || st._hydrated !== isNear) {
      hydrateSceneImages(st.el, currentAspectMode, isNear);
      st._hydrated = isNear;
    }
    if (!isNear && st.canvas && (st.canvas.width !== 0 || st.canvas.height !== 0)) {
      st.canvas.width = 0;
      st.canvas.height = 0;
    }
  });
}
function applyAspectMode() {
  const isPortraitVP = detectPortraitViewport();
  const next = userAspectPref === 'auto' ? (isPortraitVP ? '9:16' : '16:9') : userAspectPref;
  currentAspectMode = next;
  document.body.classList.toggle('mode-9x16', next === '9:16');
  document.body.classList.toggle('preview-phone', next === '9:16' && !isPortraitVP);
  syncSceneWindow(activeChapterIdx, true);
['lb-img', 'sp-img-mid', 'sp-img-b'].forEach(id => {
  const el = document.getElementById(id);
  if (el && !el.getAttribute('src')) el.src = BLANK_PX;
});
  resizeCanvases();
}
document.querySelectorAll('[data-aspect]').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('[data-aspect]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    userAspectPref = btn.dataset.aspect;
    applyAspectMode();
    if (typeof setStudioAspect === 'function') setStudioAspect(currentAspectMode);
  });
});

// =========================================================
// 13-SCENE PARALLAX + PARTICLES + INTERACTIVE SPELL EVALUATOR
// =========================================================
const scenes = Array.from(document.querySelectorAll('.film-scene'));
const railDots = Array.from(document.querySelectorAll('.rail-dot'));
const scrollBar = document.getElementById('scroll-progress');

const sceneState = scenes.map(el => ({
  el, id: el.id, idx: Number(el.dataset.idx), biome: el.dataset.biome,
  target: 0, current: 0,
  pctEl: el.querySelector('[data-pct]'),
  canvas: el.querySelector('.particle-canvas'),
  particles: [], bursts: []
}));

sceneState.forEach(st => {
  for (let i = 0; i < 28; i++) {
    st.particles.push({
      x: Math.random(), y: Math.random(), r: 1.5 + Math.random() * 2.5,
      vx: (Math.random() - 0.5) * 0.00045,
      vy: st.biome === 'forge' ? -(0.0005 + Math.random() * 0.0012) : (Math.random() - 0.5) * 0.00045,
      phase: Math.random() * Math.PI * 2
    });
  }
});

function spawnSpellBurst(idx, colorHex) {
  const st = sceneState[idx];
  if (!st) return;
  for (let i = 0; i < 28; i++) {
    const ang = (Math.PI * 2 * i) / 28 + Math.random() * 0.25;
    const spd = 0.003 + Math.random() * 0.007;
    st.bursts.push({ x: 0.5, y: 0.62, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 0.002, life: 1.0, color: colorHex });
  }
}

document.querySelectorAll('[data-cast]').forEach(btn => {
  btn.addEventListener('click', () => {
    const idx = Number(btn.dataset.cast);
    const raw = (document.getElementById('spell-in-' + idx)?.value || '').trim();
    const out = document.getElementById('spell-out-' + idx);
    const zh = curLang === 'zh';
    let msg = '', ok = true;

    if (idx === 0 || idx === 1) {
      const m = raw.match(/["']([^"']+)["']/);
      const txt = m ? m[1] : 'Hello, Pythonia!';
      msg = zh ? `✨ 輸出：${txt}` : `✨ Output: ${txt}`;
    } else if (idx === 2) {
      const m = raw.match(/["']([^"']+)["']/);
      const v = m ? m[1] : 'Emerald_Weave';
      msg = zh ? `🧵 已綁定變數：hero_cloak = "${v}"` : `🧵 Bound: hero_cloak = "${v}"`;
    } else if (idx === 3) {
      const parts = [...raw.matchAll(/["']([^"']+)["']/g)].map(m => m[1]);
      const fused = parts.length >= 2 ? parts.join('') : 'IronSword';
      msg = zh ? `🔥 鍛造成功：blade = "${fused}"` : `🔥 Forged: blade = "${fused}"`;
    } else if (idx === 4) {
      const m = raw.match(/["']([^"']+)["']/);
      const who = m ? m[1] : 'Hero Kai';
      msg = zh ? `🌿 森林精靈回應：「歡迎你，${who}！」` : `🌿 Forest Spirit answers: "Welcome, ${who}!"`;
    } else if (idx === 5) {
      const nums = raw.match(/\d+/g) || ['12', '3'];
      const a = Number(nums[0] || 12), b = Math.max(1, Number(nums[1] || 3));
      msg = zh ? `🌊 穩固石橋跨距：${a} // ${b} = ${Math.floor(a / b)}` : `🌊 Safe bridge span: ${a} // ${b} = ${Math.floor(a / b)}`;
    } else if (idx === 6) {
      const nums = (raw.match(/\d+/g) || ['10', '20', '30']).map(Number);
      const s = nums.reduce((acc, n) => acc + n, 0);
      msg = zh ? `💎 三寶箱總能量：sum([${nums.join(', ')}]) = ${s}` : `💎 Vault total: sum([${nums.join(', ')}]) = ${s}`;
    } else if (idx === 7) {
      const nums = (raw.match(/\d+/g) || ['11', '10']).map(Number);
      const a = nums[0] || 11, b = nums[1] || 10;
      msg = zh ? `📜 古捲迴響能量：${a} × ${b} = ${a * b}` : `📜 Scroll echo power: ${a} × ${b} = ${a * b}`;
    } else if (idx === 8) {
      msg = zh ? `💎 精靈共鳴：<str>, <int>, <float>, <bool>` : `💎 Spirits Awakened: <str>, <int>, <float>, <bool>`;
    } else if (idx === 9) {
      const m = raw.match(/range\((\d+)\)/i);
      const n = Math.min(8, Math.max(1, Number(m ? m[1] : 4)));
      msg = zh ? `🔨 迴圈鍛造 ${n} 次：` + '⚡'.repeat(n) : `🔨 Loop tempered ${n}x: ` + '⚡'.repeat(n);
    } else if (idx === 10) {
      const parts = [...raw.matchAll(/["']([^"']+)["']/g)].map(m => m[1]);
      const eq = parts.length >= 2 ? parts[0] === parts[1] : true;
      ok = eq;
      msg = eq
        ? (zh ? `👁️ 洞察為 True — 真實道路已顯現！` : `👁️ SIGHT is True — True path revealed!`)
        : (zh ? `🌫️ 洞察為 False — 這是幻影岔路！` : `🌫️ SIGHT is False — That trail is an illusion!`);
    } else if (idx === 11) {
      const hasFalse = /false/i.test(raw);
      ok = !hasFalse;
      msg = ok
        ? (zh ? `🏮 條件為 True — 終焉之門已開啟！` : `🏮 Condition True — Citadel Gate unlocked!`)
        : (zh ? `🔒 條件為 False — 需同時具備善意與勇氣！` : `🔒 Condition False — Need both kindness and courage!`);
    } else if (idx === 12) {
      const m = raw.match(/power\s*=\s*(\d+)/i);
      const val = m ? Number(m[1]) : 360;
      ok = val > 300;
      msg = ok
        ? (zh ? `🌅 咒語能量 ${val} > 300！核心堡壘黎明復甦！` : `🌅 Power ${val} > 300! Citadel Dawn Restored!`)
        : (zh ? `⚡ 能量 ${val} 不足（需 > 300）— 再凝聚更多咒語！` : `⚡ Power ${val} too low (need > 300) — gather more spells!`);
    }
    out.textContent = msg;
    out.classList.toggle('warn', !ok);
    out.classList.add('visible');
    spawnSpellBurst(idx, ok ? CHAPTERS[idx].burst : '#a78bfa');
    playSpellChime(ok);
  });
});

function ensureCanvasSized(st) {
  if (!st.canvas) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 1.25);
  const r = st.canvas.getBoundingClientRect();
  const tw = Math.max(1, Math.floor(r.width * dpr));
  const th = Math.max(1, Math.floor(r.height * dpr));
  if (st.canvas.width !== tw || st.canvas.height !== th) {
    st.canvas.width = tw;
    st.canvas.height = th;
  }
}
function resizeCanvases() {
  if (typeof sceneState === 'undefined') return;
  sceneState.forEach(st => {
    if (st.inView || st.idx === activeChapterIdx) {
      ensureCanvasSized(st);
    } else if (st.canvas && (st.canvas.width !== 0 || st.canvas.height !== 0)) {
      st.canvas.width = 0;
      st.canvas.height = 0;
    }
  });
}
window.addEventListener('resize', applyAspectMode);

function computeTargets() {
  const vh = window.innerHeight || 800;
  const maxScroll = Math.max(1, document.documentElement.scrollHeight - vh);
  scrollBar.style.width = Math.min(100, Math.max(0, (window.scrollY / maxScroll) * 100)).toFixed(2) + '%';

  let activeId = 'ch-0', activeBiome = 'meadow', activeIdx = 0;
  sceneState.forEach(st => {
    const rect = st.el.getBoundingClientRect();
    const total = Math.max(1, rect.height - vh);
    st.target = Math.min(1, Math.max(0, -rect.top / total));
    if (rect.top <= vh * 0.45 && rect.bottom >= vh * 0.35) {
      activeId = st.id; activeBiome = st.biome; activeIdx = st.idx;
    }
  });
  if (activeIdx !== activeChapterIdx) {
    syncSceneWindow(activeIdx, false);
    resizeCanvases();
  }
  if (activeBiome !== currentBiome) setBiomeSound(activeBiome);
  if (chapterSelect.selectedIndex !== activeIdx && document.activeElement !== chapterSelect) {
    chapterSelect.selectedIndex = activeIdx;
  }
  railDots.forEach(a => a.classList.toggle('active', a.dataset.rail === activeId));
}
window.addEventListener('scroll', computeTargets, { passive: true });
applyAspectMode();
computeTargets();
syncSceneWindow(activeChapterIdx, true);
if (chapterSelect) {
  chapterSelect.addEventListener('change', () => {
    const idx = chapterSelect.selectedIndex;
    if (idx >= 0) syncSceneWindow(idx, false);
  });
}
railDots.forEach((dot, idx) => {
  dot.addEventListener('click', () => syncSceneWindow(idx, false));
});

function drawParticles(st, t) {
  ensureCanvasSized(st);
  const c = st.canvas, ctx = c.getContext('2d');
  if (!ctx || c.width === 0 || c.height === 0) return;
  const w = c.width, h = c.height;
  ctx.clearRect(0, 0, w, h);
  const p = st.current, scaleRef = Math.max(480, Math.min(w, h));
  const baseHex = CHAPTERS[st.idx].burst;

  st.particles.forEach(pt => {
    pt.x += pt.vx; pt.y += pt.vy;
    if (pt.x < 0) pt.x = 1; if (pt.x > 1) pt.x = 0;
    if (pt.y < 0) pt.y = 1; if (pt.y > 1) pt.y = 0;
    const pulse = 0.45 + 0.55 * Math.sin(t * 0.0024 + pt.phase);
    let col = baseHex;
    if (st.biome === 'citadel') col = p > 0.52 ? '#fde047' : '#a78bfa';
    const px = pt.x * w, py = pt.y * h, rad = pt.r * (scaleRef / 900);
    ctx.fillStyle = col;
    ctx.globalAlpha = 0.22 * pulse;
    ctx.beginPath(); ctx.arc(px, py, rad * 2.2, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 0.72 * pulse;
    ctx.beginPath(); ctx.arc(px, py, rad, 0, Math.PI * 2); ctx.fill();
  });
  for (let i = st.bursts.length - 1; i >= 0; i--) {
    const b = st.bursts[i];
    b.x += b.vx; b.y += b.vy; b.life -= 0.022;
    if (b.life <= 0) { st.bursts.splice(i, 1); continue; }
    const bx = b.x * w, by = b.y * h, brad = (3.8 * b.life) * (scaleRef / 900);
    ctx.fillStyle = b.color;
    ctx.globalAlpha = b.life * 0.28;
    ctx.beginPath(); ctx.arc(bx, by, brad * 2.1, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = b.life;
    ctx.beginPath(); ctx.arc(bx, by, brad, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalAlpha = 1;
}

const reducedMotionMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
let rafId = null;

if ('IntersectionObserver' in window) {
  const sceneIO = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      const st = sceneState.find(s => s.el === entry.target);
      if (!st) return;
      st.inView = entry.isIntersecting;
      if (!st.inView && st.canvas && (st.canvas.width !== 0 || st.canvas.height !== 0)) {
        st.canvas.width = 0;
        st.canvas.height = 0;
      }
    });
  }, { rootMargin: '80px 0px' });
  sceneState.forEach(st => { st.inView = st.idx === 0; sceneIO.observe(st.el); });
} else {
  sceneState.forEach(st => { st.inView = true; });
}


// Smooth 2.5D Mouse-Hover Parallax Engine (Zero-Overhead CSS Var LERP)
let targetMx = 0, targetMy = 0, curMx = 0, curMy = 0;
let targetSpotX = 50, targetSpotY = 50, curSpotX = 50, curSpotY = 50;
let targetSpotO = 0, curSpotO = 0;

// Mobile Gyroscope Tilt Parallax (DeviceOrientation + iOS 13+ Permission Pill)
let gyroActive = false, gyroDemoMode = false, gyroReceivedReal = false;
let baseGamma = null, baseBeta = null;
const btnGyro = document.getElementById('btn-gyro');
const mobileGyroPill = document.getElementById('mobile-gyro-pill');
const mobileGyroEnable = document.getElementById('mobile-gyro-enable');
const mobileGyroDismiss = document.getElementById('mobile-gyro-dismiss');
const isCoarsePointer = window.matchMedia('(pointer: coarse)').matches || ('ontouchstart' in window);

if (isCoarsePointer && btnGyro) {
  btnGyro.classList.add('visible');
  if (mobileGyroPill && typeof DeviceOrientationEvent !== 'undefined') {
    mobileGyroPill.classList.add('show');
  }
}

function updateGyroUI(stateKey) {
  if (!btnGyro) return;
  const span = btnGyro.querySelector('span');
  btnGyro.classList.toggle('active', gyroActive);
  btnGyro.setAttribute('aria-pressed', String(gyroActive));
  if (span) {
    const k = stateKey || (gyroActive ? (gyroDemoMode ? 'gyro_demo' : 'gyro_on') : 'gyro_off');
    span.setAttribute('data-i18n', k);
    span.textContent = (UI_I18N[curLang] && UI_I18N[curLang][k]) || k;
  }
}

function onDeviceOrientation(e) {
  if (!gyroActive || e.gamma == null || e.beta == null) return;
  gyroReceivedReal = true;
  gyroDemoMode = false;
  if (baseGamma === null) { baseGamma = e.gamma; baseBeta = e.beta; }
  const dG = Math.max(-24, Math.min(24, e.gamma - baseGamma));
  const dB = Math.max(-22, Math.min(22, e.beta - baseBeta));
  targetMx = dG / 24;
  targetMy = dB / 22;
  targetSpotX = 50 + targetMx * 26;
  targetSpotY = 50 + targetMy * 22;
  targetSpotO = 0.85;
}

async function toggleGyro(forceEnable) {
  if (gyroActive && !forceEnable) {
    gyroActive = false;
    gyroDemoMode = false;
    gyroReceivedReal = false;
    baseGamma = null; baseBeta = null;
    window.removeEventListener('deviceorientation', onDeviceOrientation);
    targetMx = 0; targetMy = 0; targetSpotO = 0;
    updateGyroUI('gyro_off');
    return;
  }
  try {
    if (typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission === 'function') {
      const res = await DeviceOrientationEvent.requestPermission();
      if (res !== 'granted') {
        updateGyroUI('gyro_denied');
        return;
      }
    }
    gyroActive = true;
    gyroReceivedReal = false;
    baseGamma = null; baseBeta = null;
    window.addEventListener('deviceorientation', onDeviceOrientation, { passive: true });
    if (mobileGyroPill) mobileGyroPill.classList.remove('show');
    updateGyroUI('gyro_on');
    // On desktop 9:16 preview without a physical gyro sensor, engage gentle figure-8 preview tilt
    setTimeout(() => {
      if (gyroActive && !gyroReceivedReal && !isCoarsePointer) {
        gyroDemoMode = true;
        updateGyroUI('gyro_demo');
      }
    }, 650);
  } catch (err) {
    updateGyroUI('gyro_denied');
  }
}

if (btnGyro) btnGyro.addEventListener('click', () => toggleGyro(false));
if (mobileGyroEnable) mobileGyroEnable.addEventListener('click', () => toggleGyro(true));
if (mobileGyroDismiss && mobileGyroPill) {
  mobileGyroDismiss.addEventListener('click', () => mobileGyroPill.classList.remove('show'));
}

window.addEventListener('pointermove', e => {
  if (e.pointerType === 'touch' || gyroActive) return;
  const vw = window.innerWidth || 1;
  const vh = window.innerHeight || 1;
  const nx = Math.max(0, Math.min(1, e.clientX / vw));
  const ny = Math.max(0, Math.min(1, e.clientY / vh));
  targetMx = (nx - 0.5) * 2;
  targetMy = (ny - 0.5) * 2;
  targetSpotX = nx * 100;
  targetSpotY = ny * 100;
  targetSpotO = 1;
}, { passive: true });
document.addEventListener('pointerleave', () => {
  if (!gyroActive) { targetMx = 0; targetMy = 0; targetSpotO = 0; }
});
window.addEventListener('blur', () => {
  if (!gyroActive) { targetMx = 0; targetMy = 0; targetSpotO = 0; }
});

function tick(t) {
  if (document.hidden) {
    rafId = null;
    return;
  }
  const calm = reducedMotionMQ.matches;
  if (calm) {
    curMx = 0; curMy = 0; curSpotO = 0;
  } else {
    if (gyroActive && gyroDemoMode) {
      targetMx = Math.sin(t * 0.0014) * 0.72;
      targetMy = Math.cos(t * 0.0011) * 0.58;
      targetSpotX = 50 + targetMx * 26;
      targetSpotY = 50 + targetMy * 22;
      targetSpotO = 0.85;
    }
    curMx += (targetMx - curMx) * 0.09;
    curMy += (targetMy - curMy) * 0.09;
    curSpotX += (targetSpotX - curSpotX) * 0.11;
    curSpotY += (targetSpotY - curSpotY) * 0.11;
    curSpotO += (targetSpotO - curSpotO) * 0.1;
  }
  const rootStyle = document.documentElement.style;
  rootStyle.setProperty('--mx', curMx.toFixed(4));
  rootStyle.setProperty('--my', curMy.toFixed(4));
  rootStyle.setProperty('--spot-x', curSpotX.toFixed(2) + '%');
  rootStyle.setProperty('--spot-y', curSpotY.toFixed(2) + '%');
  rootStyle.setProperty('--spot-o', curSpotO.toFixed(3));
  sceneState.forEach(st => {
    if (!st.inView && Math.abs(st.idx - activeChapterIdx) > 1) return;
    st.current = calm ? st.target : (st.current + (st.target - st.current) * 0.12);
    st.el.style.setProperty('--p', st.current.toFixed(4));
    if (st.pctEl) st.pctEl.textContent = Math.round(st.current * 100) + '%';
    if (st.idx === 12) {
      const ch = CHAPTERS[12][curLang];
      const kEl = document.querySelector('[data-ch-kicker="12"]');
      const tEl = document.querySelector('[data-ch-title="12"]');
      const sEl = document.querySelector('[data-ch-sub="12"]');
      if (st.current > 0.56) {
        if (kEl) kEl.textContent = ch.kickerDawn;
        if (tEl) tEl.textContent = ch.titleDawn;
        if (sEl) sEl.textContent = ch.subDawn;
      } else {
        if (kEl) kEl.textContent = ch.kicker;
        if (tEl) tEl.textContent = ch.title;
        if (sEl) sEl.textContent = ch.sub;
      }
    }
    if (!calm && st.inView) {
      drawParticles(st, t);
    } else if (calm && st.canvas) {
      const ctx = st.canvas.getContext('2d');
      if (ctx) ctx.clearRect(0, 0, st.canvas.width, st.canvas.height);
    }
  });
  if (!calm) {
    rafId = requestAnimationFrame(tick);
  } else {
    rafId = null;
  }
}

function startLoop() {
  if (!document.hidden && !reducedMotionMQ.matches && rafId === null) {
    rafId = requestAnimationFrame(tick);
  }
}

document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
    if (typeof audioCtx !== 'undefined' && audioCtx && audioCtx.state === 'running') {
      audioCtx.suspend();
    }
  } else {
    if (typeof audioCtx !== 'undefined' && audioCtx && typeof audioPlaying !== 'undefined' && audioPlaying) {
      audioCtx.resume();
    }
    startLoop();
  }
});

if (reducedMotionMQ.addEventListener) {
  reducedMotionMQ.addEventListener('change', () => {
    if (reducedMotionMQ.matches) {
      if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
      tick(performance.now());
    } else {
      startLoop();
    }
  });
}
window.addEventListener('scroll', () => {
  if (reducedMotionMQ.matches) tick(performance.now());
}, { passive: true });

if (reducedMotionMQ.matches) {
  tick(performance.now());
} else {
  startLoop();
}
