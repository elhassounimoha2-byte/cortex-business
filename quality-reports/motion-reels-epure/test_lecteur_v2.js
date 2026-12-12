// Test headless : exécute le lecteur v2 et le rendu de contrôle de chaque script.
const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(process.argv[2], 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.error('script introuvable'); process.exit(2); }
const js = m[1];

function stubCtx() {
  const base = {
    canvas: { width: 1080, height: 1920 },
    measureText: (s) => ({ width: String(s == null ? '' : s).length * 30 }),
    getTransform: () => ({ a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 }),
  };
  const grad = { addColorStop() {} };
  return new Proxy(base, {
    get(t, k) {
      if (k in t) return t[k];
      if (k === 'createLinearGradient' || k === 'createRadialGradient' || k === 'createConicGradient')
        return () => grad;
      if (k === 'createPattern') return () => ({});
      if (k === 'gradient' || k === 'getLineDash') return () => [];
      return () => undefined;
    },
    set(t, k, v) { t[k] = v; return true; },
  });
}

const el = () => ({
  style: {}, value: 0, max: 0, checked: false, textContent: '', innerHTML: '',
  files: null,
  addEventListener() {}, appendChild() {}, remove() {},
  getContext: () => stubCtx(),
  width: 1080, height: 1920,
  oncanplay: null, classList: { add() {}, remove() {} },
  querySelector: () => el(),
  setAttribute() {}, getAttribute: () => null,
});

const elements = {};
const documentStub = {
  getElementById: (id) => (elements[id] ||= el()),
  createElement: () => el(),
  body: el(),
  addEventListener() {},
  fonts: { load: () => Promise.resolve(), ready: Promise.resolve(), add() {} },
};

const sandbox = {
  document: documentStub,
  window: { addEventListener() {}, devicePixelRatio: 1, location: { href: 'x' } },
  requestAnimationFrame: () => 0,
  performance: { now: () => 0 },
  Path2D: class { moveTo() {} lineTo() {} bezierCurveTo() {} closePath() {} arc() {} rect() {} },
  OfflineAudioContext: class { constructor() {} },
  AudioContext: class { constructor() {} },
  console, Math, JSON, Number, String, Object, Array, Set, Map, Promise, Date, RegExp,
  parseInt, parseFloat, isNaN, isFinite, Uint8Array, Float32Array,
};
sandbox.globalThis = sandbox;
sandbox.window.document = documentStub;

const vm = require('vm');
const ctx = vm.createContext(sandbox);
try {
  vm.runInContext(js, ctx, { filename: 'lecteur.js' });
} catch (e) {
  console.error('ERREUR chargement lecteur :', e.message);
  process.exit(2);
}

const scriptsDir = process.argv[3];
const files = fs.readdirSync(scriptsDir).filter(f => f.endsWith('.json')).sort();
let bad = 0;
for (const f of files) {
  const cfg = JSON.parse(fs.readFileSync(path.join(scriptsDir, f), 'utf8'));
  try {
    vm.runInContext('MISSING.clear();', ctx);
    vm.runInContext(`(${JSON.stringify('load')})`, ctx); // no-op
    ctx.__cfg = cfg;
    vm.runInContext(`
      load(__cfg);
      collectCues();
      for (let i = 0; i < TOTAL; i += 0.25) render(i);
      render(TOTAL - 0.01);
      if (MISSING.size) throw new Error('icônes inconnues : ' + [...MISSING].join(', '));
    `, ctx);
    const total = vm.runInContext('TOTAL', ctx);
    console.log('✓', f, `${total.toFixed(1)} s — rendu de contrôle OK`);
  } catch (e) {
    bad++;
    console.log('✗', f, '—', e.message);
  }
}
process.exit(bad ? 1 : 0);
