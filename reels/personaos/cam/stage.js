/* stage.js: a small WebGL2 stage for films shot with one physical camera.

   The world is a sheet of paper (z = 0) with things standing just off it. Units are the layouts' pixels: x right,
   y DOWN, z toward the viewer, so a station laid out for a 1080x1920 frame is framed 1:1 when the camera sits D0 away.

   Every output frame is the average of N full renders. Each one gets its own moment inside the shutter, its own point on
   the lens, its own point on the lights and its own sub-pixel offset, so motion blur, depth of field, soft shadows and
   antialiasing all come from the same exposure instead of being filters. Everything is a pure function of time.

   Plates are canvas-drawn textures with optional thickness (a stack of slices, shaded as an edge). Mo is a real sphere:
   his art is a billboard with sphere depth, his eyes live on the surface. */
'use strict';

/* ---------- time ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const binom = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; };
// regularised beta: starts and stops with zero speed (and zero acceleration for a, b >= 3); a:b sets where the speed peaks
const beta = (a, b) => { const n = a + b - 1, c = []; for (let j = a; j <= n; j++) c.push([j, binom(n, j)]);
  return p => { p = clamp(p); let s = 0; for (const [j, k] of c) s += k * p ** j * (1 - p) ** (n - j); return s; }; };
const E = { glide: beta(3, 3), settle: beta(3, 6), land: beta(2, 6), launch: beta(5, 3), soft: beta(2, 2), lin: p => clamp(p) };
/* a track is a start value plus overlapping moves; moves add up, so one can begin while another is still settling */
function track(v0) {
  const m = []; let last = v0;
  const f = t => { let v = v0; for (const [a, d, dv, e] of m) if (t > a) v += dv * (t >= a + d ? 1 : e((t - a) / d)); return v; };
  f.to = (t, d, v, e = E.glide) => { m.push([t, d, v - last, e]); last = v; return f; };
  f.by = (t, d, dv, e = E.glide) => { m.push([t, d, dv, e]); last += dv; return f; };
  return f;
}
const ev = (p, t) => (typeof p === 'function' ? p(t) : p);

/* ---------- matrices (column major, GL space: y up) ---------- */
const mul = (a, b) => { const o = new Float64Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const I4 = () => new Float64Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
const R = Math.PI / 180;
function trs(x, y, z, rx, ry, rz, sx, sy, px = 0, py = 0) {            // rz clockwise on screen; rx > 0 lifts the top edge, ry > 0 sends the right edge back
  const a = rx * R, b = ry * R, c = -rz * R, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
  const m = new Float64Array([
    (cb * cc) * sx, (cb * sc) * sx, -sb * sx, 0,
    (sa * sb * cc - ca * sc) * sy, (sa * sb * sc + ca * cc) * sy, sa * cb * sy, 0,
    ca * sb * cc + sa * sc, ca * sb * sc - sa * cc, ca * cb, 0, x, -y, z, 1]);
  if (px || py) { m[12] += m[0] * -px + m[4] * py; m[13] += m[1] * -px + m[5] * py; m[14] += m[2] * -px + m[6] * py; }
  return m;
}
const norm = v => { const l = Math.hypot(...v); return v.map(q => q / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/* ---------- shaders ---------- */
const COMMON = `#version 300 es
precision highp float; precision highp int;
uniform sampler2D uSK, uSD; uniform vec4 uReg; uniform vec2 uLK, uLD; uniform vec4 uMo; uniform vec3 uEye; uniform float uMoSh;
uniform float uSpread, uFocus; uniform vec2 uTj;                         // lens-sample spacing in px at infinite defocus; focus distance
const float ZM = 200., ZR = 3400.;
const vec3 LK = vec3(-.300, .520, 1.);
float bias() { float s = uSpread * abs(1. - uFocus * gl_FragCoord.w); return .5 * log2(1. + s * s); }
float tap(sampler2D S, vec2 q, float z) { vec2 uv = (q - uReg.xy) / uReg.zw; if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) return 0.;
  float d = textureLod(S, uv, 0.).r; if (d >= 1.) return 0.; float h = (1. - d) * ZR - ZM; return h > z ? 1. : 0.; }
float occ(sampler2D S, vec3 p, vec2 L, float r) { return tap(S, p.xy - L * p.z + uTj * r, p.z + 3.5); }   // the samples' own offsets do the filtering
/* Mo's shadow is analytic: a glass ball, so the shadow is violet and has a bright middle where he focuses the light */
vec3 moShade(vec3 p, vec3 n) {
  if (uMo.w <= 0. || uMoSh <= 0.) return vec3(1.);
  vec3 L = normalize(LK), c = uMo.xyz - p; float along = dot(c, L), R = uMo.w; float d = length(c - L * along) / R, far = max(0., along / R - 1.);
  float pen = .16 + .26 * far, k = along < 0. ? 0. : smoothstep(1. + pen, 1. - pen, d) / (1. + .22 * far * far);
  float caus = exp(-d * d * 5.) * exp(-far * .9);
  float l2 = dot(c, c), ao = max(0., dot(n, c) / sqrt(l2)) * R * R / l2; ao = min(1., ao) ; ao *= ao * .75 + .25;
  vec3 s = mix(vec3(1.), vec3(.70, .62, .92), .62 * k); s = mix(s, vec3(1.02, .99, 1.06), .55 * caus * k);
  return mix(vec3(1.), s * mix(vec3(1.), vec3(.60, .54, .74), .62 * ao), uMoSh);
}
vec3 lit(vec3 p, vec3 n) {
  float k = occ(uSK, p, uLK, 5.), d = occ(uSD, p, uLD, 9.);
  vec3 s = mix(vec3(1.), vec3(.70, .685, .745), .74 * k) * mix(vec3(1.), vec3(.60, .59, .66), .62 * d);
  return s * moShade(p, n);
}
`;
const VS_PLATE = `#version 300 es
layout(location = 0) in vec2 aP; uniform mat4 uM, uVP; uniform vec4 uRect; uniform float uTh, uL, uJ; uniform vec4 uReg; uniform vec2 uSL; uniform int uPass;
out vec2 vUV, vLoc; out vec3 vW; flat out float vTop;
void main() { float j = float(gl_InstanceID); vTop = j < .5 ? 1. : 0.;
  float z = j < .5 ? uTh : (uTh - .25) * (1. - (j - uJ) / max(1., uL - 1.));
  vUV = aP; vLoc = uRect.xy + aP * uRect.zw; vec4 w = uM * vec4(vLoc.x, -vLoc.y, z, 1.); vW = w.xyz;
  if (uPass == 1) { vec2 q = w.xy - uSL * w.z; gl_Position = vec4((q - uReg.xy) / uReg.zw * 2. - 1., (1. - (w.z + 200.) / 3400.) * 2. - 1., 1.); }
  else gl_Position = uVP * w; }`;
const FS_SHADOW = `#version 300 es
precision highp float; in vec2 vUV, vLoc; in vec3 vW; flat in float vTop; uniform sampler2D uT; uniform float uA, uThr; uniform vec4 uClip;
void main() { float a = texture(uT, vUV).a * uA; if (vLoc.x < uClip.x || vLoc.y < uClip.y || vLoc.x > uClip.z || vLoc.y > uClip.w) a = 0.; if (a <= uThr) discard; }`;
const FS_PLATE = COMMON + `
in vec2 vUV, vLoc; in vec3 vW; flat in float vTop; out vec4 o; uniform sampler2D uT; uniform mat4 uM;
uniform float uA, uThr, uGloss, uFlat; uniform vec4 uClip, uTint;
void main() {
  float b = bias(); vec4 c = texture(uT, vUV, b); float a = c.a * uA;
  float e = 1.2; a *= smoothstep(uClip.x - e, uClip.x + e, vLoc.x) * smoothstep(uClip.y - e, uClip.y + e, vLoc.y) * (1. - smoothstep(uClip.z - e, uClip.z + e, vLoc.x)) * (1. - smoothstep(uClip.w - e, uClip.w + e, vLoc.y));
  if (a <= uThr) discard;
  vec3 col = c.rgb / max(c.a, .004); col = mix(col, uTint.rgb, uTint.a); col *= col;
  vec3 N = normalize(uM[2].xyz), V = normalize(uEye - vW), L = normalize(LK);
  float sh = uFlat > .5 ? 1. : .76 + .24 * max(0., dot(N, L)) / L.z;
  col *= min(sh, 1.10) * lit(vW, N);
  if (uGloss > 0.) {                                   // one long softbox above the set, read in the surface as the camera moves
    vec3 r = reflect(-V, N); float x = r.x / max(.2, r.z), y = r.y / max(.2, r.z);
    float box = smoothstep(.36, .0, abs(y - .42 + .22 * x)), fr = .35 + .65 * pow(1. - max(0., dot(N, V)), 3.);
    col += uGloss * box * fr * vec3(.92, .90, 1.);
  }
  o = vec4(sqrt(col), 1.);
}`;
/* the edge of a thick plate: a wall along the outline traced from its texture */
const VS_WALL = `#version 300 es
layout(location = 0) in vec4 aW; layout(location = 1) in float aK; uniform mat4 uM, uVP; uniform float uTh; out vec3 vW, vN; out vec2 vLoc; out float vK;
void main() { vK = aK; vLoc = aW.xy; vN = uM[0].xyz * aW.z - uM[1].xyz * aW.w; vec4 w = uM * vec4(aW.x, -aW.y, aK * uTh, 1.); vW = w.xyz; gl_Position = uVP * w; }`;
const FS_WALL = `#version 300 es
precision highp float; in vec3 vW, vN; in vec2 vLoc; in float vK; out vec4 o; uniform vec3 uSide, uEye; uniform vec4 uClip, uTint; uniform float uA, uThr;
void main() { if (uA <= uThr || vLoc.x < uClip.x || vLoc.y < uClip.y || vLoc.x > uClip.z || vLoc.y > uClip.w) discard;
  vec3 n = normalize(vN), V = normalize(uEye - vW); float k = .5 + .5 * dot(n, normalize(vec3(-.5, .75, .35))); vec3 c = mix(uSide, uTint.rgb * .8, uTint.a); c *= c;
  c *= (.38 + .80 * k) * mix(.70, 1., smoothstep(0., .8, vK)); c += .05 * pow(k, 3.) * smoothstep(.86, 1., vK);   // a thin catch of light where the edge meets the face
  o = vec4(sqrt(c), 1.); }`;
const VS_PAGE = `#version 300 es
layout(location = 0) in vec2 aP; uniform mat4 uVP; uniform vec4 uRect; out vec3 vW; void main() { vW = vec3(uRect.xy + aP * uRect.zw, 0.); gl_Position = uVP * vec4(vW, 1.); }`;
const FS_PAGE = COMMON + `
in vec3 vW; out vec4 o; uniform sampler2D uT; uniform vec3 uPaper;
void main() { float t = texture(uT, vW.xy / 420., bias()).r - .5; float t2 = textureLod(uT, vW.yx / 2900. + .37, 0.).r - .5;
  vec3 pa = uPaper * uPaper, col = pa * (1. + .050 * t + .018 * t2) * lit(vW, vec3(0., 0., 1.));
  float far = smoothstep(4200., 9000., 1. / gl_FragCoord.w); col = mix(col, pa, far);
  o = vec4(sqrt(col), 1.); }`;
const VS_MO = `#version 300 es
layout(location = 0) in vec2 aP; uniform mat4 uVP; uniform vec4 uMo; uniform vec3 uR, uU, uFw; uniform vec2 uSq; out vec2 vP; out vec3 vW;
void main() { vP = (aP * 2. - 1.) * 1.04; vec3 w = uMo.xyz + uMo.w * (uR * vP.x * uSq.x + uU * vP.y * uSq.y); vW = w; gl_Position = uVP * vec4(w, 1.); }`;
const FS_MO = COMMON + `
in vec2 vP; in vec3 vW; out vec4 o; uniform sampler2D uT; uniform mat4 uVP; uniform float uThr; uniform vec3 uR, uU, uFw;
uniform vec4 uE0, uE1; uniform vec3 uEr0, uEr1; uniform float uPx;   // eye: centre, half-size | rotation, open, happy
vec4 eye(vec2 p, vec4 e, vec3 r, float w) {            // returns premultiplied colour of one eye, in Mo's 1050 px art space
  vec2 q = p - e.xy; float c = cos(r.x), s = sin(r.x); q = vec2(c * q.x + s * q.y, -s * q.x + c * q.y);
  float op = max(.05, r.y), show = 1. - clamp(r.z * 1.6 - .3, 0., 1.);
  vec2 k = vec2(q.x / e.z, q.y / (e.w * op)); float f = length(k), gd = length(vec2(k.x / e.z, k.y / (e.w * op))) / max(f, 1e-4); float d = (f - 1.) / max(gd, 1e-5);
  float a = (1. - smoothstep(-w, w, d)) * show; vec3 col = vec3(.192, .172, .208);
  vec2 h = vec2(q.x - e.z * .28, q.y / op + e.w * .58); h = vec2(.643 * h.x - .766 * h.y, .766 * h.x + .643 * h.y); float hl = (1. - smoothstep(1. - w / 9., 1. + w / 9., length(h / vec2(13., 8.5))));
  col = mix(col, vec3(1.), hl * .95);
  float hp = clamp(r.z * 1.6 - .5, 0., 1.), W = e.z * 1.5, H = W * .72; float x = clamp(q.x, -W, W); float y = -.6375 * H + (x / W) * (x / W) * 1.0875 * H, sl = 2. * x / (W * W) * 1.0875 * H;
  float da = length(vec2(q.x - x, (q.y - y) / sqrt(1. + sl * sl))) - 11. * hp; float aa = (1. - smoothstep(-w, w, da)) * hp;
  vec3 cc = mix(col, vec3(.17, .152, .176), aa); return vec4(cc, max(a, aa)); }
void main() {
  float b = bias(); vec4 c = texture(uT, vec2(.5 + vP.x * .4952 + .0008, .5 - vP.y * .4952 + .0006), b); if (c.a <= uThr) discard;
  vec3 col = c.rgb / max(c.a, .004); col *= col; float rr = dot(vP, vP), zz = sqrt(max(0., 1. - rr));
  vec2 p = vec2(525. + vP.x * 516., 525. - vP.y * 516.); float w = max(1.2, uPx * .75 * exp2(b));
  vec4 e = eye(p, uE0, uEr0, w); col = mix(col, e.rgb * e.rgb, e.a); e = eye(p, uE1, uEr1, w); col = mix(col, e.rgb * e.rgb, e.a);
  vec3 wp = vW + uFw * -uMo.w * zz, n = normalize(uR * vP.x + uU * vP.y - uFw * zz);
  col *= 1. - .16 * smoothstep(.1, -1., n.z) * smoothstep(1.6, .9, uMo.z / uMo.w);
  vec4 q = uVP * vec4(wp, 1.); gl_FragDepth = clamp((q.z / q.w) * .5 + .5, 0., 1.);
  o = vec4(sqrt(col), 1.);
}`;
const VS_FULL = `#version 300 es
layout(location = 0) in vec2 aP; out vec2 vUV; void main() { vUV = aP; gl_Position = vec4(aP * 2. - 1., 0., 1.); }`;
const FS_ADD = `#version 300 es
precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D uT; uniform float uW; void main() { vec3 c = texture(uT, vUV).rgb; o = vec4(c * c * uW, 1.); }`;
const FS_OUT = `#version 300 es
precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D uT; uniform float uSeed, uGrain;
float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031 + uSeed); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main() { vec3 c = sqrt(texture(uT, vUV).rgb); vec2 d = (vUV - vec2(.30, .72)) * vec2(1., 1.25);
  c *= 1. - .040 * smoothstep(.25, 1.15, length(d));
  float n = h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 71.7) - 1.; o = vec4(c + n * uGrain, 1.); }`;

/* ---------- the stage ---------- */
class Stage {
  constructor(canvas, { W = 1080, H = 1920, D0 = 2600, paper = '#FAFAF7' } = {}) {
    canvas.width = W; canvas.height = H; this.cv = canvas; this.W = W; this.H = H; this.D0 = D0; this.paper = paper;
    const gl = this.gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true });
    if (!gl) throw new Error('WebGL2 is needed'); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear'); gl.getExtension('EXT_float_blend');
    this.aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    this.P = { plate: this.prog(VS_PLATE, FS_PLATE), shadow: this.prog(VS_PLATE, FS_SHADOW), wall: this.prog(VS_WALL, FS_WALL), page: this.prog(VS_PAGE, FS_PAGE), mo: this.prog(VS_MO, FS_MO), add: this.prog(VS_FULL, FS_ADD), out: this.prog(VS_FULL, FS_OUT) };
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    const va = this.va = gl.createVertexArray(); gl.bindVertexArray(va); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.scene = this.fbo(W, H, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, true); this.acc = this.fbo(W, H, gl.RGBA32F, gl.RGBA, gl.FLOAT); this.out = this.fbo(W, H, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE);
    this.SN = Math.round(1792 * Math.sqrt(W / 1080) / 2) * 2; this.shK = this.depthFbo(this.SN); this.shD = this.depthFbo(this.SN >> 1);
    this.items = []; this.mo = null; this.cam = null; this.tooth = this.toothTex(); this.setSamples(16);
  }
  prog(vs, fs) { const gl = this.gl, p = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(k); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; }
  fbo(w, h, i, f, ty, depth) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, ty, null);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    if (depth) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r); }
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('fbo'); return { b, t, w, h }; }
  depthFbo(n) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT16, n, n, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_SHORT, null);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); return { b, t, n }; }
  tex(src, repeat) { const gl = this.gl, t = gl.createTexture(); this.upload(t, src);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE);
    if (this.aniso && !repeat) gl.texParameterf(gl.TEXTURE_2D, this.aniso.TEXTURE_MAX_ANISOTROPY_EXT, 2); if (repeat) gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_NEAREST); return t; }
  upload(t, src) { const gl = this.gl; gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); }
  toothTex() { const n = 512, c = new OffscreenCanvas(n, n), x = c.getContext('2d'), im = x.createImageData(n, n), a = new Float32Array(n * n); let s = 7; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (const [g, k] of [[128, .30], [256, .35], [512, .35]]) { const v = Array.from({ length: g * g }, r), q = n / g; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = i / q, Y = j / q, i0 = X | 0, j0 = Y | 0, fx = X - i0, fy = Y - j0, G = (p, o) => v[((o % g) * g) + (p % g)]; a[j * n + i] += k * lerp(lerp(G(i0, j0), G(i0 + 1, j0), fx), lerp(G(i0, j0 + 1), G(i0 + 1, j0 + 1), fx), fy); } }
    for (let i = 0; i < n * n; i++) { im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = 255 * a[i]; im.data[i * 4 + 3] = 255; } x.putImageData(im, 0, 0); return this.tex(c, true); }
  /* the exposure pattern: time is stratified; lens, light, coverage and pixel offsets are decorrelated from it */
  setSamples(N) { this.N = N; const g = (Math.sqrt(5) - 1) / 2, fr = x => x - Math.floor(x), GA = Math.PI * (3 - Math.sqrt(5)); let st = 1; while (st < N && (Math.gcd = (a, b) => b ? Math.gcd(b, a % b) : a)(st, N) !== 1 || st < N * g * .6) st++; while (Math.gcd(st, N) !== 1) st++;
    const pm = (i, k) => (i * st * k + k) % N, odd = k => { while (Math.gcd(k, N) !== 1) k++; return k; }, k1 = odd(3), k2 = odd(5), k3 = odd(7);
    this.S = Array.from({ length: N }, (_, i) => { const a = pm(i, k1), b = pm(i, k2), c = pm(i, k3), d = pm(i, 1), ra = Math.sqrt((a + .5) / N), rb = Math.sqrt((b + .5) / N), rd = Math.sqrt((c + .5) / N);
      return { t: (i + .5) / N, lx: N < 3 ? 0 : ra * Math.cos(a * GA), ly: N < 3 ? 0 : ra * Math.sin(a * GA), kx: N < 3 ? 0 : rb * Math.cos(b * GA), ky: N < 3 ? 0 : rb * Math.sin(b * GA), dx: rd * Math.cos(c * GA + 1), dy: rd * Math.sin(c * GA + 1),
        thr: (d + .5) / N, jx: (fr(i * .7548776662 + .5) - .5) * 1.15, jy: (fr(i * .5698402910 + .5) - .5) * 1.15, j: .04 + .9 * fr(i * g + .3) }; }); }

  /* ---------- building ---------- */
  group(o = {}) { const g = { grp: true, parent: null, px: 0, py: 0, dx: 0, dy: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1, on: null, a: 1, ...o }; g._t = NaN; return g; }
  /* draw(ctx) paints in local units with (0,0) at the top left of a w x h box; the plate's home is the box centre */
  plate(o) { const p = { w: 10, h: 10, pad: 26, den: 2, x: 0, y: 0, dx: 0, dy: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1, sx: 1, sy: 1, a: 1, th: 0, side: '#C9C6D0', gloss: 0, flat: 0, on: null, parent: null, clip: null, tint: null, cast: 1, ox: 0, oy: 0, ...o };
    const cw = Math.ceil((p.w + 2 * p.pad) * p.den), ch = Math.ceil((p.h + 2 * p.pad) * p.den); p.cv = new OffscreenCanvas(cw, ch); p.ctx = p.cv.getContext('2d', p.key ? { willReadFrequently: false } : {}); p.cw = cw; p.ch = ch;
    p.paint = t => { const c = p.ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cw, ch); c.setTransform(p.den, 0, 0, p.den, p.pad * p.den, p.pad * p.den); p.draw(c, t); };
    if (p.th > 1.5) { p.paint(0); p.wall = this.outline(p); }
    if (!p.key) { p.paint(0); p.tex = this.tex(p.cv); p.cv = p.ctx = null; } else p.k = undefined;
    p.rect = [-p.w / 2 - p.pad - p.ox, -p.h / 2 - p.pad - p.oy, cw / p.den, ch / p.den]; p.rad = Math.hypot(p.w, p.h) / 2 + 40 + Math.hypot(p.ox, p.oy);
    const hx = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16) / 255); p.sideC = hx(p.side); this.items.push(p); return p; }
  /* trace the half-coverage outline of a plate's texture and stand a wall on it */
  outline(p) { const { cw, ch, den, pad } = p, A = p.ctx.getImageData(0, 0, cw, ch).data, a = (x, y) => (x < 0 || y < 0 || x >= cw || y >= ch ? 0 : A[(y * cw + x) * 4 + 3]), T = 127.5, nx = new Map(), P = new Map(), W = cw + 2;
    const cut = (x0, y0, x1, y1) => { const u = a(x0, y0), v = a(x1, y1), k = (T - u) / (v - u), id = (y0 + 1) * W * 2 + (x0 + 1) * 2 + (y0 === y1 ? 0 : 1); if (!P.has(id)) P.set(id, [lerp(x0, x1, k) + .5, lerp(y0, y1, k) + .5]); return id; };
    for (let y = -1; y < ch; y++) for (let x = -1; x < cw; x++) { const c = (a(x, y) > T) | (a(x + 1, y) > T) << 1 | (a(x + 1, y + 1) > T) << 2 | (a(x, y + 1) > T) << 3; if (!c || c === 15) continue;
      const t = () => cut(x, y, x + 1, y), b = () => cut(x, y + 1, x + 1, y + 1), l = () => cut(x, y, x, y + 1), r = () => cut(x + 1, y, x + 1, y + 1), S = (i, j) => nx.set(i, j);   // solid on the right of travel
      switch (c) { case 1: S(t(), l()); break; case 2: S(r(), t()); break; case 3: S(r(), l()); break; case 4: S(b(), r()); break; case 5: S(t(), l()); S(b(), r()); break; case 6: S(b(), t()); break; case 7: S(b(), l()); break;
        case 8: S(l(), b()); break; case 9: S(t(), b()); break; case 10: S(r(), t()); S(l(), b()); break; case 11: S(r(), b()); break; case 12: S(l(), r()); break; case 13: S(t(), r()); break; case 14: S(l(), t()); break; } }
    const out = []; const seen = new Set();
    for (const st of nx.keys()) { if (seen.has(st)) continue; const L = []; let k = st; while (k !== undefined && !seen.has(k)) { seen.add(k); L.push(P.get(k)); k = nx.get(k); } if (L.length < 6) continue;
      // smooth out the pixel grid, then keep only the points the shape needs
      const n = L.length, sm = L.map((q, i) => { const u = L[(i + n - 1) % n], v = L[(i + 1) % n]; return [(u[0] + 2 * q[0] + v[0]) / 4, (u[1] + 2 * q[1] + v[1]) / 4]; }), keep = new Uint8Array(n), tol = .16 * Math.min(1.5, den);
      const dp = (i, j) => { let m = 0, w = -1; const [x0, y0] = sm[i % n], [x1, y1] = sm[j % n], len = Math.hypot(x1 - x0, y1 - y0) || 1e-6; for (let q = i + 1; q < j; q++) { const [x, y] = sm[q % n], d = len < 1e-3 ? Math.hypot(x - x0, y - y0) : Math.abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / len; if (d > m) { m = d; w = q; } } if (m > tol && w > 0) { dp(i, w); keep[w % n] = 1; dp(w, j); } };
      const h = n >> 1; keep[0] = keep[h] = 1; dp(0, h); dp(h, n); const K = sm.filter((_, i) => keep[i]).map(([x, y]) => [x / den - pad - p.w / 2 - p.ox, y / den - pad - p.h / 2 - p.oy]), m = K.length; if (m < 3) continue;
      const N = K.map((q, i) => { const v = K[(i + 1) % m], dx = v[0] - q[0], dy = v[1] - q[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; }), mix = (u, v) => { const d = u[0] * v[0] + u[1] * v[1]; if (d < .8) return null; const x = u[0] + v[0], y = u[1] + v[1], l = Math.hypot(x, y); return [x / l, y / l]; };
      for (let i = 0; i < m; i++) { const q = K[i], v = K[(i + 1) % m], n0 = mix(N[(i + m - 1) % m], N[i]) || N[i], n1 = mix(N[i], N[(i + 1) % m]) || N[i]; for (const [c, nn, k] of [[q, n0, 0], [v, n1, 0], [q, n0, 1], [q, n0, 1], [v, n1, 0], [v, n1, 1]]) out.push(c[0], c[1], -nn[0], -nn[1], k); } }
    if (!out.length) return null; const gl = this.gl, va = gl.createVertexArray(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(out), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 20, 16); gl.bindVertexArray(this.va); return { va, n: out.length / 5 }; }
  font(o) { return `${o.weight || 600} ${o.size}px Inter`; }
  measure(txt, o) { const c = this._m || (this._m = new OffscreenCanvas(8, 8).getContext('2d')); c.font = this.font(o); c.letterSpacing = ((o.ls || 0) * o.size) + 'px'; return c.measureText(txt).width; }
  /* a line of type set exactly as the CSS layouts set it; split into words or letters that keep their set positions */
  text(txt, o) { o = { size: 64, weight: 600, ls: -.028, lh: 1, cx: 540, top: 0, color: '#111115', split: 'line', den: 2, ...o };
    const W = this.measure(txt, o), x0 = o.left != null ? o.left : o.right != null ? o.right - W : o.cx - W / 2, lh = o.lh * (o.lh < 4 ? o.size : 1), base = o.top + lh / 2 + .3638 * o.size;
    const parts = []; if (o.split === 'line') parts.push([txt, 0]); else if (o.split === 'word') { let i = 0; for (const w of txt.split(' ')) { parts.push([w, i]); i += w.length + 1; } } else [...txt].forEach((c, i) => c !== ' ' && parts.push([c, i]));
    const { split, cx, left, right, top, ...rest } = o;
    return parts.map(([s, i]) => { const w = this.measure(s, o), x = x0 + (o.split === 'char' ? this.measure(txt.slice(0, i + s.length), o) - w : this.measure(txt.slice(0, i), o)), h = o.size * 1.22;
      const p = this.plate({ ...rest, w, h, x: x + w / 2, y: base - .3638 * o.size, draw: c => { c.font = this.font(o); c.letterSpacing = (o.ls * o.size) + 'px'; c.fillStyle = o.color; c.textBaseline = 'alphabetic'; c.fillText(s, 0, h / 2 + .3638 * o.size); } });
      p.txt = s; p.left = x; p.right = x + w; p.base = base; return p; }); }

  /* ---------- transforms ---------- */
  mat(g, t) { if (!g) return null; if (g._t === t) return g._m; const L = trs(ev(g.px, t) + ev(g.dx, t), ev(g.py, t) + ev(g.dy, t), ev(g.z, t), ev(g.rx, t), ev(g.ry, t), ev(g.rz, t), ev(g.s, t), ev(g.s, t), g.px, g.py); const pm = this.mat(g.parent, t); g._m = pm ? mul(pm, L) : L; g._t = t; return g._m; }
  alive(p, t) { for (let q = p; q; q = q.parent) if (q.on && (t < q.on[0] || t >= q.on[1])) return false; return true; }
  alpha(p, t) { let a = 1; for (let q = p; q; q = q.parent) a *= ev(q.a, t); return a; }
  /* where a point of a group sits in the world (y down) */
  world(g, x, y, z = 0, t = 0) { const m = this.mat(g, t); if (!m) return [x, y, z]; return [m[0] * x - m[4] * y + m[8] * z + m[12], -(m[1] * x - m[5] * y + m[9] * z + m[13]), m[2] * x - m[6] * y + m[10] * z + m[14]]; }

  camera(t) { const c = this.cam, g = k => ev(c[k], t), D = g('d') * this.D0, ya = g('yaw') * R, pi = g('pitch') * R, ro = g('roll') * R;
    const T = [g('x'), -g('y'), g('z') || 0], dir = [Math.sin(ya) * Math.cos(pi), -Math.sin(pi), Math.cos(ya) * Math.cos(pi)], eye = T.map((v, i) => v + dir[i] * D), fw = dir.map(v => -v);
    // screen up starts as page up, seen from this side; roll turns it (positive roll turns the picture clockwise)
    let r = norm(cross(fw, [0, 1, 0])), u = cross(r, fw); const cr = Math.cos(ro), sr = Math.sin(ro); [r, u] = [r.map((v, i) => v * cr + u[i] * sr), u.map((v, i) => v * cr - r[i] * sr)];
    const fp = [g('x') + (g('fx') || 0), -(g('y') + (g('fy') || 0)), g('fz') || 0], F = Math.max(200, dot(fp.map((v, i) => v - eye[i]), fw));
    return { eye, fw, r, u, F, A: g('A'), D, fl: 2 * this.D0 / 1920 * (g('zoom') || 1) }; }
  viewProj(C, lx, ly, jx, jy) { const { r, u, fw, F, fl } = C, e = C.eye.map((v, i) => v + r[i] * lx + u[i] * ly), n = 60, f = 30000, fx = fl * this.H / this.W;
    const V = new Float64Array([r[0], u[0], -fw[0], 0, r[1], u[1], -fw[1], 0, r[2], u[2], -fw[2], 0, -dot(r, e), -dot(u, e), dot(fw, e), 1]);
    const Pm = new Float64Array([fx, 0, 0, 0, 0, fl, 0, 0, -fx * lx / F - jx * 2 / this.W, -fl * ly / F - jy * 2 / this.H, -(f + n) / (f - n), -1, 0, 0, -2 * f * n / (f - n), 0]); return { m: mul(Pm, V), e }; }
  /* the part of the page this camera sees (GL space), for the shadow maps */
  region(C) { const { eye, fw, r, u, fl } = C, a = this.W / this.H / fl, b = 1 / fl; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 1], [0, -1]]) { const d = fw.map((v, i) => v + r[i] * a * sx + u[i] * b * sy); let k = d[2] < -.02 ? -eye[2] / d[2] : 1e9; k = Math.min(k, 5200); const x = eye[0] + d[0] * k, y = eye[1] + d[1] * k; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const m = 60; return [x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m]; }

  /* the longest smear in the frame while the shutter is open, in output pixels at full size: fast frames need more renders */
  travel(t, dt) { const cs = [t, t + dt].map(q => this.camera(q)), sc = this.D0;
    const at = (c, x, y, z) => { const v = [x - c.eye[0], -y - c.eye[1], z - c.eye[2]], d = dot(v, c.fw); return d < 150 ? null : [dot(v, c.r) * sc / d, dot(v, c.u) * sc / d]; };
    let far = 0; const seen = (p, q, a = 1) => { if (!p || !q) return; if (Math.min(Math.abs(p[0]), Math.abs(q[0])) > 700 || Math.min(Math.abs(p[1]), Math.abs(q[1])) > 1120) return; far = Math.max(far, Math.hypot(p[0] - q[0], p[1] - q[1]) / a); };   // something half faded in shows up in fewer of the renders
    for (const p of this.items) { if (p.parent || !this.alive(p, t) || !this.alive(p, t + dt) || this.alpha(p, t + dt) < .04) continue; const al = clamp(this.alpha(p, t + dt), .28, 1), P = [t, t + dt].map(q => [ev(p.x, q) + ev(p.dx, q), ev(p.y, q) + ev(p.dy, q), ev(p.z, q)]), w = p.w / 2, h = p.h / 2;
      for (const [a, b] of [[0, 0], [-w, -h], [w, h]]) seen(at(cs[0], P[0][0] + a, P[0][1] + b, P[0][2]), at(cs[1], P[1][0] + a, P[1][1] + b, P[1][2]), al); }
    const m = this.mo && [this.mo(t), this.mo(t + dt)]; if (m && m[0] && m[1]) seen(at(cs[0], m[0].x, m[0].y, m[0].z), at(cs[1], m[1].x, m[1].y, m[1].z));
    return far; }
  render(t, { shutter = .5, fps = 60, grain = .012, seed = 0, most = 0 } = {}) {
    if (most) { const n = Math.min(most, Math.max(this.N0 || (this.N0 = this.N), Math.round(this.travel(t, shutter / fps) / 2.8))); if (n !== this.N) this.setSamples(n); }
    const gl = this.gl, N = this.N, tf = t + 1e-6; this.cur = t;
    for (const p of this.items) if (p.key && this.alive(p, tf)) { const k = p.key(tf); if (k !== p.k) { p.k = k; p.paint(tf); if (!p.tex) p.tex = this.tex(p.cv); else this.upload(p.tex, p.cv); } }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.acc.b); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    for (const s of this.S) { this.pass(t + (N < 3 ? 0 : s.t * shutter / fps), s);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.acc.b); gl.viewport(0, 0, this.W, this.H); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); this.full(this.P.add, this.scene.t, { uW: 1 / N }); gl.disable(gl.BLEND); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.out.b); this.full(this.P.out, this.acc.t, { uSeed: (seed * .6180339) % 1, uGrain: grain });
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.out.b); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null); gl.blitFramebuffer(0, 0, this.W, this.H, 0, 0, this.W, this.H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
  }
  read(buf) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.out.b); gl.readPixels(0, 0, this.W, this.H, gl.RGBA, gl.UNSIGNED_BYTE, buf); return buf; }
  full(P, tex, u) { const gl = this.gl; gl.useProgram(P.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(P.u.uT, 0); for (const k in u) gl.uniform1f(P.u[k], u[k]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }

  pass(t, s) {
    const gl = this.gl, C = this.camera(t), lx = s.lx * C.A, ly = s.ly * C.A, { m: VP, e: eye } = this.viewProj(C, lx, ly, s.jx, s.jy), reg = this.region(C);
    const LK = [-.300 + s.kx * .13, .520 + s.ky * .13], LD = [s.dx * .95, .12 + s.dy * .95];
    const list = [];
    for (const p of this.items) { if (!this.alive(p, t)) continue; const a = this.alpha(p, t); if (a <= .001) continue;
      const S = ev(p.s, t), m0 = trs(ev(p.x, t) + ev(p.dx, t) + p.ox, ev(p.y, t) + ev(p.dy, t) + p.oy, ev(p.z, t), ev(p.rx, t), ev(p.ry, t), ev(p.rz, t), S * ev(p.sx, t), S * ev(p.sy, t)), pm = this.mat(p.parent, t), m = pm ? mul(pm, m0) : m0;
      const c = [m[12] - eye[0], m[13] - eye[1], m[14] - eye[2]], d = dot(c, C.fw), rad = p.rad * Math.hypot(m[0], m[1], m[2]) + 60, x = dot(c, C.r), y = dot(c, C.u), kx = this.W / this.H / C.fl, ky = 1 / C.fl;
      const vis = d > -rad && d + rad > 60 && Math.abs(x) - rad < Math.max(0, d + rad) * kx * 1.08 && Math.abs(y) - rad < Math.max(0, d + rad) * ky * 1.08;
      const sx = m[12] + .3 * m[14] - reg[0], sy = m[13] - .52 * m[14] - reg[1], R2 = rad + m[14], sha = p.cast && sx > -R2 && sy > -R2 && sx < reg[2] + R2 && sy < reg[3] + R2;
      if (vis || sha) list.push({ p, m, a, d, vis, sha, zs: Math.hypot(m[8], m[9], m[10]) }); }
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.disable(gl.BLEND);
    // the two shadow maps: where each thing's shadow would land on the page, and how high the thing is
    const Q = this.P.shadow; gl.useProgram(Q.p); gl.activeTexture(gl.TEXTURE0); gl.uniform1i(Q.u.uT, 0); gl.uniform1i(Q.u.uPass, 1); gl.uniform4f(Q.u.uReg, ...reg); gl.uniform1f(Q.u.uThr, s.thr); gl.uniform1f(Q.u.uJ, .5);
    for (const [F, L] of [[this.shK, LK], [this.shD, LD]]) { gl.bindFramebuffer(gl.FRAMEBUFFER, F.b); gl.viewport(0, 0, F.n, F.n); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniform2f(Q.u.uSL, ...L);
      for (const o of list) if (o.sha) this.drawPlate(Q, o, o.p.th > 24 ? 3 : o.p.th > 11 ? 2 : 1, t); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.scene.b); gl.viewport(0, 0, this.W, this.H); const pc = [1, 3, 5].map(i => parseInt(this.paper.slice(i, i + 2), 16) / 255); gl.clearColor(...pc, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const mo = this.mo ? this.mo(t, C) : null, spread = 2 * C.A / C.F * C.fl * this.H / 2 / Math.sqrt(this.N) * .95;
    const common = P => { gl.useProgram(P.p); gl.uniform1i(P.u.uSK, 1); gl.uniform1i(P.u.uSD, 2); gl.uniform1i(P.u.uT, 0); gl.uniform4f(P.u.uReg, ...reg); gl.uniform2f(P.u.uLK, ...LK); gl.uniform2f(P.u.uLD, ...LD); gl.uniform3f(P.u.uEye, ...eye); gl.uniform1f(P.u.uFocus, C.F); gl.uniform2f(P.u.uTj, s.dx, s.dy); gl.uniform1f(P.u.uSpread, spread); gl.uniformMatrix4fv(P.u.uVP, false, new Float32Array(VP)); gl.uniform1f(P.u.uThr, s.thr);
      gl.uniform4f(P.u.uMo, ...(mo ? [mo.x, -mo.y, mo.z, mo.r] : [0, 0, 0, 0])); gl.uniform1f(P.u.uMoSh, mo ? mo.sh : 0); };
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.shK.t); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.shD.t); gl.activeTexture(gl.TEXTURE0);
    const PL = this.P.plate; common(PL); gl.uniform1i(PL.u.uPass, 0); gl.uniform1f(PL.u.uJ, s.j);
    list.filter(o => o.vis).sort((a, b) => a.d - b.d).forEach(o => { const p = o.p; gl.uniform1f(PL.u.uGloss, ev(p.gloss, t)); gl.uniform1f(PL.u.uFlat, p.flat); const ti = p.tint ? ev(p.tint, t) : null; gl.uniform4f(PL.u.uTint, ...(ti || [0, 0, 0, 0]));
      this.drawPlate(PL, o, 1, t); });
    const WL = this.P.wall; gl.useProgram(WL.p); gl.uniformMatrix4fv(WL.u.uVP, false, new Float32Array(VP)); gl.uniform1f(WL.u.uThr, s.thr); gl.uniform3f(WL.u.uEye, ...eye);
    for (const o of list) if (o.vis && o.p.wall) { const p = o.p, ti = p.tint ? ev(p.tint, t) : null, c = p.clip ? ev(p.clip, t) : null; gl.bindVertexArray(p.wall.va); gl.uniformMatrix4fv(WL.u.uM, false, new Float32Array(o.m)); gl.uniform1f(WL.u.uTh, p.th - .15); gl.uniform1f(WL.u.uA, o.a); gl.uniform3f(WL.u.uSide, ...p.sideC); gl.uniform4f(WL.u.uTint, ...(ti || [0, 0, 0, 0])); gl.uniform4f(WL.u.uClip, ...(c || [-1e5, -1e5, 1e5, 1e5])); gl.drawArrays(gl.TRIANGLES, 0, p.wall.n); }
    gl.bindVertexArray(this.va);
    if (mo) this.drawMo(mo, C, common);
    const PG = this.P.page; common(PG); gl.bindTexture(gl.TEXTURE_2D, this.tooth); gl.uniform3f(PG.u.uPaper, ...pc); gl.uniform4f(PG.u.uRect, C.eye[0] - 14000, C.eye[1] - 14000, 28000, 28000); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  drawPlate(P, o, L, t) { const gl = this.gl, p = o.p; gl.bindTexture(gl.TEXTURE_2D, p.tex); gl.uniformMatrix4fv(P.u.uM, false, new Float32Array(o.m)); gl.uniform4f(P.u.uRect, ...p.rect); gl.uniform1f(P.u.uTh, p.th); gl.uniform1f(P.u.uL, L); gl.uniform1f(P.u.uA, o.a);
    const c = p.clip ? ev(p.clip, t) : null; gl.uniform4f(P.u.uClip, ...(c || [-1e5, -1e5, 1e5, 1e5])); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, L); }
  /* Mo: x, y, z, r in the world; gx, gy where he looks (relative to the page's front), blink 0..1, happy 0..1, sq squash */
  drawMo(mo, C, common) { const gl = this.gl, P = this.P.mo; common(P); gl.bindTexture(gl.TEXTURE_2D, this.moTex);
    const c = [mo.x - C.eye[0], -mo.y - C.eye[1], mo.z - C.eye[2]], fw = norm(c), sp = (mo.spin || 0) * R, up = [Math.sin(sp), Math.cos(sp), 0]; let r = norm(cross(fw, up)), u = cross(r, fw);
    gl.uniform3f(P.u.uR, ...r); gl.uniform3f(P.u.uU, ...u); gl.uniform3f(P.u.uFw, ...fw); gl.uniform2f(P.u.uSq, mo.sx || 1, mo.sy || 1); gl.uniform1f(P.u.uPx, 1050 / Math.max(8, 2 * mo.r * this.D0 / Math.hypot(...c)));
    // he faces out of the page, so walking the camera around him slides his eyes across the ball
    const f = [0, 0, 1], az = Math.atan2(dot(f, r), -dot(f, fw)) / R, el = Math.asin(clamp(dot(f, u), -1, 1)) / R; const gx = clamp(mo.gx + az / 38.6 * .8, -1.5, 1.5), gy = clamp(mo.gy - el / 30 * .8, -1.5, 1.5);
    const phi = gx * 38.6, eyes = [phi - 14.9, phi + 14.9].map((deg, i) => { const th = deg * R; return { x: 525.8 + 500 * Math.sin(th), y: 525.7 + (i === 0 ? 38 + 8 * gx : 30 - 14 * gx) + gy * 62, w: 100 * (.25 + .75 * Math.cos(th)) - 4, h: 160 * (.88 + .12 * Math.cos(th)) - 4, r: 2 + 5 * Math.sin(th) }; });
    eyes.forEach((e, i) => { gl.uniform4f(P.u['uE' + i], e.x, e.y, e.w / 2, e.h / 2); gl.uniform3f(P.u['uEr' + i], e.r * R, 1 - .94 * Math.max(mo.blink || 0, mo.happy || 0), mo.happy || 0); });
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
}
