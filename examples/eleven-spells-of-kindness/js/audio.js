// Hero Kai · Pythonia v5.5 Modular — Procedural Biome Web Audio Engine
// =========================================================
// PROCEDURAL BIOME WEB AUDIO ENGINE (MUTE BY DEFAULT)
// =========================================================
let audioCtx = null, audioPlaying = false, masterGain = null, droneOsc1 = null, droneOsc2 = null, droneFilter = null;
let currentBiome = 'meadow';
const btnAudio = document.getElementById('btn-audio');
const BIOME_FREQS = {
  meadow: [220.0, 329.63, 760], village: [246.94, 369.99, 820], forest: [196.0, 293.66, 680],
  forge: [98.0, 146.83, 380], mist: [261.63, 392.0, 950], river: [174.61, 261.63, 720],
  cavern: [146.83, 220.0, 520], library: [233.08, 349.23, 860], crystal: [293.66, 440.0, 1400],
  illusion: [207.65, 311.13, 880], crossroads: [164.81, 246.94, 600], citadel: [130.81, 196.0, 620]
};
function updateAudioBtnLabel() {
  const ui = UI_I18N[curLang];
  btnAudio.classList.toggle('playing', audioPlaying);
  btnAudio.setAttribute('aria-pressed', String(audioPlaying));
  btnAudio.innerHTML = audioPlaying ? `🔊 <span>${ui.audio_on}</span>` : `🔇 <span>${ui.audio_off}</span>`;
}
function initAudio() {
  if (audioCtx) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  audioCtx = new AC();
  masterGain = audioCtx.createGain();
  masterGain.gain.value = 0.0001;
  masterGain.connect(audioCtx.destination);
  droneFilter = audioCtx.createBiquadFilter();
  droneFilter.type = 'lowpass'; droneFilter.frequency.value = 760;
  droneFilter.connect(masterGain);
  droneOsc1 = audioCtx.createOscillator(); droneOsc2 = audioCtx.createOscillator();
  droneOsc1.type = 'sine'; droneOsc2.type = 'triangle';
  droneOsc1.frequency.value = 220; droneOsc2.frequency.value = 329.63;
  const g2 = audioCtx.createGain(); g2.gain.value = 0.32;
  droneOsc1.connect(droneFilter); droneOsc2.connect(g2); g2.connect(droneFilter);
  droneOsc1.start(); droneOsc2.start();
}
function setBiomeSound(biome) {
  currentBiome = biome;
  if (!audioCtx || !audioPlaying) return;
  const now = audioCtx.currentTime;
  const [f1, f2, cut] = BIOME_FREQS[biome] || BIOME_FREQS.meadow;
  droneOsc1.frequency.setTargetAtTime(f1, now, 0.45);
  droneOsc2.frequency.setTargetAtTime(f2, now, 0.45);
  droneFilter.frequency.setTargetAtTime(cut, now, 0.45);
}
function playSpellChime(success) {
  if (!audioCtx || !audioPlaying) return;
  const now = audioCtx.currentTime;
  const notes = success ? [523.25, 659.25, 783.99, 1046.5] : [311.13, 277.18];
  notes.forEach((freq, i) => {
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    osc.type = 'sine'; osc.frequency.value = freq;
    g.gain.setValueAtTime(0.0001, now + i * 0.06);
    g.gain.exponentialRampToValueAtTime(0.08, now + i * 0.06 + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.06 + 0.4);
    osc.connect(g); g.connect(audioCtx.destination);
    osc.start(now + i * 0.06); osc.stop(now + i * 0.06 + 0.44);
  });
}
btnAudio.addEventListener('click', () => {
  initAudio();
  if (!audioCtx) return;
  if (audioCtx.state === 'suspended') audioCtx.resume();
  audioPlaying = !audioPlaying;
  masterGain.gain.setTargetAtTime(audioPlaying ? 0.055 : 0.0001, audioCtx.currentTime, 0.25);
  if (audioPlaying) setBiomeSound(currentBiome);
  updateAudioBtnLabel();
});
