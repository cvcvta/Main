/* "One hire", one take. The layouts are mm/index.html's, each at its own place on one sheet of paper; a single camera
   travels between them. Times come from the voiceover (../mm/vo-words.js). */
'use strict';
window.__ready = (async () => {
const S = await openStage(), DUR = 32.3, END = T1(64);
const A = [0, 0], B = [1560, 0], C1 = [3160, 0], C2 = [3160, 1600], D1 = [1560, 2560], D2 = [20, 2560], D3 = [20, 4240], E1 = [1620, 4700], F1 = [1620, 6330];
const gone = (list, t, d = .4) => [list].flat(Infinity).forEach(p => { const a0 = p.a; p.a = q => ev(a0, q) * (1 - E.soft((q - t) / d)); p.on = [p.on ? p.on[0] : -1, Math.min(p.on ? p.on[1] : 1e9, t + d)]; });
const lift = (list, t, d = .62) => [list].flat(Infinity).forEach((p, i) => { const z0 = p.z, a0 = p.a, k = beta(3, 2), s = t + i * .03; Object.assign(p, { z: q => ev(z0, q) + 1100 * k((q - s) / d), dy: track(0).to(s, d, -420, k), a: q => ev(a0, q) * (1 - E.soft((q - s - d * .45) / (d * .5))), on: [p.on[0], s + d] }); });
const cap = (st, text, idx, row, o) => caption(S, st, text, idx, row ? 282 : 196, { z0: row ? 130 : 320, size: 70, weight: 650, ls: -.03, lh: 84, ...o });
const box = (st, x, y, w, h, o = {}) => S.group({ dx: st[0] + x + w / 2, dy: st[1] + y + h / 2, z: 26, w, h, ...o });           // a card's own space: origin at its centre
const CARD = 14, on = (g, o) => ({ parent: g, z: CARD + .6, ...o });
const sheet = (g, r, draw, o = {}) => S.plate({ parent: g, w: g.w, h: g.h, th: CARD, side: '#D8D5DF', den: 1.8, draw: c => { rr(c, 0, 0, g.w, g.h, r, '#fff'); c.save(); c.beginPath(); c.roundRect(0, 0, g.w, g.h, r); c.clip(); draw && draw(c); c.restore(); }, ...o });

/* ---------- A · the invoice: money lifts off it, then it is struck ---------- */
const a1 = cap(A, 'Stop wasting your money', [0, 1, 2, 3], 0), a2 = cap(A, 'on overseas agencies.', [4, 5, 6], 1); Object.assign(a1[0], { z: track(110).to(-.14, .6, 3, E.settle), a: 1, on: [-1, 99] });
const inv = box(A, 110, 560, 860, 820), iy = y => y - 410, ix = x => x - 430;
sheet(inv, 36, c => { circ(c, 104, 100, 44, '#F1ECFD'); c.save(); c.translate(79, 75); path(c, 'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20', 50 / 24, null, VIOLET, 1.8); c.restore();
  type(c, 'Overseas agency', 172, 98, 44, 700, INK); type(c, 'Invoice #2047 · monthly', 172, 136, 26, 550, '#8E8D96', 0); [262, 362, 462].forEach(y => { c.fillStyle = '#EFEDE8'; c.fillRect(60, y, 740, 2); }); type(c, 'Total due', 60, 542, 32, 600, '#5F5E68', 0); });
const items = [['Monthly retainer', '$3,500'], ['Ad management', '$1,000'], ['Rush revisions', '$350']].map(([l, v], i) => { const t = .50 + i * .15, p = S.plate(on(inv, { w: 740, h: 70, y: iy(212 + i * 100 - 2), th: 3, side: SIDE, den: 2.2, draw: c => { type(c, l, 0, 50, 38, 500, INK, 0); type(c, v, 740, 50, 38, 650, INK, 0, 'right'); } })); Object.assign(p, { z: track(420).to(t - .12, .6, CARD + .5, E.settle), a: track(0).to(t - .12, .26, 1, E.soft), on: [t - .12, 99] }); sfx(t + .1, 'tick', .3); return p; });
const TOT = track(0).to(.92, 1.15, 4850, beta(2, 4)), totS = t => '$' + (t < .92 ? 0 : Math.round(TOT(t))).toLocaleString('en-US');
S.plate(on(inv, { w: 760, h: 190, x: ix(60 + 380), y: iy(650), z: CARD + 1, den: 2, key: totS, draw: (c, t) => { c.fontVariantNumeric = 'tabular-nums'; const w = type(c, totS(t), 0, 146, 168, 750, INK, -.05); type(c, '/mo', w + 4, 146, 48, 600, '#5F5E68', -.01); } }));
const STRIKE = T1(6) - .02, strike = S.plate(on(inv, { w: 760, h: 14, x: ix(50 + 380), y: iy(653), z: CARD + 6, th: 9, side: SIDE, den: 2.4, gloss: .08, draw: c => rr(c, 0, 0, 760, 14, 7, INK), on: [STRIKE, 99], clip: t => [-1e5, -1e5, lerp(-390, 400, beta(2, 3)((t - STRIKE) / .30)), 1e5] })); sfx(STRIKE + .06, 'stamp', .5); sfx(1.0, 'cash', .4);
const bills = [...Array(7)].map((_, k) => { const t = .98 + k * .205, d = 1.55, l = beta(3, 2), p = S.plate({ w: 150, h: 84, th: 3, side: '#D6CFBC', den: 2.6, x: A[0] + 800 - (k % 3) * 60, y: A[1] + 1150 - (k % 4) * 46, draw: c => { rr(c, 1, 1, 148, 82, 10, '#F4F1E8', '#DED8C8', 2); type(c, '$', 75, 58, 46, 800, '#6A6350', 0, 'center'); },
  z: track(44).to(t, d, 2850, l), dx: track(0).to(t, d, 150 + (k % 3) * 120, l), dy: track(0).to(t, d, -760 - (k % 2) * 160, l), rx: track(0).to(t, d, -120 - k * 14, E.soft), ry: track(0).to(t, d, (k % 2 ? 80 : -60), E.soft), rz: track(-12).to(t, d, 50 + k * 16, E.soft), on: [t, t + d], a: track(0).to(t, .2, 1, E.soft) }); return p; });

/* ---------- B · Mo and the thermostat dial ---------- */
const MOW = bigWord(S, B, 'Mo.', 120 + 10, 250, { weight: 750, ls: -.055 }); MOW.forEach((p, i) => put(p, drop(T0(8) - .24 + i * .04, 760, 0, .62)));
const b1 = cap(B, 'The AI growth agent', [9, 10, 11, 12], 0), b2 = cap(B, 'for HVAC companies.', [13, 14, 15], 1); lift(MOW, T1(8) + .10, .66);
const GO = T1(15) + .14, DC = [B[0] + 540, B[1] + 1060], AD = [C1[0] + 538, C1[1] + 841], dl = beta(3, 4), GD = 1.18;
const dial = S.group({ dx: track(DC[0]).to(GO, GD, AD[0], dl), dy: track(DC[1]).to(GO, GD, AD[1], dl), s: track(1).to(GO, GD, .36, dl), z: (() => { const z = track(900).to(3.92, .9, 175, E.settle).to(GO, GD, 26 + CARD, dl); return t => z(t) + 420 * Math.sin(Math.PI * clamp((t - GO) / GD)) ** 2; })(),
  rz: track(-70).to(3.92, 1.0, 0, E.settle), rx: track(24).to(3.92, .95, 0, E.settle).by(GO, .6, -34).by(GO + .42, .6, 34), a: track(0).to(3.92, .3, 1, E.soft), on: [3.92, 99] });
const D = 760, pol = (r, d) => [r * Math.cos(d * R), r * Math.sin(d * R)], arcT = track(0).to(4.05, .8, 62, E.settle).to(T0(14) - .1, .5, 72), arcAt = t => Math.round(arcT(t) * 4) / 4, tempAt = t => Math.round(62 + 10 * E.soft((t - T0(14) + .06) / .42)) + '°';
S.plate({ parent: dial, w: D, h: D, den: 1.5, th: 0, z: .8, cast: 0, draw: c => { c.translate(380, 380); circ(c, 0, 0, 300, null, '#E2DDF0', 3); c.strokeStyle = '#C4C3C6'; c.lineWidth = 3; c.lineCap = 'round'; for (let k = 0; k <= 54; k++) { const d = 135 + k * 5, a = pol(318, d), b = pol(k % 5 ? 334 : 344, d); c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); } } });
const arcP = (c, a, col) => { c.translate(380, 380); c.beginPath(); c.arc(0, 0, 362, 135 * R, (135 + 270 * a / 100) * R); c.strokeStyle = col; c.lineWidth = 13; c.lineCap = 'round'; c.stroke(); };
S.plate({ parent: dial, w: D, h: D, den: 1.5, th: 12, side: '#CFC8E4', draw: c => arcP(c, 100, '#E9E4F6') });
S.plate({ parent: dial, w: D, h: D, den: 1.5, th: 0, z: 13, cast: 0, key: arcAt, draw: (c, t) => arcAt(t) > .2 && arcP(c, arcAt(t), VIOLET) });
S.plate({ parent: dial, w: 200, h: 90, y: 328, den: 2.4, z: 2, key: tempAt, draw: (c, t) => type(c, tempAt(t), 104, 67, 64, 750, INK, -.03, 'center') });
sfx(4.2, 'tick', .3); sfx(T0(14), 'toggle', .4, 1); sfx(4.08, 'bloop', .55);

/* ---------- C1 · the ad: Mo writes it, it goes live ---------- */
const c1a = cap(C1, 'He writes your ads,', [16, 17, 18, 19], 0), c1b = cap(C1, 'runs them,', [20, 21], 1);
const ad = box(C1, 110, 560, 860, 740), ax = x => x - 430, ay = y => y - 370;
sheet(ad, 36, c => { circ(c, 72, 62, 32, '#1D2B45'); c.save(); c.translate(53, 43); path(c, 'M12 2v20M3.3 7l17.4 10M20.7 7L3.3 17', 38 / 24, null, '#9CC9FF', 2); c.restore(); type(c, 'Your HVAC Co.', 122, 60, 34, 700, INK, -.015); type(c, 'Sponsored', 122, 90, 24, 500, '#8E8D96', 0);
  const g = c.createLinearGradient(200, 120, 500, 440); g.addColorStop(0, '#DCEAFF'); g.addColorStop(.7, '#F3F7FF'); c.fillStyle = g; c.fillRect(0, 120, 860, 320); });
const TY = [['AC not keeping up?', T0(17) - .04, .72], ['Same-day repair from local pros.', T0(17) + .78, .62]], nAt = (k, t) => { const [s, a, d] = TY[k]; let n = 0; for (let i = 0; i < s.length; i++) if (t >= a + d * (i + .35 * Math.sin(i * 2.4)) / s.length) n = i + 1; return n; };
const field = (k, size, wt, ls, col, x, y) => { const [s, a, d] = TY[k], live = t => t >= a - .05 && t < (k ? 10.1 : TY[1][1] - .02); return S.plate(on(ad, { w: 780, h: size * 1.3, x: ax(x + 390), y: ay(y), z: CARD + 1, den: 2.4, key: t => nAt(k, t) + (live(t) ? 100 : 0), draw: (c, t) => { const w = type(c, s.slice(0, nAt(k, t)), 0, size * 1.01, size, wt, col, ls); if (live(t)) rr(c, w + 5, size * .15, 5, size * 1.02, 2, VIOLET); } })); };
field(0, 56, 750, -.03, INK, 44, 502); field(1, 32, 500, 0, '#5F5E68', 46, 566); TY.forEach(([s, a, d]) => { for (let i = 0; i < s.length; i += 2) sfx(a + d * i / s.length, 'key', .18, i); });
['g', 'f', 'i'].forEach((n, i) => { const t = T0(20) - .02 + i * .13, x = ax(44 + i * 150 + 22), y = ay(670), P = o => S.plate(on(ad, { w: 44, h: 44, x, y, den: 3.4, pad: 8, ...o }));
  P({ draw: c => { c.filter = 'grayscale(1)'; c.globalAlpha = .35; logo[n](c, 44); }, a: track(1).to(t, .3, 0, E.soft) }); P({ th: 5, side: '#C9C5D6', draw: c => logo[n](c, 44), a: track(0).to(t, .25, 1, E.soft), z: track(CARD + 1).to(t, .3, CARD + 34, E.soft).to(t + .22, .5, CARD + 1) });
  S.plate(on(ad, { w: 76, h: 38, x: ax(44 + i * 150 + 88), y: ay(671), den: 3.4, th: 7, side: LIME_E, pad: 10, draw: c => { rr(c, 0, 0, 76, 38, 19, LIME); type(c, 'Live', 38, 27, 22, 750, LIME_INK, 0, 'center'); }, z: track(560).to(t, .55, CARD, E.settle), a: track(0).to(t, .24, 1, E.soft), on: [t, 99] })); sfx(t + .12, 'toggle', .35, i); });

/* ---------- C1 to C2 · "Book now" is tapped, lifts off, turns over and is the first booked job ---------- */
const PRESS1 = 9.98, OFF = PRESS1 + .10, LAND = OFF + .86, SLOT = (c, r) => [130 + c * 172 + 80 - 500, 210 + r * 190 + 88 - 500];
const cal = box(C2, 40, 520, 1000, 1000), [s0x, s0y] = SLOT(0, 0), JT0 = [cal.dx + s0x, cal.dy + s0y], BK = [C1[0] + 110 + 616 + 105, C1[1] + 560 + 630 + 40], fl = beta(3, 3);
const fx = track(BK[0]).to(OFF, LAND - OFF, JT0[0], fl), fy = track(BK[1]).to(OFF, LAND - OFF, JT0[1], fl), fp = t => clamp((t - OFF) / (LAND - OFF)), turn = t => 180 * E.soft((fp(t) - .06) / .80);
const fz = t => 26 + CARD + (t < OFF ? -9 * Math.sin(Math.PI * clamp((t - PRESS1 + .05) / .2)) : 640 * 4 * fp(t) * (1 - fp(t)) * .9), HALF = (() => { let a = OFF, b = LAND; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; turn(m) < 90 ? a = m : b = m; } return a; })();
const TILE = (n, o) => S.plate({ w: 160, h: 176, th: 12, side: LIME_E, gloss: .03, den: 2.2, draw: c => { rr(c, 0, 0, 160, 176, 20, LIME); c.font = (/Maint/.test(n) ? 22 : 25) + 'px Inter'; c.font = '750 ' + c.font; c.letterSpacing = '-.25px'; c.fillStyle = LIME_INK; let l = '', y = 39; for (const w of n.split(' ')) { if (l && c.measureText(l + ' ' + w).width > 130) { c.fillText(l, 16, y); y += 28; l = w; } else l = l ? l + ' ' + w : w; } c.fillText(l, 16, y); type(c, 'BOOKED', 16, 158, 18, 800, LIME_INK, .1); }, ...o });
const book = S.plate({ w: 210, h: 80, th: 13, side: SIDE, gloss: .10, den: 2.6, x: fx, y: fy, z: fz, rx: t => -turn(t), sx: t => lerp(1, .8, E.soft(turn(t) / 90)), sy: t => lerp(1, 1.5, E.soft(turn(t) / 90)), on: [-1, HALF], draw: c => { rr(c, 0, 0, 210, 80, 40, INK); type(c, 'Book now', 105, 51, 30, 700, '#fff', 0, 'center'); } });
sfx(PRESS1, 'click', .55); sfx(OFF + .12, 'whoosh', .3, .3);
const CUR = 'M3 3 L3 67 L19 52 L31 79 L45 73 L33 46 L56 46 Z';
function cursor(tx, ty, t0, tp, t1, z) { const e = beta(2, 5); return S.plate({ w: 64, h: 90, th: 8, side: '#2A2A30', den: 4, x: tx + 29, y: ty + 42, dx: track(620).to(t0, tp - t0 - .12, 0, e).to(t1, .7, 360, beta(3, 2)), dy: track(720).to(t0, tp - t0 - .12, 0, e).to(t1, .7, 640, beta(3, 2)), z: (() => { const q = track(1500).to(t0, tp - t0 - .1, z + 46, e).to(tp - .09, .09, z + 6, E.soft).to(tp + .03, .22, z + 46).to(t1, .7, 1500, beta(3, 2)); return q; })(), ry: track(-30).to(t0, tp - t0, -8, e), rx: track(-26).to(t0, tp - t0, -10, e), rz: track(-24).to(t0, tp - t0, 0, e), a: track(0).to(t0, .2, 1, E.soft), on: [t0, t1 + .7], draw: c => { const p = new Path2D(CUR); c.lineJoin = 'round'; c.strokeStyle = '#111115'; c.lineWidth = 8; c.stroke(p); c.fillStyle = '#fff'; c.fill(p); } }); }
const cu1 = cursor(BK[0] + 10, BK[1] + 12, 9.12, PRESS1, OFF + .02, 26 + CARD + 13);

/* ---------- C2 · the week fills ---------- */
const c2a = cap(C2, 'and fills your calendar', [22, 23, 24, 25], 0), c2b = cap(C2, 'with booked jobs.', [26, 27, 28], 1);
sheet(cal, 36, c => { type(c, 'This week', 50, 106, 52, 750, INK, -.03); ['MON', 'TUE', 'WED', 'THU', 'FRI'].forEach((d, i) => type(c, d, 210 + i * 172, 184, 24, 700, '#8E8D96', .14, 'center')); ['8a', '10a', '1p', '3p'].forEach((d, r) => type(c, d, 30, 250 + r * 190, 24, 650, '#8E8D96', 0)); for (let q = 0; q < 5; q++) for (let r = 0; r < 4; r++) rr(c, 130 + q * 172, 210 + r * 190, 160, 176, 20, '#F1F0EC'); });
const JOBS = [[0, 0, 'AC tune-up'], [2, 1, 'Furnace repair'], [4, 0, 'Heat pump install'], [1, 2, 'Duct cleaning'], [3, 3, 'Thermostat install'], [0, 2, 'AC repair'], [2, 3, 'Mini-split install'], [4, 2, 'Boiler service'], [1, 0, 'Filter change'], [3, 1, 'Emergency heat'], [0, 3, 'Maintenance plan'], [2, 0, 'AC install'], [4, 3, 'Air quality check'], [1, 1, 'Vent cleaning'], [3, 0, 'AC tune-up'], [0, 1, 'Furnace tune-up']];
const JT = JOBS.map((_, i) => LAND + 1.10 * (1 - (1 - i / 15) ** 1.35));
const job0 = TILE(JOBS[0][2], { x: fx, y: fy, z: fz, rx: t => 180 - turn(t), sx: t => lerp(1.05, 1, E.soft(turn(t) / 90 - 1)), sy: t => lerp(.68, 1, E.soft(turn(t) / 90 - 1)), on: [HALF, 99] }); sfx(LAND, 'chip', .4, 0);
const jobs = JOBS.slice(1).map(([c, r, n], k) => { const [x, y] = SLOT(c, r), t = JT[k + 1]; sfx(t, 'chip', .26, k + 1); return TILE(n, { parent: cal, x, y, z: track(1150).to(t - .42, .66, CARD, beta(3, 5)), rx: track(-24 + (k % 3) * 9).to(t - .42, .6, 0, E.soft), ry: track((k % 2 ? 1 : -1) * 20).to(t - .42, .6, 0, E.soft), a: track(0).to(t - .42, .26, 1, E.soft), on: [t - .42, 99] }); });
const cN = t => { let n = 0; for (const j of JT) if (t >= j) n++; return Math.max(1, n); }, cS = t => cN(t) + (cN(t) === 1 ? ' job' : ' jobs') + ' booked', DING = T1(28) + .02; sfx(DING, 'ding', .5);
S.plate(on(cal, { w: 440, h: 84, x: 500 - 44 - 220, y: 76 - 500, th: 12, side: LIME_E, gloss: .03, den: 2.2, on: [LAND - .14, 99], a: track(0).to(LAND - .14, .24, 1, E.soft), z: t => CARD + 420 * (1 - E.settle((t - LAND + .14) / .6)) + 46 * E.glide((t - DING + .1) / .3) * (1 - E.glide((t - DING - .2) / .7)), key: cN, draw: (c, t) => { c.font = '750 44px Inter'; c.letterSpacing = '-.88px'; const w = c.measureText('16 jobs booked').width + 114, x = 440 - w; rr(c, x, 0, w, 84, 42, LIME); c.save(); c.translate(x + 30, 22); path(c, CHECK, 40 / 24, null, LIME_INK, 3.2); c.restore(); type(c, cS(t), x + 82, 58, 44, 750, LIME_INK); } }));

/* ---------- D1 · Saturday night: the hours run by until 2:14 AM is booked ---------- */
const d1 = cap(D1, 'Works 24/7,', [29, 30], 0), night = box(D1, 120, 520, 840, 1020);
sheet(night, 36, c => { type(c, 'Saturday', 54, 96, 52, 750, INK, -.03); type(c, 'Night shift', 786, 90, 32, 600, '#8E8D96', 0, 'right'); });
const LATE = T0(31) + .02, sy = track(330).to(12.75, LATE - 12.75 + .22, -1235, beta(3, 4)), top0 = 150 - 510;
const win = pc => t => { const oy = pc(t); return [-1e5, top0 - oy, 1e5, 510 - 6 - oy]; };                                    // the card's window onto the strip, in the strip's own space
const strip = S.plate(on(night, { w: 840, h: 2200, den: 1.7, cast: 0, y: t => top0 + sy(t) + 1100, clip: win(t => top0 + sy(t) + 1100), draw: c => ['6 PM', '7 PM', '8 PM', '9 PM', '10 PM', '11 PM', '12 AM', '1 AM', '2 AM', '3 AM', '4 AM'].forEach((h, i) => { c.fillStyle = '#EFEDE8'; c.fillRect(0, i * 200, 840, 2); type(c, h, 54, i * 200 + 59, 40, 650, '#8E8D96', 0); }) }));
const late = S.plate(on(night, { w: 560, h: 176, th: 14, side: LIME_E, gloss: .03, den: 2, x: 230 + 280 - 420, y: t => top0 + sy(t) + 1612 + 88, z: track(980).to(LATE - .36, .74, CARD, beta(3, 5)), rx: track(-30).to(LATE - .36, .7, 0, E.soft), a: track(0).to(LATE - .36, .25, 1, E.soft), on: [LATE - .36, 99], draw: c => { rr(c, 0, 0, 560, 176, 24, LIME); type(c, '2:14 AM', 30, 81, 66, 800, LIME_INK, -.035); type(c, 'Emergency heat', 30, 131, 32, 650, LIME_INK, 0); type(c, 'BOOKED', 532, 48, 22, 800, LIME_INK, .12, 'right'); } })); sfx(LATE + .05, 'check', .5, 1);

/* ---------- D2, D3 · the joke and the ideas ---------- */
const d2 = cap(D2, 'never asks for a raise,', [33, 34, 35, 36, 37], 0), BUB = T0(37) - .16;
const bub = S.plate({ w: 330, h: 124, x: D2[0] + 600 + 165, y: D2[1] + 1050 + 62, th: 12, side: '#D2CEDF', den: 2.4, draw: c => { c.beginPath(); c.roundRect(0, 0, 330, 101, 36); c.moveTo(46, 100); c.lineTo(66, 121); c.lineTo(86, 100); c.fillStyle = '#fff'; c.fill(); type(c, 'Raise? Nah.', 165, 66, 44, 750, INK, -.02, 'center'); }, z: track(120).to(BUB, .5, 250, E.settle), s: track(.3).to(BUB, .46, 1, E.settle), dx: track(-110).to(BUB, .46, 0, E.settle), dy: track(90).to(BUB, .46, 0, E.settle), a: track(0).to(BUB, .16, 1, E.soft), on: [BUB, 99] }); sfx(BUB + .05, 'pop', .3, 1.1);
const d3 = cap(D3, 'never runs out of ideas.', [38, 39, 40, 41, 42], 0), IDEA0 = T0(40) - .20;
const ideas = [['Summer tune-up promo', 520, 900, 'r', 210], ['5 signs your AC is failing', 572, 935, 'l', 60], ['Before & after: new furnace', 630, 1100, 'l', 250], ['Review reel', 735, 1250, 'l', 90], ['Filter reminder email', 560, 1620, 'l', 230], ['Holiday heating check', 505, 1585, 'r', 80], ['Thermostat meme', 345, 1420, 'r', 260], ['Heat pump rebate explainer', 452, 1062, 'r', 40]].map(([s, px, py, side, z], i) => { const w = S.measure(s, { size: 26, weight: 650, ls: 0 }) + 88, X = side === 'r' ? px - w / 2 : px + w / 2, x = 540 + (X - 540) * .92, y = 1000 + (py - 1000) * .96, t = IDEA0 + i * .062, e = beta(2, 5); sfx(t + .06, 'pop', .16, 1.2 + i * .06);
  return S.plate({ w, h: 60, x: D3[0] + x, y: D3[1] + y, th: 8, side: '#D2CEDF', den: 2.8, dx: track(540 - x).to(t, .8, 0, e), dy: track(1330 - y).to(t, .8, 0, e), z: (() => { const q = track(120).to(t, .85, z, e), f = i * 1.7; return u => q(u) + 9 * Math.sin(u * 1.5 + f); })(), s: track(.3).to(t, .7, 1, e), ry: track(side === 'r' ? -50 : 50).to(t, .9, side === 'r' ? 7 : -7, e), a: track(0).to(t, .16, 1, E.soft), on: [t, 99], draw: c => { rr(c, 0, 0, w, 60, 30, '#fff'); c.save(); c.translate(24, 15); path(c, BULB, 30 / 24, null, VIOLET, 2); c.restore(); type(c, s, 64, 40, 26, 650, INK, 0); } }); });

/* ---------- E · the staff badge, turning on its lanyard ---------- */
const e1 = cap(E1, 'He’s the best team member', [43, 44, 45, 46, 47], 0), e2 = cap(E1, 'you’ll ever find.', [48, 49, 50], 1), e3 = cap(E1, 'The best hire', [51, 52, 53], 0), e4 = cap(E1, 'you’ll ever make.', [54, 55, 56], 1), f1 = cap(E1, 'Click the link below', [57, 58, 59, 60], 0);
lift([e1, e2], T1(50) + .10); lift([e3, e4], T1(56) + .16);
const W0 = 18.15, sw = (a, w, k, f = 0) => t => a * Math.exp(-k * Math.max(0, t - W0)) * Math.cos(w * (t - W0) + f), BZ = 110;
const hang = S.group({ dx: E1[0] + 540, dy: E1[1] - 100, z: BZ, rz: sw(9, 4.3, 1.75), rx: sw(-13, 5.1, 1.7, .5), ry: sw(38, 3.6, 1.9, .3), on: [17.9, 26] });
S.plate({ parent: hang, w: 56, h: 1130, y: -500 + 565, z: 0, th: 0, side: '#3F22B4', den: 1.6, draw: c => { const g = c.createLinearGradient(0, 0, 56, 0); g.addColorStop(0, '#5130D6'); g.addColorStop(.45, '#6A45F0'); g.addColorStop(1, '#5130D6'); c.fillStyle = g; c.fillRect(0, 980, 56, 150); c.globalCompositeOperation = 'destination-in'; const m = c.createLinearGradient(0, 980, 0, 1060); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(1, '#000'); c.fillStyle = m; c.fillRect(0, 0, 56, 1130); } });
S.plate({ parent: hang, w: 700, h: 1000, y: 1100, th: 18, side: '#CFCBDB', den: 1.8, gloss: .02, draw: c => { rr(c, 0, 0, 700, 1000, 44, '#fff'); rr(c, 290, 34, 120, 22, 11, '#E4E1EC'); const g = c.createRadialGradient(320, 200, 0, 350, 246, 150); g.addColorStop(0, '#F6F3FF'); g.addColorStop(1, '#E0D9F5'); circ(c, 350, 246, 150, g); type(c, 'Mo', 346, 430 + 134, 150, 800, INK, -.055, 'center'); type(c, 'AI growth agent', 350, 600 + 46, 44, 600, '#5F5E68', -.015, 'center'); const w = S.measure('personaos', { size: 44, weight: 700, ls: -.035 }), x = 350 - (54 + w) / 2; c.save(); c.translate(x + 20, 907); c.scale(20, 20); c.fillStyle = VIOLET; c.fill(new Path2D(ASTROID)); c.restore(); type(c, 'personaos', x + 54, 922, 44, 700, INK, -.035); } });
S.plate({ parent: hang, w: 324, h: 324, y: 846, z: 18, th: 7, side: '#D3CBEC', den: 2, draw: c => circ(c, 162, 162, 155, null, '#F1EDFC', 12) });
S.plate({ parent: hang, w: 100, h: 66, y: 603, z: 14, th: 16, side: '#8F8B9C', gloss: .14, den: 2.6, draw: c => { const g = c.createLinearGradient(0, 0, 0, 66); g.addColorStop(0, '#EDEBF2'); g.addColorStop(1, '#B9B6C4'); rr(c, 0, 0, 100, 66, 16, g); } });
sfx(18.7, 'swish', .35);

/* ---------- E2, F · "Hire Mo" is clicked, lifts off the badge and comes down as the browser's address bar ---------- */
const HI = T0(53) - .24, PRESS2 = T1(57) + .06, UP = PRESS2 + .20, DN = UP + .92, BAR = [F1[0] + 540, F1[1] + 960], HB = [E1[0] + 540, E1[1] + 1272], hf = beta(3, 4);
const hp = t => clamp((t - UP) / (DN - UP)), ht = t => 180 * E.soft((hp(t) - .05) / .8), HH = (() => { let a = UP, b = DN; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; ht(m) < 90 ? a = m : b = m; } return a; })();
const hx = track(HB[0]).to(UP, DN - UP, BAR[0], hf), hy = track(HB[1]).to(UP, DN - UP, BAR[1], hf), HZ = BZ + 18, hz0 = track(900).to(HI, .7, HZ + 4, beta(3, 5)).to(UP, DN - UP, 0, E.soft), hz = t => hz0(t) - 10 * Math.sin(Math.PI * clamp((t - PRESS2 + .05) / .2)) + 460 * 4 * hp(t) * (1 - hp(t));
S.plate({ w: 520, h: 124, th: 18, side: SIDE, gloss: .10, den: 2, x: hx, y: hy, z: hz, rx: t => -ht(t), sx: t => lerp(1, 1.2, E.soft(ht(t) / 90)), a: track(0).to(HI, .25, 1, E.soft), on: [HI, HH], draw: c => { rr(c, 0, 0, 520, 124, 62, INK); const w = S.measure('Hire Mo', { size: 52, weight: 750, ls: -.025 }), x = 260 - (w + 90) / 2; type(c, 'Hire Mo', x, 81, 52, 750, '#fff', -.025); circ(c, x + w + 54, 62, 36, LIME); c.translate(x + w + 35, 43); path(c, 'M5 12h14M13 6l6 6-6 6', 38 / 24, null, INK, 2.8); } });
sfx(HI + .3, 'pop', .25, 1); sfx(PRESS2, 'click', .55); sfx(UP + .15, 'whoosh', .32, .4);
const cu2 = cursor(HB[0] + 150, HB[1] + 26, PRESS2 - .82, PRESS2, UP + .02, HZ + 22);

/* ---------- G · the address types, is clicked, and becomes the logo ---------- */
const f2 = cap(F1, 'to get started today.', [61, 62, 63, 64], 1), ADDR = 'www.personaos.com', GF = 50, BT = 16;
const GAPS = [.8, .8, .9, 1.5, 1, .9, 1, .9, 1, .9, 1.1, .9, 1.3, 1, .9, .9], KEYT = [END + .15]; GAPS.forEach(g => KEYT.push(KEYT[KEYT.length - 1] + g * 4 / GAPS.reduce((a, b) => a + b))); KEYT.forEach((t, k) => sfx(t, 'key', .28, k));
const LASTK = KEYT[16], CLICK = LASTK + .98, MORPH = CLICK + .10, MD = .95, u = t => clamp((t - MORPH) / MD), U = (a, b) => t => E.glide((u(t) - a) / (b - a)), out = U(0, .32), move = U(.06, 1), grow = U(.10, 1), sink = U(.12, .52);
const dip = t => -7 * Math.sin(Math.PI * clamp((t - CLICK + .04) / .24));
S.plate({ w: 760, h: 124, th: BT, side: '#D2CEDF', den: 2, x: hx, y: hy, z: t => (t < DN ? hz(t) : 0) + dip(t) - (BT + 5) * sink(t), rx: t => 180 - ht(t), sx: t => lerp(.82, 1, E.soft(ht(t) / 90 - 1)), a: t => 1 - U(.30, .62)(t), on: [HH, MORPH + MD], draw: c => rr(c, 0, 0, 760, 124, 38, '#fff') });
const wA = S.measure(ADDR, { size: GF, weight: 700, ls: -.01 }), tO = { size: GF, weight: 700, ls: -.01, lh: 1, left: F1[0] + 568 - wA / 2, top: F1[1] + 960 - .591 * GF, split: 'char', th: 4, side: SIDE, den: 5, pad: 8 }, typed = S.text(ADDR, tO);
const wl = S.measure('personaos', { size: 100, weight: 600, ls: -.035 }) / 100, FS = 700 / (1.24 + wl), left = 540 - 350, R1 = .405 * FS, SX = F1[0] + left + R1, SY = F1[1] + 960 - .08 * FS;
const logoL = S.text('personaos', { size: FS, weight: 600, ls: -.035, lh: 1, left: F1[0] + left + 1.24 * FS, top: F1[1] + 960 - .591 * FS, split: 'char', th: 17, side: SIDE, gloss: .09, den: 2.6 });
typed.forEach((p, i) => { const t = KEYT[i], mid = i > 3 && i < 13, pur = i === 11 || i === 12, z0 = track(BT + 26).to(t, .18, BT, E.settle); Object.assign(p, { on: [t, MORPH + MD], tint: pur ? [.384, .227, .925, 1] : null, a: q => (q < t + .1 ? E.soft((q - t) / .08) : 1) * (1 - (mid ? U(.30, .52)(q) : out(q))) });
  if (mid) { const L = logoL[i - 4], x0 = p.x, x1 = L.x, y0 = p.y, y1 = L.y, k0 = GF / FS, zz = q => 70 * Math.sin(Math.PI * clamp(u(q))) ** 2; p.z = q => z0(q) + dip(q) - BT * sink(q) + zz(q); p.x = q => lerp(x0, x1, move(q)); p.y = q => lerp(y0, y1, move(q)); p.s = q => lerp(1, 1 / k0, grow(q));
    Object.assign(L, { x: p.x, y: p.y, s: q => lerp(k0, 1, grow(q)), z: q => lerp(BT + 4 - 17, 0, move(q)) + zz(q), a: q => U(.04, .30)(q), on: [MORPH, 99], tint: pur ? q => [.384, .227, .925, 1 - U(.40, .85)(q)] : null }); }
  else p.z = q => z0(q) + dip(q) - 26 * out(q); });
const nT = t => { let n = 0; for (const k of KEYT) if (t >= k) n++; return n; }, cx = i => (i ? (i < 17 ? typed[i].left : typed[16].right) : typed[0].left), caretX = track(cx(0) + 3); KEYT.forEach((t, i) => caretX.to(t, .10, cx(i + 1) + 3, E.soft));
S.plate({ w: 4, h: 58, th: 5, side: '#4322B4', den: 5, pad: 8, x: caretX, y: F1[1] + 960, z: t => BT + dip(t), a: t => E.soft((t - DN) / .2) * (1 - E.soft((t - CLICK) / .12)) * (t > LASTK + .3 ? .5 + .5 * Math.cos((t - LASTK - .3) * 7) : 1), on: [DN, CLICK + .15], draw: c => rr(c, 0, 0, 4, 58, 2, VIOLET) });
/* the magnifier's lens pinches into the sparkle while its handle retracts */
const mixc = (a, b, k) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join(',')})`, IC = [17, 17, 21], PC = [98, 58, 236], io = p => E.glide(p);
const lens = S.plate({ w: 130, h: 130, den: 5, pad: 4, cast: 1, x: t => lerp(F1[0] + 244, SX, move(t)), y: t => lerp(F1[1] + 954, SY, move(t)), z: t => BT + 2 + dip(t) - BT * sink(t) + 70 * Math.sin(Math.PI * u(t)) ** 2 + 16 * move(t), a: t => E.soft((t - DN + .1) / .3) * (1 - U(.86, 1)(t)), on: [DN - .1, MORPH + MD], key: t => Math.round(u(t) * 240), draw: (c, t) => { const q = u(t), r = lerp(13, R1, grow(t)), pw = 1 + 2 * io(clamp((q - .1) / .75)), col = mixc(IC, PC, io(clamp((q - .1) / .5))), sw = 5.5 * (1 - clamp((q - .15) / .45)), hl = 12 * (1 - clamp(q / .4) ** 3); c.translate(65, 65); c.beginPath(); for (let k = 0; k < 120; k++) { const a = k / 60 * Math.PI, C = Math.cos(a), s = Math.sin(a); c.lineTo(Math.sign(C) * Math.abs(C) ** pw * r, Math.sign(s) * Math.abs(s) ** pw * r); } c.closePath(); c.globalAlpha = io(clamp((q - .15) / .45)); c.fillStyle = VIOLET; c.fill(); c.globalAlpha = 1; c.strokeStyle = col; c.lineCap = c.lineJoin = 'round'; if (sw > .05) { c.lineWidth = sw; c.stroke(); } if (hl > .2 && sw > .05) { c.beginPath(); c.moveTo(-r * .7071, r * .7071); c.lineTo(-r * .7071 - hl * .7071, r * .7071 + hl * .7071); c.stroke(); } } });
S.plate({ w: 2 * R1, h: 2 * R1, x: SX, y: SY, th: 17, side: '#4322B4', gloss: .08, den: 3, z: t => 70 * Math.sin(Math.PI * u(t)) ** 2 * (u(t) < 1 ? 1 : 0), a: t => U(.80, .96)(t), on: [MORPH + MD * .8, 99], draw: c => { c.translate(R1, R1); c.scale(R1, R1); c.fillStyle = VIOLET; c.fill(new Path2D(ASTROID)); } });
const cu3 = cursor(F1[0] + 632, F1[1] + 1004, LASTK + .16, CLICK, CLICK + .12, BT + 6); sfx(CLICK, 'click', .55); sfx(MORPH + .08, 'whoosh', .24, .5); sfx(MORPH + MD - .2, 'shimmer', .6);

/* ---------- Mo ---------- */
const fly = beta(2, 2), SHK = [T0(34) - .02, T0(37) - .1];
S.mo = performer([A[0] + 860, A[1] + 1800, 250, 2700], [
  [3.36, 4.46, DC[0], DC[1], 250, { e: beta(3, 4) }],
  [GO + .02, GO + 1.22, C1[0] + 905, C1[1] + 1045, 75, { arc: 230, z: 40, e: beta(3, 4) }],
  [OFF + .42, LAND + .84, C2[0] + 955, C2[1] + 468, 59, { arc: 560, e: fly }],
  [12.52, 13.46, D1[0] + 890, D1[1] + 1590, 75, { arc: 520, e: beta(2, 3) }],
  [T1(32) - .10, 15.20, D2[0] + 540, D2[1] + 1330, 165, { arc: 380, e: beta(3, 4) }],
  [T1(37) + .06, 17.10, D3[0] + 540, D3[1] + 1330, 165, { arc: 340, e: beta(3, 4) }],
  [T1(42) + .06, 19.62, E1[0] + 540, E1[1] + 746, 134, { arc: 640, z: BZ - 40, e: beta(3, 3) }],
], { life: [3.30, 26], gaze: [[0, 0, 0], [3.9, 0, 0], [T0(14) - .1, .85, -.5], [T1(15) - .1, 0, 0], [GO, .8, 0], [8.4, -.85, .3], [9.6, -.4, .8], [10.3, -.2, .8], [11.2, -.6, .7], [12.0, 0, .1], [12.5, -.8, .3], [13.5, -.85, -.35], [T1(32), -.7, 0], [15.0, 0, 0], [T1(37) + .02, 0, .7], [16.9, 0, 0], [18.0, .7, .1], [19.5, 0, 0], [PRESS2 - .5, .1, .7], [UP + .3, 0, .85]],
  blink: [4.7, 6.3, 9.2, 11.6, 14.1, T1(37) - .02, 17.1, 20.2, T0(53) + .2], happy: [[T1(15) - .3, T1(15) + .12], [T1(28) - .2, 12.5], [IDEA0 + .25, 18.0], [T0(48), T1(50) + .3], [T0(54), PRESS2 - .5]], shake: [SHK] });
[3.5, GO, OFF + .1, 12.6, T1(32) + .1, T1(37) + .12, T1(42) + .2].forEach(t => sfx(t + .1, 'swish', .22, .4));

/* what the camera has left behind lets go of the page */
gone([a1, a2, inv, strike], 4.0); gone([b1, b2], 8.0); gone([c1a, c1b, ad, dial], 10.75); gone([cal, job0, c2a, c2b], 13.3); gone([night, d1], 14.95); gone([d2, bub], 16.75); gone([d3, ideas], 19.0); gone([f1], 25.0); gone([f2], 25.75, .5);

/* ---------- the camera ---------- */
const at = (s, x = 540, y = 960) => ({ x: s[0] + x, y: s[1] + y }), fly2 = whip, LX = F1[0], LY = F1[1];
const cam = rig({ ...at(A, 342, 262), d: .34, yaw: -36, pitch: 46, roll: -7, A: 22, fz: 8 }), hold = (a, b, o) => cam.move(a, b - a, o, E.soft, 0);
cam.move(-.12, 2.05, { ...at(A, 540, 812), d: .97, yaw: 9, pitch: 9, roll: 0, A: 16, fz: 30 }, fly2); hold(1.7, 3.8, { d: .90, yaw: -10, pitch: 13 });
cam.move(3.34, 1.25, { ...at(B, 540, 850), d: .96, yaw: 9, pitch: 5, A: 10, fz: 110 }, fly2); cam.yaw.by(3.3, .7, -26).by(3.75, 1.1, 26); cam.roll.by(3.3, .7, 5).by(3.75, 1.0, -5); hold(4.6, 7.6, { d: .88, yaw: -10, pitch: 9 });
cam.move(GO + .02, 1.3, { ...at(C1, 540, 800), d: .98, yaw: -13, pitch: 14, A: 15, fz: 40 }, fly2); cam.roll.by(GO, .8, 6).by(GO + .6, .9, -6); hold(8.3, 10.2, { d: .92, yaw: 8, pitch: 16, y: C1[1] + 800 });
cam.move(PRESS1 - .06, 1.10, { ...at(C2, 440, 760), d: .80, yaw: -12, pitch: 38, fz: 50 }, fly2); cam.A.by(10.2, .6, 12).by(11.0, .9, -11);
cam.move(LAND - .36, 1.55, { ...at(C2, 540, 870), d: 1.10, yaw: 8, pitch: 8 }, E.glide); hold(12.0, 13.1, { yaw: 3 });
cam.move(12.42, 1.35, { ...at(D1, 540, 880), d: .93, yaw: -10, pitch: 10 }, fly2); cam.yaw.by(12.4, .7, 24).by(12.9, 1.1, -24); cam.roll.by(12.4, .8, -7).by(13.0, 1.0, 7); cam.pitch.by(12.45, .7, 18).by(12.95, 1.1, -18); hold(13.6, 14.7, { d: .87, yaw: 3 });
cam.move(T1(32) - .17, 1.05, { ...at(D2, 540, 850), d: .93, yaw: 10, pitch: 6, fz: 90 }, fly2); cam.yaw.by(14.3, .65, 20).by(14.75, .95, -20); hold(15.1, 16.4, { d: .86, yaw: -7, pitch: 9 });
cam.move(T1(37) + .02, 1.1, { ...at(D3, 540, 900), d: .99, yaw: -13, pitch: 6 }, fly2); cam.pitch.by(16.05, .6, -20).by(16.45, .9, 20); hold(16.9, 18.4, { d: .95, yaw: 12, pitch: 10 }); cam.fz.to(16.8, .8, 170);
cam.move(T1(42) + .0, 1.62, { ...at(E1, 540, 850), d: .97, yaw: -12, pitch: 7, fz: 130 }, fly2); cam.yaw.by(17.95, .95, -18).by(18.6, 1.2, 18); cam.pitch.by(18.0, .9, 22).by(18.6, 1.2, -22); hold(19.5, 21.4, { d: .91, yaw: 9 }); hold(21.2, 24.5, { d: .87, yaw: -8, pitch: 12, y: E1[1] + 830 });
cam.move(UP - .02, 1.15, { ...at(F1, 540, 800), d: .92, yaw: 7, pitch: 6, fz: 20 }, fly2); cam.pitch.by(24.05, .6, -20).by(24.5, .9, 20);
cam.move(25.22, 1.25, { x: LX + 372, y: LY + 958, d: .38, yaw: -26, pitch: 33, roll: -4, A: 9 }, E.glide);                       // in close, travelling along the address as it is typed
cam.move(25.9, 3.5, { x: LX + 700, yaw: 16 }, E.soft, 0); cam.move(26.2, 3.0, { pitch: 26, roll: 3 }, E.soft, 0);
cam.move(LASTK - .12, 1.15, { x: LX + 540, y: LY + 962, d: .86, yaw: -7, pitch: 9, roll: 0, A: 16 }, E.glide);
cam.move(CLICK - .02, 1.15, { d: .93, yaw: 0, pitch: 0, y: LY + 955 }, E.glide); cam.move(CLICK + .55, 1.3, { d: .99 }, beta(2, 4));
S.cam = knock(cam, [[T0(8) + .1, 1], [LAND, 1], [PRESS1 + .05, .5], [T0(30) + .1, 1], [T0(42) + .05, .7], [19.62, .8], [CLICK + .02, .6]]);
window.FILM = { dur: DUR, fps: 60, stage: S, cues }; playInBrowser(FILM);
})();
