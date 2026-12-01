// Ivy · "11:48 PM". A voice-led film: one phone on a duvet at night, filmed by a camera.
// Every frame is a pure function of t (window.__seek), so the skill's render.mjs, lint.mjs and look.py can drive it.
// Cue times come from the measured voice-over (vo.json, written by tools/vo_words.py): the picture follows the voice.
import { clamp, lerp, inv, keys, el, css, hash, noise } from '../src/engine.js';

let readyResolve;
window.__ready = new Promise((r) => { readyResolve = r; }); // render.mjs waits on this before its first seek

const FPS = 30;
const PRICE = '$120/month'; // the stack figure on screen (one place to change it)

// ---------------------------------------------------------------- measured eases (motionmaxxing runtime/motion.js)
const powerOut = (p) => (t) => 1 - Math.pow(1 - t, p);
const powerIn = (p) => (t) => Math.pow(t, p);
const expoOut = (k) => { const d = 1 - Math.exp(-k); return (t) => (1 - Math.exp(-k * t)) / d; };
const snapRamp = (w, tau) => { const n = w * (1 - Math.exp(-1 / tau)) + (1 - w); return (t) => (w * (1 - Math.exp(-t / tau)) + (1 - w) * t) / n; };
const springE = (c, om) => { const f = (t) => 1 - Math.exp(-c * t) * (Math.cos(om * t) + (c / om) * Math.sin(om * t)); const n = f(1); return (t) => f(t) / n; };
const smoothP = (p) => (t) => { const a = Math.pow(t, p), b = Math.pow(1 - t, p); return a / (a + b); };
const guard = (f) => (t) => (t <= 0 ? 0 : t >= 1 ? 1 : f(t));
const X = {
  snapSettle: guard(snapRamp(0.942, 0.118)), // hero entry: most travel in the first frames, long tail
  softLand: guard(expoOut(3.41)), // the workhorse ease-out
  whip: guard(powerOut(2.52)),
  glide: guard(powerOut(1.7)),
  cruise: (t) => clamp(t),
  softInOut: guard(smoothP(1.42)),
  gentleIn: guard(powerIn(2.07)),
  accelExit: guard(powerIn(2.6)),
  crashOut: guard(powerIn(3.97)),
  popOver: guard(springE(2.67, 4.36)), // the film's one overshoot (the Ivy icon landing)
  snap60: (t) => (t <= 0 ? 0 : t >= 1 ? 1 : 0.6 + 0.4 * expoOut(3.41)(t)), // one-frame snap (60 %), then a tail
};
const sg = (t, t0, d, e = X.cruise) => e(inv(t0, t0 + d, t));
const f2 = (v) => v.toFixed(2);

// ---------------------------------------------------------------- the voice: cue times
const VO = await (await fetch('vo.json')).json();
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9$]/g, '');
function W(alts, after = 0) {
  const a = [].concat(alts).map(norm);
  const w = VO.find((v) => v.start >= after - 1e-3 && a.includes(norm(v.w)));
  if (!w) throw new Error(`vo.json: no "${alts}" after ${after}`);
  return w;
}
function seq(list, after) { // consecutive words, matched in spoken order
  const is = (v, w) => [].concat(w).map(norm).includes(norm(v.w));
  let i = VO.findIndex((v) => v.start >= after - 1e-3 && is(v, list[0]));
  if (i < 0) throw new Error(`vo.json: no "${list[0]}" after ${after}`);
  const out = [VO[i]];
  for (const w of list.slice(1)) {
    const j = VO.findIndex((v, k) => k > i && is(v, w));
    if (j < 0) throw new Error(`vo.json: no "${w}" after "${VO[i].w}"`);
    out.push(VO[j]); i = j;
  }
  return out;
}
const T = {
  its: W("it's").start,
  admin: W('admin').start,
  six: W('six').start,
  over2: W('over', 5).start,
  price: W(['$150', '150'], 5).start,
  month: W('month', 5).start,
  overpaying: W('overpaying').start,
  yourself: W('yourself').end,
  orWorse: W('or', 10).start,
  business: W('business', 10).start,
  memory: W('memory').start,
  notesApp: W('notes').start,
  ivy1: W(['ivy', 'iv'], 14).start,
  replaces: W('replaces').start,
  allOfIt: W('all', 16).start,
  itEnd1: W(['it', 'it.'], 16.3).end,
  best: W('best').start,
  nobody: W('nobody').start,
  hasIt: W(['it', 'it.'], 20).end,
  ivy2: W(['ivy', 'iv'], 20.6).start,
  work: W('work', 21).end,
  ask1: seq(['who', "hasn't", 'paid', 'me'], 22.5),
  ask2: seq(['draft', 'the', 'invoice'], 24.5),
  ask3: seq(['when', 'a', 'new', 'client', 'books', 'send', 'my', 'welcome', 'packet', 'and', 'schedule', 'an', 'intro', 'call'], 26.8),
  she: W('she').start,
  builds: W('builds').start,
  tap: W(['utop', 'you', 'tap', 'u'], 32.5).start,
  approve: W(['approve', 'approved'], 32.9).start,
  clock2: W(['1148', '11'], 34).start,
  nothing: W('nothing').start,
  ivy3: W(['iv', 'ivy'], 37.5).start,
  tag: seq(['the', 'ai', 'that', 'runs', ['your', 'ones', "you're"], 'back', 'office'], 38.3),
};
T.ask1End = T.ask1[3].end; T.ask2End = T.ask2[2].end; T.ask3End = T.ask3[13].end;
T.send1 = T.ask1End + 0.2; T.send2 = T.ask2End + 0.2; T.send3 = T.ask3End + 0.22;
T.reply1 = T.send1 + 0.62; T.reply2 = T.send2 + 0.62; T.plan = T.she - 0.05;
T.rows = [T.she + 0.02, T.builds + 0.08, T.builds + 0.3, T.builds + 0.52];
T.appr = T.rows[3] + 0.2; // "Draft ready for your approval"
T.press = T.approve + 0.02; // the one tap lands on "approve"
T.done = T.press + 0.12;
const fr = (x) => Math.round(x * FPS) / FPS; // cuts sit on frame boundaries (the shutter opens at the frame time, so nothing ghosts)
T.offA = fr(T.done + 0.95); // the screen sleeps
T.lockB = fr(T.clock2 - 0.16); // wakes on "11:48"
T.ivyNote = T.clock2 + 1.15; // Ivy's one notification, read under "nothing to do"
T.swap = fr(T.ivy3 - 0.2); // the icon fills the frame: the end card takes over
const DIVE_S0 = 3.1, DIVE_K = 1.215; // the dive: camera scale at its start, and the constant per-frame rate
T.dive = T.swap - 16 / FPS; // into her icon: 16 frames at x1.215 takes the 38 pt icon past the frame's corners
T.cutNotes = fr(T.orWorse - 0.1);
T.cuts = [fr(T.send1), fr(T.ask2[0].start - 0.13), fr(T.send2), fr(T.ask3[0].start - 0.13), fr(T.send3)]; // the chat's scale cuts
T.home = T.notesApp + 0.42;
T.launch = T.best - 0.35;
T.caps = [T.tag[6].end + 0.42, 0, 0];
T.caps[1] = T.caps[0] + 1.3; T.caps[2] = T.caps[1] + 1.3;
const DUR = Math.round((T.caps[2] + 1.32) * FPS) / FPS; // the URL lands, holds about a second, and the film ends
window.__cues = T;

// ---------------------------------------------------------------- brand files (logo as an alpha mask; the app icon measured)
async function pixels(url, maxW = 900) {
  const im = new Image(); im.src = url; await im.decode();
  const s = Math.min(1, maxW / im.naturalWidth), c = document.createElement('canvas');
  c.width = Math.round(im.naturalWidth * s); c.height = Math.round(im.naturalHeight * s);
  const g = c.getContext('2d'); g.drawImage(im, 0, 0, c.width, c.height);
  return { d: g.getImageData(0, 0, c.width, c.height).data, w: c.width, h: c.height, W: im.naturalWidth, H: im.naturalHeight };
}
function bbox({ d, w, h }, hit) {
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4;
    if (hit(d[i], d[i + 1], d[i + 2], d[i + 3])) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  return { x0: x0 / w, y0: y0 / h, x1: (x1 + 1) / w, y1: (y1 + 1) / h };
}
const LOGO = '../assets/brand/logo.png', ICON = '../assets/brand/app-icon.png';
const lp = await pixels(LOGO, 1400), ip = await pixels(ICON, 512);
const logoBox = bbox(lp, (r, g, b, a) => a > 24), logoRatio = lp.W / lp.H;
const iconMark = bbox(ip, (r, g, b, a) => a > 128 && Math.min(r, g, b) > 200);
const glyphRatio = ((logoBox.x1 - logoBox.x0) * logoRatio) / (logoBox.y1 - logoBox.y0);
function logoMask(parent, h, color, cls = '') {
  const b = logoBox, gh = b.y1 - b.y0, k = h / gh, e = el('div', cls, parent), url = `url(${LOGO})`;
  const size = `${(logoRatio * k).toFixed(3)}px ${k.toFixed(3)}px`, pos = `${(-b.x0 * logoRatio * k).toFixed(3)}px ${(-b.y0 * k).toFixed(3)}px`;
  css(e, { width: `${(glyphRatio * h).toFixed(3)}px`, height: `${h.toFixed(3)}px`, background: color, WebkitMaskImage: url, maskImage: url,
    WebkitMaskSize: size, maskSize: size, WebkitMaskPosition: pos, maskPosition: pos, WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat' });
  return e;
}

// ---------------------------------------------------------------- glyphs (generic: what the app does, never a third-party mark)
const G = {
  tray: '<svg viewBox="0 0 24 24"><path d="M3.5 13.5 6 5h12l2.5 8.5V19H3.5z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/><path d="M3.5 13.5h5l1.2 2.2h4.6l1.2-2.2h5" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>',
  calendar: '<svg viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="15" rx="3" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M3.5 9.5h17M8 3v4M16 3v4" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/><rect x="7" y="12.5" width="3" height="3" rx=".8" fill="#fff"/></svg>',
  clock: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M12 7.5V12l3 2" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>',
  mail: '<svg viewBox="0 0 24 24"><rect x="3" y="5.5" width="18" height="13" rx="2.5" fill="none" stroke="#fff" stroke-width="1.8"/><path d="m3.5 7 8.5 6 8.5-6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>',
  globe: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M3.5 12h17M12 3.5c2.6 2.6 2.6 14.4 0 17M12 3.5c-2.6 2.6-2.6 14.4 0 17" fill="none" stroke="#fff" stroke-width="1.6"/></svg>',
  pen: '<svg viewBox="0 0 24 24"><path d="m14.5 5.5 4 4L9 19H5v-4z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/><path d="M4 21h16" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>',
  card: '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="13" rx="2.5" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M3 10.5h18" stroke="#fff" stroke-width="2.4"/><path d="M6.5 15.5h4" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>',
  bubble: '<svg viewBox="0 0 24 24"><path d="M12 4.5c5 0 8.5 3 8.5 7s-3.5 7-8.5 7c-.9 0-1.8-.1-2.6-.3L5.5 20l1-3.4C4.6 15.3 3.5 13.5 3.5 11.5c0-4 3.5-7 8.5-7z" fill="#fff"/></svg>',
  phone: '<svg viewBox="0 0 24 24"><path d="M7 3.5h3l1.5 4-2 1.5a10 10 0 0 0 5.5 5.5l1.5-2 4 1.5v3c0 1.1-.9 2-2 2C11 19 5 13 5 5.5c0-1.1.9-2 2-2z" fill="#fff"/></svg>',
  compass: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5" fill="none" stroke="#fff" stroke-width="1.8"/><path d="m15.5 8.5-2 5-5 2 2-5z" fill="#fff"/></svg>',
  camera: '<svg viewBox="0 0 24 24"><path d="M4 8h3.5L9 6h6l1.5 2H20v11H4z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/><circle cx="12" cy="13" r="3.2" fill="none" stroke="#fff" stroke-width="1.8"/></svg>',
  check: '<svg viewBox="0 0 16 16"><path d="m3 8.5 3.2 3L13 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  user: '<svg viewBox="0 0 16 16"><circle cx="8" cy="5.5" r="2.6" fill="none" stroke="#9BB0A9" stroke-width="1.4"/><path d="M3 13.5c.8-2.6 2.7-3.6 5-3.6s4.2 1 5 3.6" fill="none" stroke="#9BB0A9" stroke-width="1.4" stroke-linecap="round"/></svg>',
  sign: '<svg viewBox="0 0 16 16"><path d="m10 2.5 3 3-7 7H3v-3z" fill="none" stroke="#9BB0A9" stroke-width="1.4" stroke-linejoin="round"/></svg>',
  call: '<svg viewBox="0 0 16 16"><rect x="2.5" y="3.5" width="11" height="10" rx="2" fill="none" stroke="#9BB0A9" stroke-width="1.4"/><path d="M2.5 6.5h11M5.5 2v3M10.5 2v3" stroke="#9BB0A9" stroke-width="1.4" stroke-linecap="round"/></svg>',
  shield: '<svg viewBox="0 0 16 16"><path d="M8 1.8 13 3.6v4c0 3-2.1 5.3-5 6.6C5.1 12.9 3 10.6 3 7.6v-4z" fill="none" stroke="#9BB0A9" stroke-width="1.3" stroke-linejoin="round"/></svg>',
  doc: '<svg viewBox="0 0 16 16"><path d="M4 1.8h5.5L12.5 5v9.2h-8.5z" fill="none" stroke="#C5CECC" stroke-width="1.3" stroke-linejoin="round"/><path d="M6.2 8h4M6.2 10.6h4" stroke="#C5CECC" stroke-width="1.3" stroke-linecap="round"/></svg>',
  arrowUp: '<svg viewBox="0 0 20 20"><path d="M10 15.5v-11M5 9.5l5-5 5 5" fill="none" stroke="#012B24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  chev: '<svg viewBox="0 0 12 20"><path d="M10 2 2 10l8 8" fill="none" stroke="#E2A200" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  share: '<svg viewBox="0 0 20 24"><path d="M10 2v13M5.5 6.5 10 2l4.5 4.5" fill="none" stroke="#E2A200" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M6 10H3.5v12h13V10H14" fill="none" stroke="#E2A200" stroke-width="2" stroke-linejoin="round"/></svg>',
  more: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="none" stroke="#E2A200" stroke-width="2"/><circle cx="7.5" cy="12" r="1.5" fill="#E2A200"/><circle cx="12" cy="12" r="1.5" fill="#E2A200"/><circle cx="16.5" cy="12" r="1.5" fill="#E2A200"/></svg>',
};
const APPS = { // the six-app stack, by name; tiles are generic shapes in neutral colours
  HoneyBook: { g: 'tray', bg: 'linear-gradient(180deg,#4a4d57,#2a2c33)' },
  Calendly: { g: 'calendar', bg: 'linear-gradient(180deg,#4f86f0,#2a5fd4)' },
  Acuity: { g: 'clock', bg: 'linear-gradient(180deg,#6d7b8a,#465260)' },
  Mailchimp: { g: 'mail', bg: 'linear-gradient(180deg,#e7a93a,#c98417)' },
  Squarespace: { g: 'globe', bg: 'linear-gradient(180deg,#3a3a3c,#141415)' },
  DocuSign: { g: 'pen', bg: 'linear-gradient(180deg,#8064e8,#5a3fc9)' },
  Bank: { g: 'card', bg: 'linear-gradient(180deg,#36507a,#1f3354)' },
  Messages: { g: 'bubble', bg: 'linear-gradient(180deg,#5fd36f,#2fb24a)' },
};
const tile = (name, size = 38) => NativeUI.appIcon({ bg: APPS[name].bg, glyph: G[APPS[name].g], size }).replace('class="nu-icon"', 'class="nu-icon gicon"');
const ivyIcon = (size = 38) => NativeUI.appIcon({ glyph: `<img src="${ICON}" alt="">`, size, bg: '#042B25' });

// ---------------------------------------------------------------- DOM: world, ground, phone
const main = document.getElementById('main');
const world = el('div', '', main); world.id = 'world';
const ground = el('div', '', world); ground.id = 'ground';
el('div', 'moon', ground);
const moonTint = el('div', 'moon-tint', ground);
const lit = el('div', 'lit', ground); el('div', 'map', lit);
const litTint = el('div', 'tint', lit);
const flare = el('div', 'flare', ground);
const device = el('div', '', world); device.id = 'device';
device.innerHTML = `<div class="nu" style="--s:1">${NativeUI.phone('<div id="screens"></div>', { time: '11:48', battery: 0.34 })}</div>`;
const nuScreen = device.querySelector('.nu-screen');
const screens = device.querySelector('#screens');
el('div', 'glass', nuScreen);
const statusBar = device.querySelector('.nu-status');
const homeInd = device.querySelector('.nu-home');
const PH = { cx: 1500, cy: 900, w: 393, h: 852, rot: -7 }; // keep in sync with tools/ground.py
const PR = (PH.rot * Math.PI) / 180;
const P = (sx, sy) => { const u = sx - PH.w / 2, v = sy - PH.h / 2; return [PH.cx + u * Math.cos(PR) - v * Math.sin(PR), PH.cy + u * Math.sin(PR) + v * Math.cos(PR)]; };

// ---- lock screens (NativeUI furniture; our own stack so each notification can arrive on a word)
function lockScreen(id) {
  const s = el('div', 'screen', screens); s.id = id;
  s.innerHTML = NativeUI.lockScreen({ time: '11:48', date: 'Wednesday 18 November', notifs: [] });
  const stack = el('div', 'stack', s.querySelector('.nu-lock'));
  return { s, stack, clock: s.querySelector('.nu-lock-time'), date: s.querySelector('.nu-lock-date') };
}
const lockA = lockScreen('lockA');
const NOTIFS_A = [ // [app, title, body, time, arrival]
  ['HoneyBook', '3 new inquiries', 'Jordan: Do you have anything open in June?', '9m ago', T.its + 1.45],
  ['Calendly', 'Booking rescheduled', 'Maya moved her headshots to Thursday, 4:00 PM.', '6m ago', T.admin + 0.45],
  ['Acuity', 'Intake form missing', "Marcus hasn't filled in his form for Saturday.", '4m ago', T.six - 0.12],
  ['Mailchimp', 'Draft not sent', 'Your November newsletter is still a draft.', '3m ago', T.six + 0.2],
  ['Squarespace', 'Payment due', 'Your website plan renews in 3 days.', '2m ago', T.six + 0.48],
  ['DocuSign', 'Waiting for you', '1 agreement needs your signature.', '1m ago', T.over2 - 0.2],
  ['Bank', '6 app subscriptions', `<b>${PRICE}</b> for HoneyBook, Calendly, Acuity, Mailchimp, Squarespace and DocuSign.`, 'now', T.price - 0.06],
  ['HoneyBook', '2 more inquiries', 'Dana: Are you still doing mini sessions?', 'now', T.overpaying + 0.05],
  ['Messages', 'The Parkers', 'Can we move Saturday to 10?', 'now', T.overpaying + 0.42],
  ['Calendly', 'New booking', 'Family session, Sunday 9:00 AM.', 'now', T.overpaying + 0.78],
  ['DocuSign', 'Reminder', 'Your agreement with the Lees expires tomorrow.', 'now', T.overpaying + 1.12],
  ['Acuity', 'Cancellation', "Dana cancelled Friday's session.", 'now', T.overpaying + 1.42],
  ['HoneyBook', 'Invoice overdue', 'An invoice is 9 days past due.', 'now', T.overpaying + 1.7],
];
function addNotif(stack, app, title, body, time, cls = '') {
  const icon = app === 'Ivy' ? ivyIcon(38) : tile(app, 38);
  stack.insertAdjacentHTML('beforeend', NativeUI.notification({ icon, title, time, body: 'x', dark: true }));
  const n = stack.lastElementChild;
  n.querySelector('.nu-notif-body').innerHTML = body; // our own copy may carry <b>
  if (cls) n.classList.add(cls);
  return n;
}
const notesA = NOTIFS_A.map(([app, title, body, time, at]) => ({ el: addNotif(lockA.stack, app, title, body, time, app === 'Bank' ? 'bank' : ''), at, h: 0 }));
const bankN = notesA[6];

// ---- Notes (light): the business in a brain dump
const notes = el('div', 'screen', screens); notes.id = 'notes';
css(notes, { zIndex: '5' }); // closes over the home screen
const NOTE_LINES = ['email Jordan back about June', 'Parkers deposit?? check venmo', 'contract for the Lees (where did I save it)', 'Maya: Thu 4 or 5?? confirm',
  'Marcus intake form', 'invoice Dana for headshots', 'new inquiry from insta, reply', 'book intro call w/ new client', 'send welcome packet to new ppl',
  'raise prices in Jan?', 'back up SD cards!!', 'Sarah: 3 sessions. did she pay??', 'order prints for the Kims', 'update website gallery', 'renew domain?', 'call the venue about Sat'];
notes.innerHTML = `<div class="nav"><div class="back">${G.chev}<span>Notes</span></div><div class="r">${G.share}${G.more}</div></div>
  <div class="page"><div class="scroll"><div class="date">18 November 2026 at 11:41 PM</div><div class="title">clients!!</div>
  ${NOTE_LINES.map((l) => `<div class="li"><i></i><span>${l}</span></div>`).join('')}</div></div>`;
const noteScroll = notes.querySelector('.scroll');
const sarahLine = [...notes.querySelectorAll('.li')][11];

// ---- home screen: the six apps and Notes, badged; Ivy arrives and takes their place
const home = el('div', 'screen', screens); home.id = 'home';
const HOME_APPS = [['HoneyBook', 3], ['Calendly', 2], ['Acuity', 1], ['Mailchimp', 1], ['Squarespace', 1], ['DocuSign', 2], ['Notes', 0]];
const colX = (i) => 27 + i * 91.67, rowY = (j) => 74 + j * 104;
const homeApps = HOME_APPS.map(([name, badge], k) => {
  const a = el('div', 'app', home);
  const i = k % 4, j = Math.floor(k / 4);
  css(a, { left: `${colX(i)}px`, top: `${rowY(j)}px` });
  const t = el('div', 'tile', a);
  if (name === 'Notes') t.classList.add('notes-tile');
  else { css(t, { background: APPS[name].bg }); t.classList.add('gicon'); t.innerHTML = G[APPS[name].g]; }
  if (badge) el('div', 'badge', t, String(badge));
  el('div', 'lbl', a, name);
  return { a, x: colX(i) + 32, y: rowY(j) + 32, k };
});
const dock = el('div', 'dock', home);
['Messages', 'Phone', 'Compass', 'Camera'].forEach((n, i) => {
  const t = el('div', 'tile gicon', dock);
  const bg = { Messages: APPS.Messages.bg, Phone: 'linear-gradient(180deg,#5fd36f,#2fb24a)', Compass: 'linear-gradient(180deg,#5aa8f5,#2f7fe0)', Camera: 'linear-gradient(180deg,#8e8e93,#5c5c61)' }[n];
  css(t, { left: `${15 + i * 91.67}px`, background: bg });
  t.innerHTML = G[{ Messages: 'bubble', Phone: 'phone', Compass: 'compass', Camera: 'camera' }[n]];
});
const IVY_AT = [196.5, 160]; // where Ivy lands: the middle of the stack of apps
const ivyTile = el('div', 'ivy-tile', home, `<img src="${ICON}" alt="">`);
const ivyLbl = el('div', 'ivy-lbl', home, 'Ivy');
css(ivyTile, { left: `${IVY_AT[0] - 32}px`, top: `${IVY_AT[1] - 32}px` });
css(ivyLbl, { left: `${IVY_AT[0] - 46}px`, top: `${IVY_AT[1] + 37}px` });

// ---- Ivy (the site's chat widget, at phone size)
const ivy = el('div', 'screen', screens); ivy.id = 'ivy';
ivy.innerHTML = `<div class="head"><div class="av"><img src="${ICON}" alt=""></div><span class="nm">Ivy</span><span class="st"><i></i>online</span></div>
  <div class="body"><div class="list"></div></div>
  <div class="bar"><div class="field"><span class="ph">Ask Ivy anything...</span><span class="typed"></span><span class="caret"></span></div><div class="send">${G.arrowUp}</div></div>`;
const ivyHead = ivy.querySelector('.head'), ivyBody = ivy.querySelector('.body'), list = ivy.querySelector('.list');
const bar = ivy.querySelector('.bar'), field = ivy.querySelector('.field'), ph = ivy.querySelector('.ph');
const typed = ivy.querySelector('.typed'), caret = ivy.querySelector('.caret'), sendBtn = ivy.querySelector('.send');
const launch = el('div', 'abs', screens); // the launch screen the icon zooms into (the icon's own field + mark)
css(launch, { left: '0px', top: '0px', width: '393px', height: '852px', background: '#042B25', overflow: 'hidden', transformOrigin: '0 0' });
const launchMark = logoMask(launch, 34, '#FFFFFF');
css(launchMark, { position: 'absolute', left: `${196.5 - (glyphRatio * 34) / 2}px`, top: `${426 - 17}px` });

const ASKS = ["Who hasn't paid me?", 'Draft the invoice.', 'When a new client books, send my welcome packet and schedule an intro call.'];
const msg = (cls, html) => { const m = el('div', `msg ${cls}`, list, html); return m; };
const status = (text) => { const s = el('div', 'status', list, `<span class="base">${text}</span><span class="shine">${text}</span>`); return s; };
const M = []; // chat items in order: {el, at, kind}
M.push({ el: msg('ivy', "Hi, I'm Ivy. I know your clients, your calendar and your numbers. What can I take off your plate?"), at: -1, kind: 'greet' });
M.push({ el: msg('user', ASKS[0]), at: T.send1 });
M.push({ el: status('Checking your invoices'), at: T.send1 + 0.2, until: T.reply1, kind: 'status' });
M.push({ el: msg('ivy', '<b>Sarah</b> hasn\'t paid for 3 sessions. $360, 9 days overdue.'), at: T.reply1 });
M.push({ el: msg('user', ASKS[1]), at: T.send2 });
M.push({ el: status('Drafting the invoice'), at: T.send2 + 0.2, until: T.reply2, kind: 'status' });
M.push({ el: msg('ivy', `Draft created: 3 × $120 = $360, due in 14 days.<div class="inv"><div class="doc">${G.doc}</div><div><div class="t1">Invoice #1042</div><div class="t2">Sarah, 3 portrait sessions</div></div><div class="amt">$360.00</div></div>`), at: T.reply2 });
M.push({ el: msg('user', ASKS[2]), at: T.send3 });
M.push({ el: status('Building it'), at: T.send3 + 0.25, until: T.plan, kind: 'status' });
const plan = msg('ivy plan', `<div class="top"><span class="ttl">New client welcome</span><span class="tag">WORKFLOW</span></div>
  <div class="step"><div class="ic">${G.user}</div><div><div class="lab">WHEN</div><div class="txt">A new client books</div></div></div>
  <div class="step"><div class="ic">${G.sign}</div><div><div class="lab">THEN</div><div class="txt">Send your welcome packet to sign</div><div class="src"><b>Contracts</b> › Welcome Packet</div></div></div>
  <div class="step"><div class="ic">${G.call}</div><div><div class="lab">AND</div><div class="txt">Schedule a 15 minute intro call</div><div class="src"><b>Bookings</b> › 15 minute intro call</div></div></div>
  <div class="appr"><div class="h">Draft ready for your approval:</div>
    <div class="chip c1"><span class="a">${G.check}invoice → Sarah, $360</span><span class="b">${G.check}Invoice sent.</span></div>
    <div class="chip c2"><span class="a">${G.check}workflow → new client welcome</span><span class="b">${G.check}Workflow on.</span></div>
    <div class="foot"><span class="note">${G.shield}Nothing goes out without your OK.</span><div class="go"><span class="l1">Approve</span><span class="l2">${G.check}Approved</span></div></div></div>`);
M.push({ el: plan, at: T.plan, kind: 'plan' });
const planParts = [plan.querySelector('.top'), ...plan.querySelectorAll('.step'), plan.querySelector('.appr')];
const chips = [...plan.querySelectorAll('.chip')], goBtn = plan.querySelector('.go');
const goL1 = goBtn.querySelector('.l1'), goL2 = goBtn.querySelector('.l2');

// ---- lock screen at the end: the same 11:48, nothing to do, one note from Ivy
const lockB = lockScreen('lockB');
const ivyNote = addNotif(lockB.stack, 'Ivy', 'Ivy', "All done. Sarah's invoice is sent, and new clients get your welcome packet.", 'now');
const off = el('div', '', screens); off.id = 'off';
const finger = el('div', '', nuScreen); finger.id = 'finger';

// ---------------------------------------------------------------- the end (screen space)
const end = el('div', '', main); end.id = 'end';
const endField = el('div', 'field', end);
const endFlat = el('div', 'abs', end);
css(endFlat, { inset: '-40px', background: '#042B25' });
const MARK_H = 168, MARK_Y = 418; // final wordmark: ink height and centre y
const mark = logoMask(end, MARK_H, '#FFFFFF', 'mark');
function line(html) { const l = el('div', 'line', end, html); return { l, ws: [...l.querySelectorAll('.w')] }; }
const wrap = (s) => s.split(' ').map((w) => `<span class="w">${w}</span>`).join(' ');
const tagL = line(wrap('The AI that runs your back office.'));
const capL = [
  line(`<span class="w">$8.99/week</span> <span class="w soft">or</span> <span class="w">$374.99/year</span>`),
  line(`<span class="w">14</span> <span class="w">days</span> <span class="w">free,</span> <span class="w hi">$0</span> <span class="w hi">today.</span>`),
  line(`<span class="w">joinivy.ai</span>`),
];
const LINE_Y = 598;

// ---------------------------------------------------------------- layout (after fonts and images)
await document.fonts.ready;
await Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
const L = {};
function layout() {
  for (const n of notesA) n.h = n.el.offsetHeight;
  L.ivyNoteH = ivyNote.offsetHeight;
  const sr = sarahLine.offsetTop + sarahLine.offsetHeight / 2; // inside .scroll
  L.sarahY = sr;
  L.list = M.map((m) => { css(m.el, { display: 'block' }); return m; });
  // chat geometry: heights with everything shown
  css(list, { transform: 'none' });
  for (const m of M) { m.h = m.el.offsetHeight + parseFloat(getComputedStyle(m.el).marginBottom); }
  L.planParts = planParts.map((p) => p.offsetTop + p.offsetHeight);
  L.planPad = plan.offsetHeight - L.planParts[L.planParts.length - 1];
  L.goC = (() => { let x = goBtn.offsetWidth / 2, y = goBtn.offsetHeight / 2, e = goBtn; while (e && e !== plan) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; } return [x, y]; })();
  L.planTop = plan.offsetTop;
  // composer: per-character positions for each ask (rendered whole once, then revealed)
  L.asks = ASKS.map((txt) => {
    typed.innerHTML = [...txt].map((c) => `<span>${c === ' ' ? ' ' : c.replace('<', '&lt;')}</span>`).join('');
    const sp = [...typed.children];
    const out = sp.map((s) => ({ x: s.offsetLeft + s.offsetWidth, y: s.offsetTop }));
    const lines = [...new Set(out.map((o) => o.y))].length;
    typed.textContent = '';
    return { pos: out, lineOf: out.map((o) => [...new Set(out.map((q) => q.y))].indexOf(o.y)), lines };
  });
  L.fieldPadTop = 12;
  L.barBase = bar.offsetHeight; // one line
  L.markW = glyphRatio * MARK_H;
  for (const c of [tagL, ...capL]) c.l.style.top = `${LINE_Y}px`;
}
layout();
for (const m of M) css(m.el, { display: 'none' });

// ---------------------------------------------------------------- typing schedule (on the spoken words)
function typeSchedule(txt, words) {
  // each spoken word types its letters across its own span (bursts of 1-3 per frame); spaces land with the next word
  const at = new Array(txt.length).fill(Infinity);
  let ci = 0;
  words.forEach((w, wi) => {
    while (ci < txt.length && txt[ci] === ' ') ci++;
    let end = ci; while (end < txt.length && txt[end] !== ' ') end++;
    const n = end - ci, t0 = w.start - 0.05, span = Math.max(0.1, 0.8 * (w.end - w.start));
    for (let k = 0; k < n; k++) {
      const burst = Math.floor((k + (hash(wi * 13 + k) < 0.5 ? 0 : 1)) / 2) * 2; // letters land in pairs, sometimes alone
      at[ci + k] = t0 + (burst / Math.max(1, n)) * span;
    }
    if (ci > 0 && txt[ci - 1] === ' ') at[ci - 1] = at[ci];
    ci = end;
  });
  for (let i = 1; i < at.length; i++) at[i] = Math.max(at[i], at[i - 1]);
  return at;
}
const TYPE = [typeSchedule(ASKS[0], T.ask1), typeSchedule(ASKS[1], T.ask2), typeSchedule(ASKS[2], T.ask3)];
const SEND = [T.send1, T.send2, T.send3];

// ---------------------------------------------------------------- camera (world px; scale interpolated in log space)
const LOG = Math.log;
function cam(t) {
  // [time, [screenX, screenY, scale, rollFromUpright], ease]; P() turns phone-screen points into world points
  const C = (sx, sy, s, r = 0) => [sx, sy, LOG(s), r];
  const bankY = () => stackY(notesA, T.price + 0.5, 6) + bankN.h * 0.62;
  const K = [
    [0, C(196, 166, 2.95, 0)],
    [T.admin + 0.6, C(196, 470, 1.38, -1.6), X.glide],
    [T.price - 0.06, C(196, 560, 1.46, -1.8), X.cruise],
    [T.price + 0.55, C(150, bankY(), 3.55, 0), X.snapSettle],
    [T.overpaying - 0.36, C(158, bankY() - 2, 3.66, 0.2), X.cruise],
    [T.overpaying + 0.24, C(196, 430, 1.02, -3.5), X.snap60],
    [T.cutNotes, C(196, 400, 1.13, -4.2), X.cruise],
    // cut: Notes (the camera is already moving)
    [T.cutNotes + 1e-3, C(170, 330, 2.62, 0)],
    [T.memory + 0.5, C(176, 470, 2.7, 0.2), X.cruise],
    [T.home - 0.05, C(178, 480, 2.74, 0.3), X.cruise],
    [T.home + 0.5, C(196, 214, 2.3, -1.2), X.glide],
    [T.allOfIt + 0.2, C(196, 190, 2.55, -0.6), X.softInOut],
    [T.launch, C(196, 178, 2.75, -0.3), X.cruise],
    [T.launch + 0.75, C(196, 560, 2.35, 0), X.softInOut],
    [T.ivy2 - 0.9, C(204, 676, 2.78, 0), X.glide],
    [T.ivy2 + 0.35, C(200, 700, 3.08, 0), X.softInOut], // a slow push onto the composer under "Ivy does the work"
    [T.cuts[0] - 0.01, C(198, 712, 3.24, 0), X.cruise],
    [T.cuts[0], C(214, 642, 3.62, 0)], // cut: the question lands, the answer arrives
    [T.cuts[1] - 0.01, C(206, 650, 3.74, 0), X.cruise],
    [T.cuts[1], C(200, 704, 3.02, 0)], // cut: back to the composer
    [T.cuts[2] - 0.01, C(200, 708, 3.12, 0), X.cruise],
    [T.cuts[2], C(194, 612, 3.42, 0)], // cut: the invoice
    [T.cuts[3] - 0.01, C(194, 620, 3.52, 0), X.cruise],
    [T.cuts[3], C(200, 702, 2.96, 0)], // cut: the long ask
    [T.cuts[4] - 0.01, C(200, 690, 3.14, 0), X.cruise],
    [T.cuts[4], C(200, 612, 3.04, 0)], // cut: Ivy goes to work
    [T.she + 0.1, C(198, 560, 2.95, 0), X.softInOut],
    [T.tap - 0.12, C(204, 610, 3.08, 0), X.softInOut],
    [T.offA, C(206, 618, 3.14, 0.2), X.cruise],
    // cut: the same 11:48 as the opening, empty this time
    [T.offA + 1e-3, C(196, 166, 2.95, 0)],
    [T.lockB, C(196, 166, 2.95, 0)],
    [T.clock2 + 0.95, C(196, 470, 1.38, -1.6), X.glide],
    [T.ivyNote + 0.55, C(196, noteY(), 3.0, 0), X.snapSettle], // her note, readable
    [T.dive, C(196, noteY() - 2, DIVE_S0, 0), X.cruise],
  ];
  if (t >= T.dive) { // the dive: constant octave rate into Ivy's icon, aiming at it in the first frames
    const ic = ivyIconPoint();
    const p = t - T.dive;
    const s = Math.exp(LOG(DIVE_S0) + p * FPS * LOG(DIVE_K));
    const ea = X.softLand(clamp(p / 0.22));
    return [lerp(196, ic[0], ea), lerp(noteY() - 2, ic[1], ea), LOG(s), 0];
  }
  return keys(t, K);
}
function camState(t) {
  const [sx, sy, ls, r] = cam(t);
  const [wx, wy] = P(sx, sy);
  // handheld feel: a slow drift and a breath (tiny, never a shake)
  const dx = noise(t * 0.35, 3) * 2.2, dy = noise(t * 0.31, 7) * 1.8, dr = noise(t * 0.22, 11) * 0.12;
  return { cx: wx + dx, cy: wy + dy, s: Math.exp(ls), rot: -PH.rot + r + dr };
}

// ---------------------------------------------------------------- notification stack (newest at the bottom, older pushed up)
const STACK_BOTTOM = 852 - 118, GAP = 8, STACK_TOP = 236;
function stackY(list, t, idx) { // top y of notification idx at time t (screen pt)
  let y = STACK_BOTTOM;
  for (let k = list.length - 1; k > idx; k--) {
    const a = X.softLand(clamp((t - list[k].at) / 0.36));
    y -= (list[k].h + GAP) * a;
  }
  return y - list[idx].h;
}
function drawStack(list, t, opts = {}) {
  list.forEach((n, i) => {
    if (t < n.at - 0.02) { css(n.el, { display: 'none' }); return; }
    const e = clamp((t - n.at) / 0.3);
    const y = stackY(list, t, i);
    const lift = 46 * (1 - X.softLand(e));
    const over = Math.max(0, STACK_TOP - y); // pushed past the top: tuck into a pile
    const depth = over / (n.h + GAP);
    const yy = Math.max(y, STACK_TOP - Math.min(depth, 3) * 9);
    const sc = (0.94 + 0.06 * X.softLand(e)) * Math.pow(0.955, Math.min(depth, 3));
    const op = clamp(e * 4) * clamp(1.6 - depth * 0.55);
    css(n.el, { display: op > 0.003 ? 'flex' : 'none', transform: `translate3d(0, ${f2(yy + lift)}px, 0) scale(${sc.toFixed(4)})`, opacity: op.toFixed(3), zIndex: String(100 + i) });
  });
}
function noteY() { return STACK_BOTTOM - L.ivyNoteH / 2; } // the middle of Ivy's note on the last lock screen
function ivyIconPoint() { // Ivy's icon inside her notification on the last lock screen, in phone-screen points
  const y = STACK_BOTTOM - L.ivyNoteH;
  return [12 + 13 + 19, y + 13 + 19];
}

// ---------------------------------------------------------------- light: the screen is the key; its colour follows what is on it
const COOL = [0.70, 0.80, 1.0], WARM = [1.0, 0.96, 0.9], GREEN = [0.27, 0.82, 0.55];
function light(t) {
  let c = COOL, k = 0;
  if (t < T.cutNotes) {
    const n = notesA.filter((x) => t >= x.at).length;
    k = 0.3 + 0.012 * n + 0.22 * clamp((t + 0.25) / 0.45) - 0.22;
    for (const x of notesA) k += 0.05 * Math.exp(-Math.max(0, t - x.at) * 6) * (t >= x.at ? 1 : 0);
  } else if (t < T.home) { c = WARM; k = 0.95; }
  else if (t < T.launch + 0.2) {
    const g = clamp((t - T.replaces) / 0.8);
    c = COOL.map((v, i) => lerp(v, lerp(v, GREEN[i], 0.35), g)); k = lerp(0.42, 0.3, g);
    k = lerp(0.95, k, clamp((t - T.home) / 0.35));
  } else if (t < T.offA) {
    c = GREEN; k = lerp(0.3, 0.46, clamp((t - T.launch - 0.2) / 0.5));
    k += 0.42 * Math.exp(-Math.max(0, t - T.press) * 2.4) * (t >= T.press ? 1 : 0); // the approval lights the room
  } else if (t < T.lockB) { k = 0; }
  else {
    k = 0.32 * clamp((t - T.lockB) / 0.18) + 0.07 * clamp((t - T.ivyNote) / 0.3);
    if (t > T.dive) { const g = clamp((t - T.dive) / 0.5); c = COOL.map((v, i) => lerp(v, GREEN[i], g)); k += 0.3 * g; }
  }
  return { c, k: Math.max(0, k) };
}
const rgb = (c, m = 1) => `rgb(${c.map((v) => Math.round(clamp(v * m) * 255)).join(',')})`;

// ---------------------------------------------------------------- events for render.mjs / look.py (cuts are authoritative)
const EV = [];
const ev = (t, type, label) => EV.push({ t: +t.toFixed(4), frame: Math.round(t * FPS), type, label });
ev(T.cutNotes, 'cut', 'lock screen -> notes');
ev(T.offA, 'cut', 'screen sleeps');
ev(T.lockB, 'cut', 'lock screen, 11:48 again');
ev(T.swap, 'cut', 'into the icon: end card');
T.cuts.forEach((x, i) => ev(x, 'cut', ['answer', 'composer', 'invoice', 'composer', 'Ivy works'][i]));
notesA.forEach((n, i) => ev(n.at, 'enter', `notification ${i + 1}`));
ev(T.ivy1, 'enter', 'Ivy icon lands');
ev(T.launch, 'press', 'tap Ivy');
SEND.forEach((s, i) => ev(s, 'press', `send ${i + 1}`));
ev(T.press, 'press', 'approve');
ev(T.ivyNote, 'enter', 'Ivy notification');
ev(T.ivy3 - 0.16, 'enter', 'wordmark');
T.caps.forEach((c, i) => ev(c, 'enter', `caption ${i + 1}`));
Object.defineProperty(window, '__events', { get: () => EV.slice().sort((a, b) => a.frame - b.frame) });

// ---------------------------------------------------------------- one frame
function show(e, on, disp = 'block') { css(e, { display: on ? disp : 'none' }); }
function seek(t) {
  // camera
  const C = camState(t);
  const worldOn = t < T.swap;
  show(world, worldOn);
  if (worldOn) css(world, { transform: `translate(960px, 540px) rotate(${C.rot.toFixed(3)}deg) scale(${C.s.toFixed(5)}) translate(${f2(-C.cx)}px, ${f2(-C.cy)}px)` });

  // light on the duvet
  const Lt = light(t);
  css(moonTint, { background: t < T.offA || t >= T.lockB ? '#16233a' : '#111b2e' });
  css(litTint, { background: rgb(Lt.c) });
  css(lit, { opacity: clamp(Lt.k).toFixed(3) });
  css(flare, { background: `radial-gradient(34% 46% at 50% 50%, ${rgb(Lt.c, 0.5)} 0%, rgba(0,0,0,0) 100%)`, opacity: clamp(Lt.k * 0.55).toFixed(3) });

  // phone buzz on each arrival in the first act
  let bz = [0, 0];
  if (t < T.cutNotes) for (const n of notesA) { const x = t - n.at; if (x > 0 && x < 0.28) { const a = 2.4 * (1 - x / 0.28); bz = [bz[0] + Math.sin(x * 2 * Math.PI * 38) * a, bz[1] + Math.cos(x * 2 * Math.PI * 31) * a * 0.6]; } }
  css(device, { transform: `translate(${f2(bz[0])}px, ${f2(bz[1])}px) rotate(${PH.rot}deg)` });

  // which screen
  const sc = t < T.cutNotes ? 'lockA' : t < T.home + 0.45 ? 'notes' : t < T.launch + 0.05 ? 'home' : t < T.offA ? 'ivy' : t < T.lockB ? 'off' : 'lockB';
  const homeOn = t >= T.home && t < T.launch + 0.6;
  show(lockA.s, sc === 'lockA');
  show(notes, sc === 'notes');
  show(home, homeOn);
  show(ivy, t >= T.launch + 0.2 && t < T.offA);
  show(launch, t >= T.launch && t < T.launch + 0.75);
  show(lockB.s, sc === 'lockB');
  show(off, sc === 'off');
  const lightUI = sc === 'notes' && t < T.home;
  css(nuScreen, { color: lightUI ? '#000' : '#fff' });
  css(statusBar, { opacity: t >= T.swap - 0.1 || sc === 'off' ? '0' : '1' });
  css(homeInd, { opacity: sc === 'off' ? '0' : '0.85' });

  // ---- act 1: the lock screen fills up
  if (sc === 'lockA') {
    drawStack(notesA, t);
    const wake = clamp((t + 0.3) / 0.45);
    css(lockA.s, { filter: wake < 1 ? `brightness(${lerp(0.55, 1, X.softLand(wake)).toFixed(3)})` : 'none' }); // a filter would kill the notifications' blur
  }

  // ---- notes: a brain dump, scrolling and landing on Sarah
  if (sc === 'notes') {
    const t0 = T.cutNotes, t1 = T.memory + 0.35;
    const target = L.sarahY + 98 - 470; // Sarah's line lands at the camera's centre
    const u = clamp((t - t0) / (t1 - t0));
    // accelerate, then decelerate onto the line (the long list reads as volume, the landing as the point)
    const p = u < 0.55 ? 0.42 * Math.pow(u / 0.55, 2.2) : 0.42 + 0.58 * X.softLand((u - 0.55) / 0.45);
    css(noteScroll, { transform: `translate3d(0, ${f2(-target * p + 6 * (1 - u))}px, 0)` });
    // the app closes back into its icon: the page shrinks to the Notes tile on the home screen
    const cl = clamp((t - T.home) / 0.42);
    const ec = X.softInOut(cl);
    const nt = homeApps[6];
    const sx = lerp(1, 64 / 393, ec), sy = lerp(1, 64 / 852, ec);
    css(notes, { transformOrigin: '0 0', transform: `translate(${f2(lerp(0, nt.x - 32, ec))}px, ${f2(lerp(0, nt.y - 32, ec))}px) scale(${sx.toFixed(4)}, ${sy.toFixed(4)})`, borderRadius: `${f2(lerp(56, 14.5 / sx, ec))}px`, opacity: (1 - clamp((cl - 0.7) / 0.3)).toFixed(3) });
  } else css(notes, { transform: 'none', opacity: '1' });

  // ---- home: seven badged icons, then Ivy takes their place
  if (homeOn) {
    const land = clamp((t - T.ivy1) / 0.5);
    const g = X.popOver(land);
    css(ivyTile, { display: t >= T.ivy1 ? 'block' : 'none', transform: `scale(${(1.35 - 0.35 * g).toFixed(4)})`, opacity: clamp(land * 5).toFixed(3) });
    css(ivyLbl, { opacity: clamp((t - T.allOfIt) / 0.25).toFixed(3) });
    homeApps.forEach((a, i) => {
      const t0 = T.replaces + 0.04 + [3, 1, 0, 2, 5, 4, 6][i] * 0.055; // the pull reaches the nearest first
      const p = X.accelExit(clamp((t - t0) / 0.36));
      const dx = IVY_AT[0] - a.x, dy = IVY_AT[1] - a.y;
      const bend = 18 * Math.sin(Math.PI * p) * (i % 2 ? 1 : -1);
      css(a.a, { transform: `translate(${f2(dx * p - dy / Math.hypot(dx, dy || 1) * bend)}px, ${f2(dy * p + dx / Math.hypot(dx, dy || 1) * bend)}px) scale(${(1 - 0.72 * p).toFixed(4)})`, opacity: (1 - clamp((p - 0.75) / 0.25)).toFixed(3), zIndex: '1' });
    });
    css(ivyTile, { zIndex: '3' });
    // the tap: the icon squashes a frame after the fingertip
    const pr = clamp((t - T.launch - 0.03) / 0.07) * (1 - clamp((t - T.launch - 0.12) / 0.12));
    if (t >= T.launch - 0.5) css(ivyTile, { transform: `scale(${(1 - 0.1 * pr).toFixed(4)})` });
    const dock = clamp((t - T.replaces) / 0.6);
    css(home.querySelector('.dock'), { opacity: (1 - 0.35 * dock).toFixed(3) });
  }

  // ---- the launch: the icon zooms into Ivy's own field, then the app is there
  if (t >= T.launch && t < T.launch + 0.75) {
    const u = X.softInOut(clamp((t - T.launch - 0.02) / 0.42));
    const x = lerp(IVY_AT[0] - 32, 0, u), y = lerp(IVY_AT[1] - 32, 0, u), w = lerp(64, 393, u), h = lerp(64, 852, u);
    css(launch, { transform: `translate(${f2(x)}px, ${f2(y)}px)`, width: `${f2(w)}px`, height: `${f2(h)}px`, borderRadius: `${f2(lerp(14.5, 56, u))}px`, opacity: (1 - clamp((t - T.launch - 0.45) / 0.25)).toFixed(3) });
    const ms = lerp(64 / 393 * 2.2, 1, u);
    css(launchMark, { transform: `translate(${f2(w / 2 - 196.5)}px, ${f2(h / 2 - 426)}px) scale(${ms.toFixed(4)})` });
  }

  // ---- Ivy: the conversation
  if (t >= T.launch + 0.2 && t < T.offA) drawChat(t);

  // ---- the end lock screen
  if (sc === 'lockB') {
    const list2 = [{ el: ivyNote, at: T.ivyNote, h: L.ivyNoteH }];
    drawStack(list2, t);
    const wake = clamp((t - T.lockB) / 0.3);
    css(lockB.s, { filter: wake < 1 ? `brightness(${lerp(0.4, 1, X.softLand(wake)).toFixed(3)})` : 'none' });
  }

  // ---- the fingertip
  drawFinger(t);

  // ---- the end card
  drawEnd(t);
}

function drawChat(t) {
  // which ask is in the composer
  let ai = -1;
  for (let i = 0; i < 3; i++) if (t >= TYPE[i][0] - 0.05 && t < SEND[i]) ai = i;
  const sending = SEND.findIndex((s) => t >= s && t < s + 0.12);
  // composer text
  let n = 0, lines = 1, cx = 0, cy = 0;
  if (ai >= 0) {
    const at = TYPE[ai];
    while (n < at.length && t >= at[n]) n++;
    const A = L.asks[ai];
    if (typed.dataset.ask !== String(ai)) { typed.dataset.ask = String(ai); typed.innerHTML = [...ASKS[ai]].map((c) => `<span>${c === ' ' ? ' ' : c}</span>`).join(''); }
    [...typed.children].forEach((s, i) => css(s, { visibility: i < n ? 'visible' : 'hidden' }));
    if (n > 0) { lines = A.lineOf[n - 1] + 1; cx = A.pos[n - 1].x; cy = A.pos[n - 1].y; }
  } else if (typed.dataset.ask !== '') { typed.dataset.ask = ''; typed.innerHTML = ''; }
  css(ph, { display: ai >= 0 && n > 0 ? 'none' : 'block' });
  const fh = 22 * lines + 24;
  css(field, { height: `${fh}px` });
  const caretOn = (ai >= 0 && n > 0) || (t > T.launch + 1.2 && ai < 0 && t < T.ask1[0].start && Math.floor(t / 0.5) % 2 === 0);
  css(caret, { display: caretOn ? 'block' : 'none', left: `${f2(n > 0 ? cx + 1 : 15)}px`, top: `${f2(n > 0 ? cy + 0.5 : 12.5)}px` }); // offsets already include the field's padding
  // send button press (2 frames down, back over 4)
  let pr = 0;
  for (const s of SEND) { const x = t - s; if (x >= -0.07 && x < 0.2) pr = Math.max(pr, x < 0 ? 1 + x / 0.07 : 1 - x / 0.2); }
  css(sendBtn, { transform: `scale(${(1 - 0.12 * clamp(pr)).toFixed(4)})`, filter: `brightness(${(1 + 0.25 * clamp(pr)).toFixed(3)})` });
  const G2 = chatLayout(t, fh);
  css(ivyBody, { height: `${f2(G2.bodyH)}px` });
  css(list, { transform: `translate3d(0, ${f2(G2.off)}px, 0)` });
  const ys = G2.ys;
  M.forEach((m, i) => {
    const vis = (m.at < 0 || t >= m.at) && m.a > 0.001;
    css(m.el, { display: vis ? 'block' : 'none' });
    if (!vis) return;
    const e = m.at < 0 ? 1 : clamp((t - m.at) / 0.28);
    const rise = (m.el.classList.contains('user') ? 34 : 18) * (1 - X.softLand(e));
    css(m.el, { position: 'absolute', left: m.el.classList.contains('user') ? 'auto' : '16px', right: m.el.classList.contains('user') ? '16px' : 'auto', top: `${f2(ys[i])}px`,
      transform: `translate3d(0, ${f2(rise)}px, 0)`, opacity: clamp(e * 3.5 * (m.kind === 'status' ? m.a : 1)).toFixed(3) });
    if (m.kind === 'status') {
      const sh = clamp((t - m.at - 0.1) / 0.42); // one shimmer pass: Ivy acting
      const span = m.el.querySelector('.shine');
      css(span, { clipPath: `inset(0 ${f2(100 - (sh * 130 - 0))}% 0 ${f2(Math.max(0, sh * 130 - 30))}%)` });
    }
  });
  drawPlan(t);
}
function planHeight(t) {
  // the card grows row by row (top, three steps, the approval block)
  const tops = L.planParts;
  let h = 0, prev = 0;
  tops.forEach((bottom, i) => { const seg0 = bottom - prev; prev = bottom; h += seg0 * X.softLand(clamp((t - T.rows.concat([T.appr])[i] + 0.02) / 0.3)); });
  return h + L.planPad * clamp((t - T.appr) / 0.3);
}
function drawPlan(t) {
  if (t < T.plan) return;
  const H = planHeight(t);
  css(plan, { height: `${f2(H)}px`, overflow: 'hidden' });
  planParts.forEach((p, i) => {
    const t0 = T.rows.concat([T.appr])[i];
    const e = clamp((t - t0) / 0.3);
    css(p, { opacity: clamp(e * 2.5).toFixed(3), transform: `translate3d(0, ${f2(10 * (1 - X.softLand(e)))}px, 0)` });
  });
  chips.forEach((c, i) => {
    const t0 = T.appr + 0.12 + i * 0.1;
    css(c, { opacity: clamp((t - t0) / 0.1).toFixed(3) });
    const flip = T.done + i * 0.12; // done: a two-frame pale flash, then the new state
    const on = t >= flip;
    const fl = t >= flip && t < flip + 2 / FPS;
    css(c.querySelector('.a'), { visibility: on ? 'hidden' : 'visible' });
    css(c.querySelector('.b'), { visibility: on ? 'visible' : 'hidden' });
    css(c, { background: fl ? 'rgba(76,186,127,.45)' : on ? 'rgba(76,186,127,.14)' : 'rgba(76,186,127,.07)', borderColor: on ? 'rgba(76,186,127,.6)' : 'rgba(76,186,127,.32)' });
  });
  // Approve: squash a frame after the fingertip, then it reads Approved
  const x = t - T.press;
  const pr = x < 0 ? 0 : x < 0.07 ? x / 0.07 : Math.max(0, 1 - (x - 0.07) / 0.16);
  const done = t >= T.done;
  css(goBtn, { transform: `scale(${(1 - 0.08 * pr).toFixed(4)})`, background: done ? 'rgba(76,186,127,.16)' : '#4CBA7F', color: done ? '#4CBA7F' : '#012B24', boxShadow: done ? 'inset 0 0 0 1px rgba(76,186,127,.6)' : 'none' });
  css(goL1, { visibility: done ? 'hidden' : 'visible' });
  css(goL2, { visibility: done ? 'visible' : 'hidden' });
}

function drawFinger(t) {
  // two touches in the film: Ivy's icon, and Approve
  const touches = [
    { at: T.launch, pt: () => [IVY_AT[0] + 4, IVY_AT[1] + 6], on: (tt) => tt >= T.home },
    { at: T.press, pt: () => { const G3 = chatLayout(T.press); const pi = M.findIndex((m) => m.kind === 'plan'); return [16 + L.goC[0], 112 + G3.off + G3.ys[pi] + L.goC[1]]; }, on: () => true },
  ];
  let shown = false;
  for (const f of touches) {
    const t0 = f.at - 0.3, t1 = f.at + 0.4;
    if (t < t0 || t > t1 || !f.on(t)) continue;
    const [x, y] = f.pt();
    // the finger comes down: large, soft and faint above the glass, then a firm contact; lifts off after the press
    const down = X.snapSettle(clamp((t - (f.at - 0.24)) / 0.22));
    const up = X.accelExit(clamp((t - f.at - 0.14) / 0.22));
    const press = clamp(1 - Math.abs(t - f.at - 0.035) / 0.06);
    const s = lerp(2.3, 1, down) * (1 - 0.12 * press) + 1.1 * up;
    const blur = 9 * (1 - down) + 7 * up;
    const op = clamp((t - (f.at - 0.24)) / 0.08) * (1 - up) * (0.55 + 0.45 * down);
    css(finger, { display: op > 0.002 ? 'block' : 'none', transform: `translate(${f2(x + 10 * (1 - down))}px, ${f2(y + 16 * (1 - down))}px) scale(${s.toFixed(4)})`, opacity: op.toFixed(3), filter: `blur(${blur.toFixed(2)}px)` });
    shown = true;
  }
  if (!shown) css(finger, { display: 'none' });
}
// the conversation's geometry at time t: items grow in (insertion) and the list sits on the composer, like any chat
function chatLayout(t, fh = 46) {
  const barH = L.barBase + (fh - 46), bodyH = 852 - 112 - barH;
  let y = 16;
  const ys = [];
  for (const m of M) {
    let a = m.at < 0 ? 1 : X.softLand(clamp((t - m.at) / 0.3));
    if (m.kind === 'status' && t >= m.until) a = 1 - X.softLand(clamp((t - m.until) / 0.22));
    ys.push(y);
    y += (m.kind === 'plan' ? planHeight(t) + 12 : m.h) * a;
    m.a = a;
  }
  return { ys, bodyH, off: bodyH - (y + 2) };
}

function drawEnd(t) {
  const on = t >= T.swap;
  show(end, on);
  if (!on) return;
  // the icon's flat field becomes a lit surface
  css(endFlat, { opacity: (1 - X.softInOut(clamp((t - T.swap) / 0.9))).toFixed(3) });
  // the wordmark: arrives oversize from the icon (where the dive left it) and settles before "Ivy" is heard
  const s0 = DIVE_S0 * Math.pow(DIVE_K, (T.swap - T.dive) * FPS); // camera scale at the swap
  const iconPx = 38 * s0;
  const mh0 = (iconMark.y1 - iconMark.y0) * iconPx, mcx0 = 960 + ((iconMark.x0 + iconMark.x1) / 2 - 0.5) * iconPx, mcy0 = 540 + ((iconMark.y0 + iconMark.y1) / 2 - 0.5) * iconPx;
  const u = X.snapSettle(clamp((t - T.swap) / 0.42));
  // after the line: it rides up and contracts a little, alive to the last frame
  const lift = X.softInOut(clamp((t - T.tag[0].start + 0.25) / 0.5));
  const creep = (1 - 0.03 * clamp((t - T.caps[0]) / (DUR - T.caps[0]))) * (1 - 0.06 * X.softLand(clamp((t - T.caps[2]) / 0.5)));
  const mh = Math.exp(lerp(Math.log(mh0), Math.log(MARK_H), u)) * creep;
  const cyF = lerp(540, MARK_Y, lift);
  const mcx = lerp(mcx0, 960, u), mcy = lerp(mcy0, cyF, u);
  const sc = mh / MARK_H;
  css(mark, { transform: `translate(${f2(mcx - (L.markW * sc) / 2)}px, ${f2(mcy - mh / 2)}px) scale(${sc.toFixed(5)})` });
  // the tagline lands word by word on the voice; then the offer, one line at a time, each replacing the last
  const OUT = 0.22; // each line leaves (up, accelerating) before the next one arrives
  const lines = [{ c: tagL, in: (i) => T.tag[i].start - 0.07, out: T.caps[0] - OUT }, { c: capL[0], in: (i) => T.caps[0] + i * 0.09, out: T.caps[1] - OUT },
    { c: capL[1], in: (i) => T.caps[1] + i * 0.07, out: T.caps[2] - OUT }, { c: capL[2], in: () => T.caps[2], out: Infinity }];
  for (const ln of lines) {
    const any = t >= ln.in(0) - 0.01 && t < ln.out + OUT + 0.02;
    show(ln.c.l, any);
    if (!any) continue;
    const o = X.accelExit(clamp((t - ln.out) / OUT));
    css(ln.c.l, { transform: `translate3d(0, ${f2(-46 * o)}px, 0) scale(${creep.toFixed(4)})`, opacity: (1 - o).toFixed(3) });
    ln.c.ws.forEach((w, i) => {
      const e = clamp((t - ln.in(i)) / 0.42);
      css(w, { transform: `translate3d(0, ${f2(64 * (1 - X.snapSettle(e)))}px, 0)`, opacity: clamp(e * 4).toFixed(3) });
    });
  }
}

// ---------------------------------------------------------------- seek contract
const stage = main;
window.__seek = (t) => {
  t = clamp(t, 0, DUR - 1 / FPS / 4);
  // Chromium can keep a stale paint of positioned children inside animated clips; a layout rebuild per frame keeps every frame independent
  stage.style.display = 'none'; void stage.offsetHeight; stage.style.display = '';
  seek(t);
};
window.__duration = DUR;
readyResolve(true);
window.seek = window.__seek; // tools/render.mjs (our own renderer) uses window.seek / window.ready
window.post = (t) => ({ // finishing for tools/render.mjs: a lens vignette, fine grain, a breath of fringing on the two hits
  vignette: t < T.swap ? 0.46 : 0.3, grain: 0.035,
  ca: (t >= T.press ? 1.4 * Math.exp(-(t - T.press) * 7) : 0) + (t >= T.swap ? 1.6 * Math.exp(-(t - T.swap) * 6) : 0),
});
window.subframes = (t) => { // 180-degree shutter samples; more where the camera moves fast
  const near = (a, d) => t >= a && t <= a + d;
  return near(T.dive, T.swap - T.dive + 0.1) || near(T.overpaying - 0.4, 0.75) || near(T.launch - 0.05, 0.6) || near(T.replaces, 0.8) ? 12 : 8;
};
window.DURATION = DUR;
window.__seek(0);
window.ready = true;
