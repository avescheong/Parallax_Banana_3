#!/usr/bin/env node
/**
 * Automated integrity & syntax gate for Hero Kai · Pythonia v5.5 Modular Package.
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const root = path.resolve(__dirname, '..');
const indexPath = path.join(root, 'index.html');
const html = fs.readFileSync(indexPath, 'utf8');

let errors = 0;
function check(cond, msg) {
  if (!cond) { console.error('FAIL:', msg); errors++; }
  else { console.log('PASS:', msg); }
}

const htmlKb = Buffer.byteLength(html, 'utf8') / 1024;
check(htmlKb < 500, `index.html payload ${htmlKb.toFixed(1)} KB (< 500 KB MWG ceiling)`);
check(!/<style[\s>]/i.test(html), 'Zero inline <style> blocks in index.html');
check(!/<script(?![^>]*\bsrc=)/i.test(html), 'Zero inline <script> blocks in index.html');

const cssFiles = ['tokens.css', 'layout.css', 'film.css', 'studio.css', 'atlas.css'];
for (const f of cssFiles) {
  const p = path.join(root, 'css', f);
  check(fs.existsSync(p) && fs.statSync(p).size > 100, `css/${f} present & non-empty`);
}

const jsFiles = ['data.js', 'i18n.js', 'audio.js', 'engine.js', 'studio.js', 'atlas.js'];
for (const f of jsFiles) {
  const p = path.join(root, 'js', f);
  check(fs.existsSync(p) && fs.statSync(p).size > 100, `js/${f} present & non-empty`);
  try {
    execFileSync(process.execPath, ['--check', p], { stdio: 'pipe' });
    console.log(`PASS: node --check js/${f}`);
  } catch (e) {
    console.error(`FAIL: syntax error in js/${f}:`, e.stderr?.toString());
    errors++;
  }
}

// Verify 1:1 asset integrity from js/data.js
const dataSrc = fs.readFileSync(path.join(root, 'js', 'data.js'), 'utf8');
const m = dataSrc.match(/const ASSETS = (\{.*?\});/);
check(Boolean(m), 'ASSETS manifest found in js/data.js');
if (m) {
  const assets = JSON.parse(m[1]);
  const keys = Object.keys(assets);
  let missing = 0;
  for (const k of keys) {
    if (!fs.existsSync(path.join(root, assets[k]))) {
      console.error('MISSING ASSET:', k, assets[k]);
      missing++;
    }
  }
  check(missing === 0, `All ${keys.length} referenced WebP assets exist 1:1 on disk`);
}

if (errors > 0) {
  console.error(`\nVERIFICATION FAILED with ${errors} error(s).`);
  process.exit(1);
}
console.log('\nALL MODULAR CHECKS PASSED (0 errors).');
