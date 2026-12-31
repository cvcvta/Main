// Draws the small icons as PNGs from cam/kit.js: node icons.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const kit = fs.readFileSync(new URL('../cam/kit.js', import.meta.url), 'utf8'), cut = (a, b) => kit.slice(kit.indexOf(a), kit.indexOf(b));
const src = cut('const path =', 'const ASTROID'), b = await chromium.launch(), p = await b.newPage();
const out = await p.evaluate(src => { const f = new Function('VIOLET', 'INK', src + `
  const mk = (w, h, k, d) => { const e = document.createElement('canvas'); e.width = w * k; e.height = h * k; const c = e.getContext('2d'); c.scale(k, k); d(c); return e.toDataURL(); };
  return { g: mk(48, 48, 6, c => logo.g(c, 48)), f: mk(48, 48, 6, c => logo.f(c, 48)), i: mk(48, 48, 6, c => logo.i(c, 48)),
    globe: mk(24, 24, 14, c => path(c, 'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20', 1, null, VIOLET, 1.8)),
    snow: mk(24, 24, 10, c => path(c, 'M12 2v20M3.3 7l17.4 10M20.7 7L3.3 17', 1, null, '#9CC9FF', 2)), bulb: mk(24, 24, 10, c => path(c, BULB, 1, null, VIOLET, 2)),
    check: mk(24, 24, 12, c => path(c, CHECK, 1, null, '#2A3410', 3.2)), arrow: mk(24, 24, 12, c => path(c, 'M5 12h14M13 6l6 6-6 6', 1, null, INK, 2.8)),
    cursor: mk(72, 96, 5, c => { c.translate(6, 6); const q = new Path2D('M3 3 L3 67 L19 52 L31 79 L45 73 L33 46 L56 46 Z'); c.lineJoin = 'round'; c.strokeStyle = INK; c.lineWidth = 8; c.stroke(q); c.fillStyle = '#fff'; c.fill(q); }) };`); return f('#623AEC', '#111115'); }, src);
for (const [n, u] of Object.entries(out)) fs.writeFileSync(new URL(`assets/${n}.png`, import.meta.url), Buffer.from(u.split(',')[1], 'base64')); await b.close(); console.log(Object.keys(out).join(' '));
