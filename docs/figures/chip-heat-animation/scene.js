// Heat inside a stacked chip: a deterministic three.js film driven by solver fields in data/.
// window.renderAt(seconds) draws the exact frame for that time. Opened normally it plays, with a timeline bar.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Hud, COL } from './hud.js';

const query = new URLSearchParams(location.search);
const RENDER = query.has('render');
const DURATION = 134, FPS = 30;
const S = 2.0, LZ = 0.55; // world units per mm, chip height in mm

// Chapters and the timeline in seconds.
const CHAPTERS = [
  { n: 1, name: 'The chip', t: 0 },
  { n: 2, name: 'Heat turns on', t: 18 },
  { n: 3, name: 'Inside', t: 34 },
  { n: 4, name: 'Cooling', t: 47 },
  { n: 5, name: 'W0 vs W1', t: 78 },
  { n: 6, name: 'New layout', t: 90 },
  { n: 7, name: 'What the PINN learns', t: 102 },
  { n: 0, name: 'End', t: 126.6 },
];
const TL = {
  explode: [6.0, 8.6, 14.6, 17.0],
  heatOn: 18.0, heatT0: 19.0, heatT1: 31.0,
  cut: [34.6, 35.4, 44.4, 45.6], cutSweep: [35.4, 39.8], cutSettle: [40.0, 41.6],
  scale: [46.4, 48.4],
  sweep0: 49.0, sweep1: 76.0,
  pair: [78.2, 80.4, 87.4, 89.4],
  layOut: [90.8, 94.6], layBack: [97.6, 101.2],
  w1Away: [101.4, 102.9, 125.0, 126.6],
  pinn: [102.0, 103.6, 123.6, 125.0],
  train: [110.0, 121.5],
  fade: [131.0, 133.8],
};
const SCALE_EARLY = 13.5; // K, colour scale for chapters 1 to 3 (shown by the colour bar ticks)

// ------------------------------------------------------------------ small math
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smoother = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const ease = (t) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(t));
const ramp = (t, a, b) => smoother((t - a) / (b - a));
const pulse = (t, a, b, c, d) => ramp(t, a, b) * (1 - ramp(t, c, d));
const hash1 = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const srgbToLin = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));

// ------------------------------------------------------------------ data
const statusEl = document.getElementById('status');
const halfToFloat = (() => {
  if (typeof Float16Array !== 'undefined') return (buf) => new Float32Array(new Float16Array(buf));
  const table = new Float32Array(65536);
  for (let h = 0; h < 65536; h++) {
    const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, f = h & 1023;
    table[h] = e === 0 ? s * 2 ** -14 * (f / 1024) : e === 31 ? (f ? NaN : s * Infinity) : s * 2 ** (e - 15) * (1 + f / 1024);
  }
  return (buf) => { const u = new Uint16Array(buf), o = new Float32Array(u.length); for (let i = 0; i < u.length; i++) o[i] = table[u[i]]; return o; };
})();
// Start every data download at once and count them on the loading line.
const BINS = ['w1_sweep_vol', 'w1_sweep_face', 'w1_sweep_paths', 'w1_sweep_pathmeta', 'w1_transient_vol', 'w1_transient_face',
  'w1_layout_vol', 'w1_layout_face', 'w1_layout_paths', 'w1_layout_pathmeta', 'w0_paths', 'w0_pathmeta'].map((n) => n + '.bin');
let nDone = 0;
const PENDING = Object.fromEntries(BINS.map((name) => [name, fetch('data/' + name).then((r) => {
  if (!r.ok) throw new Error('missing data/' + name);
  return r.arrayBuffer();
}).then((b) => { statusEl.textContent = `loading ${++nDone} / ${BINS.length}`; return b; })]));
const get = (name) => PENDING[name];

const M = await (await fetch('data/manifest.json')).json();
const LUT = await (await fetch('data/inferno.json')).json();
const [VX, VY, VZ] = M.vol_dims, NV = VX * VY * VZ;
const [FX, FY] = M.face_dims, NF = FX * FY;
const NP = M.n_paths, NPT = M.n_pts;
const SEQ = {
  sweep: { vol: halfToFloat(await get('w1_sweep_vol.bin')), face: halfToFloat(await get('w1_sweep_face.bin')),
           paths: halfToFloat(await get('w1_sweep_paths.bin')), meta: new Float32Array(await get('w1_sweep_pathmeta.bin')) },
  transient: { vol: halfToFloat(await get('w1_transient_vol.bin')), face: halfToFloat(await get('w1_transient_face.bin')) },
  layout: { vol: halfToFloat(await get('w1_layout_vol.bin')), face: halfToFloat(await get('w1_layout_face.bin')),
            paths: halfToFloat(await get('w1_layout_paths.bin')), meta: new Float32Array(await get('w1_layout_pathmeta.bin')) },
};
for (const s of Object.values(SEQ)) s.n = s.vol.length / NV;
const W0P = halfToFloat(await get('w0_paths.bin')), W0META = new Float32Array(await get('w0_pathmeta.bin'));
const DEMO = await (await fetch('data/pinn_demo.json')).json();
statusEl.remove();

const P_TOTAL = M.corners[Object.keys(M.corners)[0]].power_in_w;
const SCALE1 = M.rise_scale_k; // one fixed colour scale for every W1 frame
const CENTRE = M.corners[Object.keys(M.corners)[4]];
const HOT = CENTRE.hot_xyz_mm;
const ISO1 = 10.6; // K, the fixed hot-zone level
const HMIN = M.h_box[0], HMAX = M.h_box[1];
const hNorm = (h) => (h - HMIN) / (HMAX - HMIN);
const FACE_REF = P_TOTAL / 1e-6; // W/m2 if all heat left through one face

// W0 profile at the centre h, resampled to cell centres.
const w0Key = Object.keys(M.w0.profiles)[4];
const W0PROF = M.w0.profiles[w0Key], W0Z = M.w0.z_mm;
const W0_NZ = 110;
const W0MAX = Math.max(...W0PROF);
const SCALE0 = W0MAX * SCALE1 / CENTRE.max_rise_k; // W0's own scale, its peak drawn like W1's centre peak
const ISO0 = ISO1 * W0MAX / CENTRE.max_rise_k;

// ------------------------------------------------------------------ renderer and post
const canvas = document.getElementById('gl');
const overlay = document.getElementById('overlay');
const octx = overlay.getContext('2d');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(RENDER ? 1 : Math.min(devicePixelRatio, 1.5));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;
renderer.setClearColor(0x05070d, 1);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 16 / 9, 0.05, 200);

const rt = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(16, 16), 0.5, 0.45, 0.78);
composer.addPass(bloom);
composer.addPass(new OutputPass());
const finish = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uFade: { value: 1 }, uRes: { value: new THREE.Vector2(16, 9) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uFade; uniform vec2 uRes; varying vec2 vUv;
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      vec2 d = vUv - 0.5; d.x *= uRes.x / uRes.y;
      float r = length(d);
      c *= mix(0.42, 1.0, smoothstep(1.0, 0.18, r));
      c += vec3(0.010, 0.014, 0.024) * smoothstep(0.9, 0.0, r);
      float n = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
      c += (n - 0.5) / 255.0;
      gl_FragColor = vec4(max(c, 0.0) * uFade, 1.0);
    }`,
});
composer.addPass(finish);

function resize() {
  const w = RENDER ? Number(query.get('w') || 1920) : innerWidth;
  const h = RENDER ? Number(query.get('h') || 1080) : innerHeight;
  renderer.setSize(w, h, false);
  composer.setSize(w, h);
  bloom.resolution.set(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  const pr = renderer.getPixelRatio();
  overlay.width = Math.round(w * pr);
  overlay.height = Math.round(h * pr);
  finish.uniforms.uRes.value.set(w, h);
  canvas.style.width = overlay.style.width = w + 'px';
  canvas.style.height = overlay.style.height = h + 'px';
}
resize();
if (!RENDER) addEventListener('resize', resize);

// ------------------------------------------------------------------ textures
const lutData = new Float32Array(256 * 4);
LUT.forEach(([r, g, b], i) => lutData.set([srgbToLin(r / 255), srgbToLin(g / 255), srgbToLin(b / 255), 1], i * 4));
const lutTex = new THREE.DataTexture(lutData, 256, 1, THREE.RGBAFormat, THREE.FloatType);
lutTex.minFilter = lutTex.magFilter = THREE.LinearFilter;
lutTex.needsUpdate = true;
const lutCss = (s) => { const [r, g, b] = LUT[Math.round(clamp(s) * 255)]; return [r, g, b]; };

function vol3D(data, w, h, d) {
  const t = new THREE.Data3DTexture(data, w, h, d);
  t.format = THREE.RedFormat; t.type = THREE.FloatType;
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping;
  t.unpackAlignment = 1; t.needsUpdate = true;
  return t;
}
function tex2D(data, w, h, fmt = THREE.RedFormat, filter = THREE.LinearFilter) {
  const t = new THREE.DataTexture(data, w, h, fmt, THREE.FloatType);
  t.minFilter = t.magFilter = filter; t.needsUpdate = true;
  return t;
}

// ------------------------------------------------------------------ shared GLSL
const GL_COMMON = `
  const float S = 2.0; const float LZ = 0.55;
  vec3 toChip(vec3 p) { return vec3(p.x / S + 0.5, 0.5 - p.z / S, p.y / S + 0.5 * LZ); }
  vec3 fromChip(vec3 c) { return vec3((c.x - 0.5) * S, (c.z - 0.5 * LZ) * S, (0.5 - c.y) * S); }
`;
const additive = { transparent: true, depthWrite: false, blending: THREE.CustomBlending,
  blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation };

// ------------------------------------------------------------------ volume (ray-marched temperature rise)
function makeVolume(tex, scale, iso, cut) {
  const u = {
    uVol: { value: tex }, uLut: { value: lutTex }, uHalf: { value: new THREE.Vector3(1, LZ, 1) },
    uScale: { value: scale }, uGain: { value: 2.6 }, uDensity: { value: 2.0 }, uPow: { value: 1.6 },
    uIntensity: { value: 0 }, uIso: { value: iso }, uIsoAlpha: { value: 0 }, uIsoColor: { value: new THREE.Color(1.0, 0.62, 0.32) },
    uCut: cut.plane, uCutOn: cut.on, uSliceAlpha: { value: 0.94 }, uLineStep: { value: scale / 26 }, uSteps: { value: 200 },
    uMV: { value: new THREE.Matrix4() }, uP: { value: new THREE.Matrix4() }, uFaceShell: { value: 0.45 },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, side: THREE.BackSide, transparent: true, depthWrite: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `
      varying vec3 vPos; varying vec3 vOrigin;
      void main() {
        vPos = position;
        vOrigin = (inverse(modelMatrix) * vec4(cameraPosition, 1.0)).xyz;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      precision highp float; precision highp sampler3D;
      ${GL_COMMON}
      uniform sampler3D uVol; uniform sampler2D uLut; uniform vec3 uHalf;
      uniform float uScale, uGain, uDensity, uPow, uIntensity, uIso, uIsoAlpha, uCutOn, uSliceAlpha, uLineStep, uSteps;
      uniform vec3 uIsoColor; uniform vec4 uCut; uniform mat4 uMV, uP; uniform float uFaceShell;
      varying vec3 vPos; varying vec3 vOrigin;
      float field(vec3 c) { return textureLod(uVol, vec3(c.x, c.y, c.z / LZ), 0.0).r; }
      vec3 lut(float s) { return textureLod(uLut, vec2(clamp(s, 0.0, 1.0) * (255.0 / 256.0) + 0.5 / 256.0, 0.5), 0.0).rgb; }
      vec2 boxHit(vec3 o, vec3 d) {
        vec3 inv = 1.0 / d; vec3 a = (-uHalf - o) * inv, b = (uHalf - o) * inv;
        vec3 lo = min(a, b), hi = max(a, b);
        return vec2(max(max(lo.x, lo.y), lo.z), min(min(hi.x, hi.y), hi.z));
      }
      vec3 boxNormal(vec3 p) {
        vec3 q = abs(p) / uHalf;
        if (q.x > q.y && q.x > q.z) return vec3(sign(p.x), 0.0, 0.0);
        if (q.y > q.z) return vec3(0.0, sign(p.y), 0.0);
        return vec3(0.0, 0.0, sign(p.z));
      }
      vec3 gradLocal(vec3 c) {
        float e = 0.012;
        float gx = field(c + vec3(e, 0, 0)) - field(c - vec3(e, 0, 0));
        float gy = field(c + vec3(0, e, 0)) - field(c - vec3(0, e, 0));
        float gz = field(c + vec3(0, 0, e)) - field(c - vec3(0, 0, e));
        return vec3(gx, gz, -gy);
      }
      vec4 shell(vec3 n, vec3 rd) {
        float ndv = abs(dot(n, rd));
        float fres = pow(1.0 - ndv, 2.6);
        vec3 L = normalize(vec3(0.45, 0.9, 0.3));
        float spec = pow(max(dot(reflect(rd, n), L), 0.0), 36.0);
        vec3 c = uIsoColor * (0.30 + 1.3 * fres) + vec3(1.0, 0.9, 0.8) * spec * 0.9;
        return vec4(c, uIsoAlpha * (0.08 + 0.50 * fres));
      }
      float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main() {
        vec3 ro = vOrigin; vec3 rd = normalize(vPos - vOrigin);
        // Section values first, in uniform control flow, so screen derivatives are defined.
        float g0 = dot(uCut.xyz, toChip(ro)) - uCut.w;
        float g1 = dot(uCut.xyz, toChip(ro + rd)) - uCut.w - g0;
        float tp = -g0 / (abs(g1) > 1e-7 ? g1 : 1e-7);
        vec3 cs = clamp(toChip(ro + rd * tp), vec3(0.0), vec3(1.0, 1.0, LZ));
        float vs = field(cs);
        float lineQ = vs / uLineStep;
        float lineW = fwidth(lineQ);
        float isoW = fwidth(vs);

        vec2 tb = boxHit(ro, rd);
        tb.x = max(tb.x, 0.0);
        bool secStart = false, secEnd = false;
        if (uCutOn > 0.5) {
          if (abs(g1) < 1e-7) { if (g0 > 0.0) discard; }
          else if (g1 > 0.0) { if (tp < tb.y) { tb.y = tp; secEnd = true; } }
          else if (tp > tb.x) { tb.x = tp; secStart = true; }
        }
        if (tb.x >= tb.y) discard;

        float ss = clamp(vs / uScale, 0.0, 1.0);
        vec3 secCol = lut(ss) * (0.30 + 0.95 * ss);
        float dl = abs(fract(lineQ + 0.5) - 0.5);
        secCol *= 1.0 - 0.62 * (1.0 - smoothstep(0.0, 1.2 * lineW + 1e-5, dl));
        float isoLine = (1.0 - smoothstep(0.0, 1.5 * isoW + 1e-5, abs(vs - uIso))) * uIsoAlpha;
        secCol = mix(secCol, uIsoColor * 2.5, isoLine);

        vec3 acc = vec3(0.0); float A = 0.0;
        if (secStart) { acc = secCol * uSliceAlpha; A = uSliceAlpha; }
        float len = tb.y - tb.x;
        float base = 2.0 * length(uHalf) / uSteps;
        int n = int(ceil(len / base));
        float dt = len / float(n);
        float dmm = dt / S;
        float t = tb.x + dt * hash(gl_FragCoord.xy);
        float prev = field(toChip(ro + rd * tb.x));
        if (uIsoAlpha > 0.0 && !secStart && prev > uIso) {
          vec4 sh = shell(boxNormal(ro + rd * tb.x), rd); sh.a *= uFaceShell;
          acc += (1.0 - A) * sh.rgb * sh.a; A += (1.0 - A) * sh.a;
        }
        float tPrev = tb.x;
        for (int i = 0; i < 400; i++) {
          if (i >= n) break;
          vec3 c = toChip(ro + rd * t);
          float v = field(c);
          if (uIsoAlpha > 0.0 && (prev - uIso) * (v - uIso) < 0.0) {
            float ta = tPrev, tz = t;
            for (int k = 0; k < 4; k++) {
              float tm = 0.5 * (ta + tz);
              if ((prev - uIso) * (field(toChip(ro + rd * tm)) - uIso) < 0.0) tz = tm; else ta = tm;
            }
            vec3 nrm = -normalize(gradLocal(toChip(ro + rd * 0.5 * (ta + tz))) + vec3(1e-9));
            vec4 sh = shell(nrm, rd);
            acc += (1.0 - A) * sh.rgb * sh.a; A += (1.0 - A) * sh.a;
          }
          float s = clamp(v / uScale, 0.0, 1.0);
          float e = pow(s, uPow);
          acc += (1.0 - A) * lut(s) * (uGain * e * dmm);
          A += (1.0 - A) * (1.0 - exp(-uDensity * e * dmm));
          prev = v; tPrev = t; t += dt;
          if (A > 0.985) break;
        }
        if (uIsoAlpha > 0.0 && !secEnd && prev > uIso) {
          vec4 sh = shell(boxNormal(ro + rd * tb.y), rd); sh.a *= uFaceShell;
          acc += (1.0 - A) * sh.rgb * sh.a; A += (1.0 - A) * sh.a;
        }
        if (secEnd) { acc += (1.0 - A) * secCol * uSliceAlpha; A += (1.0 - A) * uSliceAlpha; }
        gl_FragColor = vec4(acc, A) * uIntensity;
        // Only the section writes depth, so sources and streaks behind it are hidden; elsewhere depth stays far.
        vec4 clip = uP * uMV * vec4(ro + rd * tb.x, 1.0);
        gl_FragDepth = (secStart && uSliceAlpha * uIntensity > 0.5) ? 0.5 * clip.z / clip.w + 0.5 : 1.0;
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(2, 2 * LZ, 2), mat);
  mesh.renderOrder = 10;
  mesh.onBeforeRender = (_r, _s, cam) => { u.uMV.value.multiplyMatrices(cam.matrixWorldInverse, mesh.matrixWorld); u.uP.value.copy(cam.projectionMatrix); };
  return { mesh, u };
}

// ------------------------------------------------------------------ glass and metal slabs, edge lines
function makeSlab(z0, z1, metal) {
  const u = {
    uTint: { value: metal ? new THREE.Color(0.42, 0.50, 0.66) : new THREE.Color(0.55, 0.75, 1.0) },
    uOpacity: { value: 0 }, uMetal: { value: metal ? 1 : 0 }, uTopMul: { value: 1 }, uBotMul: { value: 1 },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, side: THREE.DoubleSide, transparent: true, depthWrite: false,
    blending: metal ? THREE.NormalBlending : THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    vertexShader: `
      varying vec3 vN; varying vec3 vV; varying vec3 vObjN; varying vec3 vObjP;
      void main() {
        vObjN = normal; vObjP = position;
        vN = normalize(normalMatrix * normal);
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vV = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform vec3 uTint; uniform float uOpacity, uMetal, uTopMul, uBotMul;
      varying vec3 vN; varying vec3 vV; varying vec3 vObjN; varying vec3 vObjP;
      void main() {
        vec3 n = normalize(vN); vec3 v = normalize(vV);
        float ndv = abs(dot(n, v));
        float fres = pow(1.0 - ndv, 3.0);
        float mul = vObjN.y > 0.5 ? uTopMul : (vObjN.y < -0.5 ? uBotMul : 1.0);
        vec3 L = normalize(vec3(-0.35, 0.75, 0.55));
        float spec = pow(max(dot(reflect(-L, n * sign(dot(n, v))), v), 0.0), 28.0);
        if (uMetal > 0.5) {
          float streak = 0.5 + 0.5 * sin(vObjP.x * 90.0 + sin(vObjP.z * 7.0) * 2.0);
          vec3 c = uTint * (0.10 + 0.012 * streak + 0.30 * fres) + vec3(0.85, 0.92, 1.0) * spec * 0.7;
          float a = (0.42 + 0.30 * fres + 0.3 * spec) * uOpacity * mul;
          gl_FragColor = vec4(c, clamp(a, 0.0, 1.0));
        } else {
          vec3 c = uTint * (0.006 + 0.11 * fres) + vec3(0.8, 0.9, 1.0) * spec * 0.10;
          gl_FragColor = vec4(c * uOpacity * mul, 1.0);
        }
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(2, (z1 - z0) * S, 2), mat);
  mesh.position.y = ((z0 + z1) / 2 - LZ / 2) * S;
  mesh.renderOrder = 20;
  return { mesh, u, base: mesh.position.y };
}

function lineMat(color, opacity = 1, cut = null) {
  const u = { uColor: { value: new THREE.Color(color) }, uOpacity: { value: opacity },
    uCut: cut ? cut.plane : { value: new THREE.Vector4(1, 0, 0, 9) }, uCutOn: cut ? cut.on : { value: 0 },
    uGroupInv: { value: new THREE.Matrix4() } };
  const m = new THREE.ShaderMaterial({
    uniforms: u, ...additive,
    vertexShader: `
      ${GL_COMMON}
      uniform mat4 uGroupInv; varying vec3 vChip;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vChip = toChip((uGroupInv * wp).xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      uniform vec3 uColor; uniform float uOpacity; uniform vec4 uCut; uniform float uCutOn; varying vec3 vChip;
      void main() {
        if (uCutOn > 0.5 && dot(uCut.xyz, vChip) - uCut.w > 0.0) discard;
        gl_FragColor = vec4(uColor * uOpacity, 1.0);
      }`,
  });
  return m;
}
function edges(geom, mat) {
  const l = new THREE.LineSegments(new THREE.EdgesGeometry(geom), mat);
  l.renderOrder = 50;
  return l;
}

// ------------------------------------------------------------------ heat sources (glowing blocks)
function makeComponent(box, q, cut, group) {
  const level = q >= 9e8 ? 1 : q >= 4e8 ? 0.5 : 0.0;
  const u = {
    uColor: { value: new THREE.Color().setRGB(1.0, lerp(0.22, 0.55, level), lerp(0.04, 0.16, level)) },
    uGlow: { value: 0 }, uLevel: { value: level }, uCut: cut.plane, uCutOn: cut.on, uGroupInv: group.inv,
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, ...additive, side: THREE.DoubleSide,
    vertexShader: `
      ${GL_COMMON}
      uniform mat4 uGroupInv;
      varying vec3 vN; varying vec3 vV; varying vec3 vChip; varying vec3 vObj;
      void main() {
        vObj = position;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vChip = toChip((uGroupInv * wp).xyz);
        vN = normalize(normalMatrix * normal);
        vec4 mv = viewMatrix * wp; vV = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform vec3 uColor; uniform float uGlow, uLevel, uCutOn; uniform vec4 uCut;
      varying vec3 vN; varying vec3 vV; varying vec3 vChip; varying vec3 vObj;
      void main() {
        if (uCutOn > 0.5 && dot(uCut.xyz, vChip) - uCut.w > 0.0) discard;
        float fres = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.0);
        vec3 a = abs(vObj) * 2.0;
        float edge = smoothstep(0.86, 1.0, max(max(min(a.x, a.y), min(a.y, a.z)), min(a.x, a.z)));
        float k = (0.10 + 0.30 * fres + 0.55 * edge) * (0.45 + 0.75 * uLevel);
        gl_FragColor = vec4(uColor * k * uGlow, 1.0);
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), mat);
  mesh.renderOrder = 30;
  const line = edges(new THREE.BoxGeometry(1, 1, 1), lineMat(u.uColor.value.clone(), 0, cut));
  line.material.uniforms.uGroupInv = group.inv;
  mesh.add(line);
  const comp = { mesh, u, line, level };
  comp.place = (b, lift = 0, inset = 0) => {
    const [x0, x1, y0, y1, z0, z1] = b;
    const e = inset * 0.004;
    mesh.scale.set((x1 - x0) * S - e, (z1 - z0) * S - e, (y1 - y0) * S - e);
    mesh.position.set(((x0 + x1) / 2 - 0.5) * S, ((z0 + z1) / 2 - LZ / 2) * S + lift, (0.5 - (y0 + y1) / 2) * S);
  };
  comp.place(box);
  return comp;
}

// ------------------------------------------------------------------ flux particles: glowing heads with thin line trails
function makeParticles(np, npt, K, Mtrail, cut) {
  const data = new Float32Array((npt + 1) * np * 4);
  const tex = tex2D(data, npt + 1, np, THREE.RGBAFormat, THREE.NearestFilter);
  const u = {
    uPaths: { value: tex }, uNPts: { value: npt }, uK: { value: K }, uM: { value: Mtrail }, uTrail: { value: 0.55 },
    uAlpha: { value: 0 }, uSize: { value: 26 }, uCut: cut.plane, uCutOn: cut.on,
  };
  const vertex = (line) => `
    ${GL_COMMON}
    uniform sampler2D uPaths; uniform float uNPts, uK, uM, uTrail, uAlpha, uSize, uCutOn; uniform vec4 uCut;
    attribute vec3 aIdx;
    varying float vA; varying vec3 vCol;
    void main() {
      int path = int(aIdx.x + 0.5); int np = int(uNPts + 0.5);
      vec4 meta = texelFetch(uPaths, ivec2(np, path), 0);
      float T = max(meta.z, 1e-3);
      float tr = aIdx.z / uM;
      float u = fract(meta.x + aIdx.y / uK) - tr * uTrail / T;
      float live = (u < 0.0 || meta.y <= 0.001 || uAlpha <= 0.0) ? 0.0 : 1.0;
      u = max(u, 0.0);
      float f = u * float(np - 1); int i0 = int(floor(f)); int i1 = min(i0 + 1, np - 1);
      vec4 pt = mix(texelFetch(uPaths, ivec2(i0, path), 0), texelFetch(uPaths, ivec2(i1, path), 0), f - float(i0));
      vec3 c = pt.xyz;
      float keep = (uCutOn > 0.5 && dot(uCut.xyz, c) - uCut.w > 0.0) ? 0.0 : 1.0;
      vec4 mv = modelViewMatrix * vec4(fromChip(c), 1.0);
      gl_Position = projectionMatrix * mv;
      float qb = clamp((pt.w - 2.7) / 2.0, 0.0, 1.0);
      float ends = smoothstep(0.0, 0.04, u) * (1.0 - smoothstep(0.90, 1.0, u));
      float fade = ${line ? 'pow(1.0 - tr, 1.4) * 0.55' : '1.0'};
      vA = live * uAlpha * meta.y * keep * ends * fade * (0.30 + 0.70 * qb);
      vec3 warm = mix(vec3(1.0, 0.32, 0.06), vec3(1.0, 0.70, 0.32), qb);
      vCol = mix(warm, vec3(0.25, 0.75, 1.0), smoothstep(0.55, 1.0, u));
      ${line ? '' : 'gl_PointSize = live > 0.0 ? uSize / -mv.z : 0.0;'}
    }`;
  const fragHead = `
    varying float vA; varying vec3 vCol;
    void main() {
      vec2 d = gl_PointCoord - 0.5; float g = exp(-dot(d, d) * 16.0);
      if (vA * g < 0.002) discard;
      gl_FragColor = vec4(vCol * vA * g * 1.3, 1.0);
    }`;
  const fragLine = `varying float vA; varying vec3 vCol; void main() { gl_FragColor = vec4(vCol * vA, 1.0); }`;
  // Heads: one vertex per particle.
  const heads = new Float32Array(np * K * 3);
  let o = 0;
  for (let p = 0; p < np; p++) for (let k = 0; k < K; k++) { heads[o++] = p; heads[o++] = k; heads[o++] = 0; }
  // Trails: segment pairs (m, m + 1) behind each head.
  const trails = new Float32Array(np * K * Mtrail * 2 * 3);
  o = 0;
  for (let p = 0; p < np; p++) for (let k = 0; k < K; k++) for (let m = 0; m < Mtrail; m++) {
    trails[o++] = p; trails[o++] = k; trails[o++] = m; trails[o++] = p; trails[o++] = k; trails[o++] = m + 1;
  }
  const geom = (idx) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(idx.length), 3));
    g.setAttribute('aIdx', new THREE.BufferAttribute(idx, 3));
    return g;
  };
  const headPts = new THREE.Points(geom(heads), new THREE.ShaderMaterial({ uniforms: u, ...additive, vertexShader: vertex(false), fragmentShader: fragHead }));
  const trailLines = new THREE.LineSegments(geom(trails), new THREE.ShaderMaterial({ uniforms: u, ...additive, vertexShader: vertex(true), fragmentShader: fragLine }));
  const pts = new THREE.Group();
  for (const obj of [trailLines, headPts]) { obj.frustumCulled = false; obj.renderOrder = 40; pts.add(obj); }
  return { pts, u, data, tex };
}

// ------------------------------------------------------------------ cooling plates and outgoing motes
function makePlate(sign, faceTex) {
  const u = {
    uFace: { value: faceTex }, uMean: { value: 1 }, uStrength: { value: 0 }, uHeat: { value: 0 }, uClock: { value: 0 },
    uContrast: { value: 6.0 }, uOpacity: { value: 0 },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, ...additive, side: THREE.DoubleSide,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform sampler2D uFace; uniform float uMean, uStrength, uHeat, uClock, uContrast, uOpacity;
      varying vec2 vUv;
      void main() {
        float f = texture2D(uFace, vUv).r;
        float rel = clamp((f - uMean) / max(uMean, 1e-6), -0.4, 0.4);
        float local = clamp(1.0 + uContrast * rel, 0.15, 2.2);
        vec2 d = vUv - 0.5; float r = length(d);
        float wave = 0.5 + 0.5 * sin(38.0 * r - uClock * 6.2831);
        vec2 g = abs(fract(vUv * vec2(28.0, 1.0)) - 0.5);
        float chan = smoothstep(0.40, 0.5, g.x);
        float edge = smoothstep(0.43, 0.5, max(abs(d.x), abs(d.y)));
        vec3 col = mix(vec3(0.02, 0.12, 0.60), vec3(0.15, 0.75, 1.0), 0.3 + 0.7 * uStrength);
        float ring = smoothstep(0.93, 1.0, wave);
        float b = uHeat * local * (0.045 + 0.05 * ring) + chan * 0.03 * (0.3 + uStrength) + edge * 0.28 * (0.35 + uStrength);
        gl_FragColor = vec4(col * b * uOpacity, 1.0);
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  mesh.rotation.x = -Math.PI / 2;
  mesh.renderOrder = 22;
  return { mesh, u, sign };
}

function makeMotes(sign, faceTex, n = 420) {
  const seed = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { seed[3 * i] = hash1(i * 3 + 1 + sign); seed[3 * i + 1] = hash1(i * 3 + 2 + 5 * sign); seed[3 * i + 2] = hash1(i * 3 + 3 + 9 * sign); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('aSeed', new THREE.BufferAttribute(seed, 3));
  const u = { uFace: { value: faceTex }, uMean: { value: 1 }, uContrast: { value: 6 }, uClock: { value: 0 }, uHeat: { value: 0 },
    uSign: { value: sign }, uOpacity: { value: 0 }, uSize: { value: 22 }, uStrength: { value: 0 } };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, ...additive,
    vertexShader: `
      ${GL_COMMON}
      uniform sampler2D uFace; uniform float uMean, uContrast, uClock, uHeat, uSign, uOpacity, uSize, uStrength;
      attribute vec3 aSeed; varying float vA;
      void main() {
        float ph = fract(aSeed.z + uClock * (0.7 + 0.6 * fract(aSeed.x * 7.13 + aSeed.y * 3.7)));
        float dist = 0.03 + ph * 0.17;
        vec2 xy = aSeed.xy + 0.015 * vec2(sin(ph * 6.0 + aSeed.z * 30.0), cos(ph * 5.0 + aSeed.x * 20.0));
        float z = uSign > 0.0 ? LZ + dist : -dist;
        vec4 mv = modelViewMatrix * vec4(fromChip(vec3(xy, z)), 1.0);
        gl_Position = projectionMatrix * mv;
        float f = texture(uFace, aSeed.xy).r;
        float local = clamp(1.0 + uContrast * (f - uMean) / max(uMean, 1e-6), 0.1, 2.2);
        vA = 0.55 * uOpacity * uHeat * local * sin(3.14159 * ph) * (1.0 - ph);
        gl_PointSize = uSize * (0.6 + 0.4 * (1.0 - ph)) / -mv.z;
      }`,
    fragmentShader: `
      varying float vA;
      void main() { vec2 d = gl_PointCoord - 0.5; float g = exp(-dot(d, d) * 16.0); gl_FragColor = vec4(vec3(0.35, 0.82, 1.0) * vA * g, 1.0); }`,
  });
  const pts = new THREE.Points(g, mat);
  pts.renderOrder = 41;
  pts.frustumCulled = false;
  return { pts, u };
}

// ------------------------------------------------------------------ build a chip assembly
function makeChip(opts) {
  const group = new THREE.Group();
  scene.add(group);
  const gref = { inv: { value: new THREE.Matrix4() } };
  const cut = { plane: { value: new THREE.Vector4(1, 0, 0, 9) }, on: { value: 0 } };
  const vol = makeVolume(opts.volTex, opts.scale, opts.iso, cut);
  group.add(vol.mesh);
  const slabs = opts.layers.map(([z0, z1], i) => {
    const s = makeSlab(z0, z1, opts.metal && i === 0);
    group.add(s.mesh);
    const lm = lineMat(i === 0 && opts.metal ? 0x9fb8e8 : 0xa8d4ff, 0);
    lm.uniforms.uGroupInv = gref.inv;
    s.edges = edges(s.mesh.geometry, lm);
    s.mesh.add(s.edges);
    return s;
  });
  const faceTop = tex2D(new Float32Array(opts.faceDims[0] * opts.faceDims[1]), opts.faceDims[0], opts.faceDims[1]);
  const faceBot = tex2D(new Float32Array(opts.faceDims[0] * opts.faceDims[1]), opts.faceDims[0], opts.faceDims[1]);
  const plates = [makePlate(1, faceTop), makePlate(-1, faceBot)];
  const motes = [makeMotes(1, faceTop), makeMotes(-1, faceBot)];
  for (const p of plates) {
    group.add(p.mesh);
    const lm = lineMat(0x5fd0ff, 0);
    lm.uniforms.uGroupInv = gref.inv;
    p.edges = edges(new THREE.PlaneGeometry(2, 2), lm);
    p.mesh.add(p.edges);
  }
  for (const m of motes) group.add(m.pts);
  const comps = opts.sources.map((b, i) => { const c = makeComponent(b, opts.q[i], cut, gref); group.add(c.mesh); return c; });
  const parts = makeParticles(opts.np, NPT, 2, 10, cut);
  group.add(parts.pts);
  // Section frame: a thin glowing outline of the cut face.
  const frameGeom = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 1, 1),
    new THREE.Vector3(0, 1, 1), new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, 0)]);
  const frame = new THREE.LineSegments(frameGeom, lineMat(0xd8ecff, 0));
  frame.material.depthTest = false;
  frame.renderOrder = 51;
  group.add(frame);
  return { group, gref, cut, vol, slabs, plates, motes, comps, parts, faceTop, faceBot, frame };
}

// W1 (main chip) and W0 (one-layer chip).
const vol1Data = new Float32Array(NV);
const chip1 = makeChip({
  volTex: vol3D(vol1Data, VX, VY, VZ), scale: SCALE1, iso: ISO1, metal: true,
  layers: [[0, 0.10], [0.10, 0.15], [0.15, LZ]], faceDims: [FX, FY],
  sources: M.sources_mm, q: M.source_power_mw.map((p, i) => {
    const b = M.sources_mm[i]; return p * 1e-3 / ((b[1] - b[0]) * (b[3] - b[2]) * (b[5] - b[4]) * 1e-9);
  }), np: NP,
});
const vol0Data = new Float32Array(2 * 2 * W0_NZ);
for (let k = 0; k < W0_NZ; k++) {
  const z = (k + 0.5) * LZ / W0_NZ;
  let j = 0; while (j < W0Z.length - 2 && W0Z[j + 1] < z) j++;
  const v = lerp(W0PROF[j], W0PROF[j + 1], (z - W0Z[j]) / (W0Z[j + 1] - W0Z[j]));
  for (let i = 0; i < 4; i++) vol0Data[k * 4 + i] = v;
}
const chip0 = makeChip({
  volTex: vol3D(vol0Data, 2, 2, W0_NZ), scale: SCALE0, iso: ISO0, metal: false,
  layers: [[0, LZ]], faceDims: [1, 1], sources: [[0, 1, 0, 1, 0.25, 0.30]], q: [1.25e7], np: M.w0.n_paths,
});
chip0.comps[0].level = 0.5;
chip0.comps[0].u.uLevel.value = 0.5;
chip0.comps[0].u.uColor.value.setRGB(1.0, 0.55, 0.22);
{
  const top = M.w0.top_w, bot = M.w0.bottom_w;
  chip0.faceTop.image.data[0] = top / 1e-6; chip0.faceTop.needsUpdate = true;
  chip0.faceBot.image.data[0] = bot / 1e-6; chip0.faceBot.needsUpdate = true;
  chip0.plates[0].u.uMean.value = chip0.motes[0].u.uMean.value = top / 1e-6;
  chip0.plates[1].u.uMean.value = chip0.motes[1].u.uMean.value = bot / 1e-6;
  // W0 flux paths are static: fill once.
  const d = chip0.parts.data, n0 = M.w0.n_paths;
  for (let p = 0; p < n0; p++) {
    for (let j = 0; j < NPT; j++) for (let c = 0; c < 4; c++) d[(p * (NPT + 1) + j) * 4 + c] = W0P[(p * NPT + j) * 4 + c];
    const o = (p * (NPT + 1) + NPT) * 4;
    d[o + 1] = W0META[2 * p + 1] !== 0 ? 1 : 0; d[o + 2] = W0META[2 * p];
  }
}

// Floor glow far below the chip.
const floorU = { uWarm: { value: 0 }, uCool: { value: 0 }, uOpacity: { value: 0 } };
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShaderMaterial({
  uniforms: floorU, ...additive,
  vertexShader: `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    uniform float uWarm, uCool, uOpacity; varying vec2 vP;
    void main() {
      float r = length(vP);
      float glow = exp(-r * r * 0.22);
      float rings = smoothstep(0.03, 0.0, abs(fract(r * 1.6) - 0.5) - 0.47) * exp(-r * 0.35);
      vec3 c = vec3(0.010, 0.022, 0.060) * glow * (0.4 + uCool) + vec3(0.07, 0.018, 0.006) * glow * glow * uWarm + vec3(0.020, 0.032, 0.060) * rings * 0.35;
      gl_FragColor = vec4(c * uOpacity, 1.0);
    }`,
}));
floor.rotation.x = -Math.PI / 2;
floor.position.y = -1.55;
floor.renderOrder = 0;
scene.add(floor);


// ------------------------------------------------------------------ collocation points of the demo PINN (W0)
const DOTS = (() => {
  const z = DEMO.dots.z_mm, kind = DEMO.dots.kind, n = z.length;
  const pos = new Float32Array(n * 3), kinds = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const x = 0.05 + 0.9 * hash1(i * 5 + 3), y = 0.05 + 0.9 * hash1(i * 7 + 11);
    pos.set([(x - 0.5) * S, (z[i] - LZ / 2) * S, (0.5 - y) * S], i * 3);
    kinds[i] = kind[i] === 'pde' ? 0 : kind[i] === 'top' ? 1 : 2;
  }
  const level = new Float32Array(n);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aKind', new THREE.BufferAttribute(kinds, 1));
  const lev = new THREE.BufferAttribute(level, 1);
  lev.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aLevel', lev);
  const u = { uOpacity: { value: 0 }, uSize: { value: 34 } };
  const mat = new THREE.ShaderMaterial({
    uniforms: u, ...additive,
    vertexShader: `
      attribute float aKind; attribute float aLevel; uniform float uOpacity, uSize; varying vec3 vC; varying float vA;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv;
        vC = aKind < 0.5 ? vec3(1.0, 0.55, 0.18) : (aKind < 1.5 ? vec3(0.45, 0.88, 1.0) : vec3(0.32, 0.55, 1.0));
        vA = uOpacity * (0.15 + 0.85 * aLevel);
        gl_PointSize = uSize * (0.5 + 0.9 * aLevel) / -mv.z;
      }`,
    fragmentShader: `varying vec3 vC; varying float vA;
      void main() { vec2 d = gl_PointCoord - 0.5; float g = exp(-dot(d, d) * 18.0); if (vA * g < 0.003) discard; gl_FragColor = vec4(vC * vA * g * 1.5, 1.0); }`,
  });
  const pts = new THREE.Points(g, mat);
  pts.renderOrder = 42;
  pts.frustumCulled = false;
  chip0.group.add(pts);
  // Per kind, the log10 |r| range over all snapshots sets the dot brightness.
  const rng = [0, 1, 2].map((k) => {
    let lo = Infinity, hi = -Infinity;
    for (const s of DEMO.snapshots) for (let i = 0; i < n; i++) if (kinds[i] === k) {
      const v = Math.log10(s.dots_r_abs[i] + 1e-12); lo = Math.min(lo, v); hi = Math.max(hi, v);
    }
    return [lo + 0.15 * (hi - lo), hi];
  });
  return { pts, u, level, lev, kinds, rng, n };
})();
const SNAPS = DEMO.snapshots;
const ADAM_STEPS = DEMO.settings.adam_steps;
function trainIndex(t) { return (SNAPS.length - 1) * clamp((t - TL.train[0]) / (TL.train[1] - TL.train[0])); }

// ------------------------------------------------------------------ state along the timeline
const sweepSegs = (() => {
  const wp = M.sweep.waypoints, steps = M.sweep.steps_per_segment;
  const lens = steps.map((_, i) => Math.hypot(wp[i + 1][0] - wp[i][0], wp[i + 1][1] - wp[i][1]));
  const dwell = 0.9, nd = steps.length - 1;
  const move = TL.sweep1 - TL.sweep0 - dwell * nd;
  const L = lens.reduce((a, b) => a + b);
  let t = TL.sweep0, s0 = 0;
  return steps.map((n, i) => { const d = move * lens[i] / L; const g = { t0: t, t1: t + d, s0, s1: s0 + n }; t += d + (i < nd ? dwell : 0); s0 += n; return g; });
})();
function sweepIndex(t) {
  if (t <= TL.sweep0) return 0;
  for (const g of sweepSegs) {
    if (t < g.t0) return g.s0;
    if (t <= g.t1) return g.s0 + (g.s1 - g.s0) * ease((t - g.t0) / (g.t1 - g.t0));
  }
  return SEQ.sweep.n - 1;
}
function layoutIndex(t) {
  const n = SEQ.layout.n - 1;
  if (t < TL.layBack[0]) return n * clamp((t - TL.layOut[0]) / (TL.layOut[1] - TL.layOut[0]));
  return n * (1 - clamp((t - TL.layBack[0]) / (TL.layBack[1] - TL.layBack[0])));
}
const transientIndex = (t) => (SEQ.transient.n - 1) * Math.pow(clamp((t - TL.heatT0) / (TL.heatT1 - TL.heatT0)), 0.85);
function fieldState(t) {
  if (t < TL.heatT0) return { seq: 'transient', x: 0 };
  if (t < TL.sweep0) return { seq: 'transient', x: transientIndex(t) };
  if (t <= TL.sweep1) return { seq: 'sweep', x: sweepIndex(t) };
  if (t < TL.layOut[0]) return { seq: 'sweep', x: 0 };
  return { seq: 'layout', x: layoutIndex(t) };
}
function pathState(t) {
  if (t >= TL.layOut[0]) return { seq: 'layout', x: layoutIndex(t) };
  if (t >= TL.sweep0 && t <= TL.sweep1) return { seq: 'sweep', x: sweepIndex(t) };
  return { seq: 'sweep', x: 0 };
}
const split = (x, n) => { const i0 = Math.min(Math.floor(x), n - 1), i1 = Math.min(i0 + 1, n - 1); return [i0, i1, x - i0]; };
const hAt = (t) => {
  if (t >= TL.sweep0 && t <= TL.sweep1) {
    const [i0, i1, f] = split(sweepIndex(t), SEQ.sweep.n);
    const a = M.sweep.h[i0], b = M.sweep.h[i1];
    return [lerp(a[0], b[0], f), lerp(a[1], b[1], f)];
  }
  return [M.sweep.h[0][0], M.sweep.h[0][1]];
};
function statAt(t, key) {
  const fs = fieldState(t);
  const st = fs.seq === 'transient' ? M.transient.stats : M[fs.seq].stats;
  const [i0, i1, f] = split(fs.x, st.length);
  const k = { out: 'out_w', max: 'max_rise_k', top: 'top_w', bot: 'bottom_w' }[key];
  if (key === 'out' && fs.seq !== 'transient') return P_TOTAL;
  return lerp(st[i0][k], st[i1][k], f);
}
function tPhys(t) {
  const ts = M.transient.t_s, [i0, i1, f] = split(transientIndex(t), ts.length);
  const a = Math.max(ts[i0], 1e-4), b = Math.max(ts[i1], 1e-4);
  return Math.pow(10, lerp(Math.log10(a), Math.log10(b), f));
}
const scaleAt = (t) => lerp(SCALE_EARLY, SCALE1, ramp(t, ...TL.scale));

// Heat leaving each face in W, for every state.
function faceHeat(seqName, i) {
  const s = SEQ[seqName]; let top = 0, bot = 0;
  for (let k = 0; k < NF; k++) { top += s.face[(2 * i) * NF + k]; bot += s.face[(2 * i + 1) * NF + k]; }
  return [top * 1e-6 / NF, bot * 1e-6 / NF];
}
const FACEW = Object.fromEntries(Object.keys(SEQ).map((k) => [k, Array.from({ length: SEQ[k].n }, (_, i) => faceHeat(k, i))]));

// Particle phases: integrate du/dt = 1 / T_i(t) on the frame grid, so speed follows |q| and stays continuous.
const NFR = DURATION * FPS + 2;
const PHASE = new Float32Array(NFR * NP);
function pathMeta(ps, p) {
  const s = SEQ[ps.seq], [i0, i1, f] = split(ps.x, s.n);
  const Ta = s.meta[(i0 * NP + p) * 2], Tb = s.meta[(i1 * NP + p) * 2];
  const ea = s.meta[(i0 * NP + p) * 2 + 1], eb = s.meta[(i1 * NP + p) * 2 + 1];
  if (ea !== eb) return { T: f < 0.5 ? Ta : Tb, flip: true, f, ea, eb };
  return { T: lerp(Ta, Tb, f), flip: false, f, ea, eb };
}
for (let p = 0; p < NP; p++) PHASE[p] = hash1(p + 17);
for (let k = 0; k < NFR - 1; k++) {
  const ps = pathState((k + 0.5) / FPS);
  for (let p = 0; p < NP; p++) {
    const T = pathMeta(ps, p).T;
    PHASE[(k + 1) * NP + p] = PHASE[k * NP + p] + (T > 0 ? 1 / T / FPS : 0);
  }
}
const phaseAt = (t, p) => {
  const x = clamp(t * FPS, 0, NFR - 1.001), k = Math.floor(x), f = x - k;
  return lerp(PHASE[k * NP + p], PHASE[(k + 1) * NP + p], f);
};
const CLOCK = new Float32Array(NFR * 2);
for (let k = 0; k < NFR - 1; k++) {
  const h = hAt((k + 0.5) / FPS);
  CLOCK[(k + 1) * 2] = CLOCK[k * 2] + (0.10 + 0.22 * hNorm(h[0])) / FPS;
  CLOCK[(k + 1) * 2 + 1] = CLOCK[k * 2 + 1] + (0.10 + 0.22 * hNorm(h[1])) / FPS;
}
const clockAt = (t, i) => { const x = clamp(t * FPS, 0, NFR - 1.001), k = Math.floor(x); return lerp(CLOCK[k * 2 + i], CLOCK[(k + 1) * 2 + i], x - k); };

// ------------------------------------------------------------------ per-frame data updates
let lastField = '', lastPaths = '';
function updateField(t) {
  const fs = fieldState(t), s = SEQ[fs.seq], [i0, i1, f] = split(fs.x, s.n);
  const key = `${fs.seq}:${i0}:${i1}:${f.toFixed(5)}`;
  if (key === lastField) return fs;
  lastField = key;
  const a = s.vol.subarray(i0 * NV, (i0 + 1) * NV), b = s.vol.subarray(i1 * NV, (i1 + 1) * NV);
  for (let i = 0; i < NV; i++) vol1Data[i] = a[i] + (b[i] - a[i]) * f;
  chip1.vol.u.uVol.value.needsUpdate = true;
  const ft = chip1.faceTop.image.data, fb = chip1.faceBot.image.data;
  let mt = 0, mb = 0;
  for (let k = 0; k < NF; k++) {
    ft[k] = lerp(s.face[(2 * i0) * NF + k], s.face[(2 * i1) * NF + k], f);
    fb[k] = lerp(s.face[(2 * i0 + 1) * NF + k], s.face[(2 * i1 + 1) * NF + k], f);
    mt += ft[k]; mb += fb[k];
  }
  chip1.faceTop.needsUpdate = chip1.faceBot.needsUpdate = true;
  chip1.plates[0].u.uMean.value = chip1.motes[0].u.uMean.value = Math.max(mt / NF, 1e-3);
  chip1.plates[1].u.uMean.value = chip1.motes[1].u.uMean.value = Math.max(mb / NF, 1e-3);
  return fs;
}
function updatePaths(t) {
  const ps = pathState(t), s = SEQ[ps.seq], [i0, i1, f] = split(ps.x, s.n);
  const d = chip1.parts.data;
  const key = `${ps.seq}:${i0}:${i1}:${f.toFixed(5)}`;
  const reshape = key !== lastPaths;
  lastPaths = key;
  for (let p = 0; p < NP; p++) {
    const m = pathMeta(ps, p);
    const o = (p * (NPT + 1) + NPT) * 4;
    let wb = f, alpha = 1;
    if (m.flip) { wb = f < 0.5 ? 0 : 1; alpha = clamp(Math.abs(f - 0.5) * 3.0); }
    if ((m.flip ? (f < 0.5 ? m.ea : m.eb) : m.ea) === 0) alpha = 0;
    d[o] = phaseAt(t, p) % 1; d[o + 1] = alpha; d[o + 2] = m.T; d[o + 3] = 0;
    if (!reshape) continue;
    const A = (i0 * NP + p) * NPT * 4, B = (i1 * NP + p) * NPT * 4, D = p * (NPT + 1) * 4;
    for (let j = 0; j < NPT * 4; j++) d[D + j] = s.paths[A + j] + (s.paths[B + j] - s.paths[A + j]) * wb;
  }
  chip1.parts.tex.needsUpdate = true;
}
function updateDots(t) {
  const [i0, i1, f] = split(trainIndex(t), SNAPS.length);
  const a = SNAPS[i0].dots_r_abs, b = SNAPS[i1].dots_r_abs;
  for (let i = 0; i < DOTS.n; i++) {
    const v = lerp(Math.log10(a[i] + 1e-12), Math.log10(b[i] + 1e-12), f);
    const [lo, hi] = DOTS.rng[DOTS.kinds[i]];
    DOTS.level[i] = clamp((v - lo) / (hi - lo));
  }
  DOTS.lev.needsUpdate = true;
}

// ------------------------------------------------------------------ camera path
// [t, azimuth deg, elevation deg, distance, target x, y, z (world), fov]
const hotW = new THREE.Vector3((HOT[0] - 0.5) * S, (HOT[2] - LZ / 2) * S, (0.5 - HOT[1]) * S);
const CAM = [
  [0, -40, 14, 8.6, 0, 0, 0, 30],
  [5.5, -18, 20, 7.2, 0, 0, 0, 30],
  [10, 4, 13, 8.9, 0, 0.05, 0, 30],
  [14.5, 16, 15, 8.7, 0, 0.02, 0, 30],
  [17.6, 28, 22, 7.4, 0, 0, 0, 30],
  [22, 40, 26, 7.0, 0, 0, 0, 30],
  [28, 54, 27, 6.8, 0, -0.05, 0, 30],
  [33.6, 70, 22, 6.8, 0, 0, 0, 30],
  [37.4, 84, 16, 5.9, 0.15, -0.08, 0, 30],
  [41.8, 64, 13, 4.9, hotW.x * 0.6, hotW.y * 0.5, hotW.z * 0.6, 30],
  [45.6, 55, 12, 6.6, 0, -0.02, 0, 30],
  [49, 46, 9, 7.1, 0, -0.04, 0, 30],
  [56, 26, 7, 6.9, 0, -0.04, 0, 30],
  [63, 6, 6, 6.8, 0, -0.04, 0, 30],
  [70, -14, 8, 6.9, 0, -0.04, 0, 30],
  [76.6, -26, 11, 7.2, 0, 0, 0, 30],
  [80.6, -6, 14, 10.4, 0, 0.1, 0, 30],
  [87.6, 8, 16, 10.2, 0, 0.1, 0, 30],
  [92.2, -4, 42, 7.4, 0, -0.1, 0, 30],
  [100.6, -22, 34, 7.4, 0, -0.1, 0, 30],
  [104.2, -8, 15, 7.6, 0, 0, 0, 30],
  [114, -1, 13, 7.4, 0, 0, 0, 30],
  [124.2, 7, 15, 7.6, 0, 0, 0, 30],
  [128.6, -30, 24, 7.8, 0, 0, 0, 30],
  [134, -50, 20, 8.4, 0, 0, 0, 30],
];
function camAt(t) {
  const n = CAM.length;
  let i = 0;
  while (i < n - 2 && t > CAM[i + 1][0]) i++;
  const a = CAM[i], b = CAM[i + 1];
  const dt = b[0] - a[0], u = clamp((t - a[0]) / dt);
  const tan = (j, c) => (j === 0 || j === n - 1 ? 0 : (CAM[j + 1][c] - CAM[j - 1][c]) / (CAM[j + 1][0] - CAM[j - 1][0]));
  const u2 = u * u, u3 = u2 * u;
  const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
  const out = [];
  for (let c = 1; c < 8; c++) out.push(h00 * a[c] + h10 * dt * tan(i, c) + h01 * b[c] + h11 * dt * tan(i + 1, c));
  return out;
}
const wide = () => camera.aspect >= 1.3;
function setCamera(t) {
  const [az, el, dist0, tx, ty, tz, fov] = camAt(t);
  const dist = dist0 * Math.pow(Math.max(1, 1.5 / camera.aspect), 0.85);
  const A = THREE.MathUtils.degToRad(az), E = THREE.MathUtils.degToRad(el);
  camera.position.set(tx + dist * Math.cos(E) * Math.sin(A), ty + dist * Math.sin(E), tz + dist * Math.cos(E) * Math.cos(A));
  camera.lookAt(tx, ty, tz);
  if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
  return new THREE.Vector3(tx, ty, tz);
}
// In the PINN chapter the picture shifts so the chip sits left (wide) or high (narrow), leaving room for charts.
function setViewShift(t) {
  const k = pulse(t, TL.pinn[0] + 0.4, TL.pinn[1] + 0.6, TL.pinn[2], TL.pinn[3]);
  const W = renderer.domElement.width / renderer.getPixelRatio(), H = renderer.domElement.height / renderer.getPixelRatio();
  if (k < 1e-4) { if (camera.view && camera.view.enabled) camera.clearViewOffset(); return; }
  const [sx, sy] = wide() ? [0.23 * k, 0] : [0, 0.22 * k];
  camera.setViewOffset(W, H, sx * W, sy * H, W, H);
}

// ------------------------------------------------------------------ the frame
function update(t, freeCamera = false) {
  t = clamp(t, 0, DURATION);
  const target = freeCamera ? null : setCamera(t);
  setViewShift(t);
  const fs = updateField(t);
  updatePaths(t);
  updateDots(t);

  const show = 1 - ramp(t, TL.fade[0], TL.fade[1]);
  finish.uniforms.uFade.value = ramp(t, 0.0, 1.6) * show;
  const v1 = 1 - pulse(t, ...TL.w1Away);
  const ex = pulse(t, ...TL.explode);
  const pair = pulse(t, ...TL.pair);
  const pinnA = pulse(t, ...TL.pinn);
  chip1.group.visible = v1 > 0.002;
  chip1.group.position.x = 1.6 * pair;
  chip0.group.visible = pair + pinnA > 0.002;
  chip0.group.position.x = pair > 0 ? -1.6 - 2.6 * (1 - pair) : 0;
  for (const c of [chip1, chip0]) { c.group.updateMatrixWorld(true); c.gref.inv.value.copy(c.group.matrixWorld).invert(); }

  // Glass and metal slabs.
  const glass = ramp(t, 0.3, 3.2) * v1;
  const offs = [-0.62 * ex, 0.0, 0.70 * ex];
  chip1.slabs.forEach((s, i) => {
    s.mesh.position.y = s.base + offs[i];
    s.u.uOpacity.value = glass * (i === 0 ? 1.0 - 0.45 * ramp(t, TL.heatOn, TL.heatOn + 2) : 1.0);
    s.u.uTopMul.value = i === 2 ? 1 : ex;
    s.u.uBotMul.value = i === 0 ? 1 : ex;
    s.edges.material.uniforms.uOpacity.value = glass * (i === 0 ? 0.9 : 0.75) * (i === 1 ? 0.5 + 0.5 * ex : 1);
  });
  const w0Vis = Math.max(pair, pinnA);
  chip0.slabs[0].u.uOpacity.value = w0Vis;
  chip0.slabs[0].edges.material.uniforms.uOpacity.value = 0.75 * w0Vis;

  // Components: layout, lift in the exploded view, glow.
  const comp = ramp(t, 7.4, 9.2);
  const ignite = ramp(t, TL.heatOn, TL.heatOn + 1.2);
  const flash = Math.exp(-Math.pow((t - TL.heatOn - 1.0) / 0.6, 2)) * 0.8;
  const glow = (comp * (0.32 + 0.68 * ignite) + flash * comp) * v1;
  const lay = t >= TL.layOut[0] ? split(layoutIndex(t), SEQ.layout.n) : null;
  chip1.comps.forEach((c, i) => {
    let b = M.sources_mm[i];
    if (lay) { const a = M.layout.sources_mm[lay[0]][i], z = M.layout.sources_mm[lay[1]][i]; b = a.map((v, j) => lerp(v, z[j], lay[2])); }
    c.place(b, 0.28 * ex, i);
    c.u.uGlow.value = glow;
    c.line.material.uniforms.uOpacity.value = 0.55 * glow;
  });
  const sheetHi = pulse(t, 119.5, 120.5, 123.0, 123.8);
  chip0.comps[0].u.uGlow.value = 0.45 * pair + pinnA * (0.30 + 0.6 * sheetHi);
  chip0.comps[0].line.material.uniforms.uOpacity.value = 0.4 * pair + pinnA * (0.35 + 1.2 * sheetHi);

  // Volume.
  const scale = scaleAt(t);
  const volOn = ramp(t, TL.heatOn, TL.heatOn + 1.0) * v1;
  chip1.vol.u.uIntensity.value = volOn;
  chip1.vol.u.uScale.value = scale;
  chip1.vol.u.uLineStep.value = 0.5;
  chip0.vol.u.uIntensity.value = pair + 0.45 * pinnA;
  chip0.vol.u.uLineStep.value = 0.1;
  const iso = ramp(t, TL.sweep0 - 0.8, TL.sweep0 + 1.2) * (1 - ramp(t, 101.0, 102.4));
  chip1.vol.u.uIsoAlpha.value = iso;
  chip0.vol.u.uIsoAlpha.value = iso * pair;

  // Cut-away section (inside the chip).
  const cutOn = t > TL.cut[0] && t < TL.cut[3];
  chip1.cut.on.value = cutOn ? 1 : 0;
  let cx = 1.02;
  if (cutOn) {
    const a = ramp(t, ...TL.cutSweep), b = ramp(t, ...TL.cutSettle), c = ramp(t, TL.cut[2], TL.cut[3]);
    cx = lerp(lerp(lerp(1.02, 0.18, a), HOT[0], b), 1.02, c);
  }
  state.cutX = cx;
  chip1.cut.plane.value.set(1, 0, 0, cx);
  chip1.vol.u.uSliceAlpha.value = 0.95 * pulse(t, TL.cut[0], TL.cut[1], TL.cut[2] + 0.4, TL.cut[3]);
  chip1.frame.position.set((cx - 0.5) * S, -LZ / 2 * S, 0.5 * S);
  chip1.frame.scale.set(1, LZ * S, -S);
  chip1.frame.material.uniforms.uOpacity.value = cutOn ? 1.1 * chip1.vol.u.uSliceAlpha.value : 0;

  // Particles: in the transient they follow the share of heat that already leaves the faces.
  const out = statAt(t, 'out') / P_TOTAL;
  chip1.parts.u.uAlpha.value = (t < TL.heatT0 ? 0 : clamp(out) ** 1.5) * ramp(t, TL.heatT0, TL.heatT0 + 1.5) * show * v1;
  chip0.parts.u.uAlpha.value = pair;
  {
    const d = chip0.parts.data, n0 = M.w0.n_paths;
    for (let p = 0; p < n0; p++) d[(p * (NPT + 1) + NPT) * 4] = (hash1(p + 91) + t / Math.max(W0META[2 * p], 1e-3)) % 1;
    chip0.parts.tex.needsUpdate = true;
  }
  DOTS.u.uOpacity.value = ramp(t, TL.pinn[1], TL.pinn[1] + 1.4) * pinnA;

  // Cooling plates and motes.
  const h = hAt(t);
  const plateVis = ramp(t, 10.0, 12.0) * v1;
  const fw = FACEW[fs.seq], [j0, j1, jf] = split(fs.x, SEQ[fs.seq].n);
  const heatW = [lerp(fw[j0][0], fw[j1][0], jf), lerp(fw[j0][1], fw[j1][1], jf)];
  chip1.plates.forEach((p, i) => {
    const s = hNorm(h[i]);
    p.mesh.position.y = p.sign * (LZ * S / 2 + 0.07 + (i === 0 ? 0.70 : 0.62) * ex + 0.18 * ex);
    p.u.uStrength.value = s;
    p.u.uHeat.value = 0.25 + 1.6 * heatW[i] / P_TOTAL;
    p.u.uClock.value = clockAt(t, i);
    p.u.uOpacity.value = plateVis * (0.35 + 0.65 * volOn);
    p.edges.material.uniforms.uOpacity.value = plateVis * (0.30 + 0.55 * s);
    const m = chip1.motes[i];
    m.pts.position.y = p.mesh.position.y - p.sign * (LZ * S / 2 + 0.07);
    m.u.uClock.value = clockAt(t, i);
    m.u.uHeat.value = 3.0 * heatW[i] / P_TOTAL;
    m.u.uStrength.value = s;
    m.u.uOpacity.value = volOn * show;
  });
  chip0.plates.forEach((p, i) => {
    p.mesh.position.y = p.sign * (LZ * S / 2 + 0.07);
    p.u.uStrength.value = 0.5; p.u.uHeat.value = 0.25 + 1.6 * (i === 0 ? M.w0.top_w : M.w0.bottom_w) / M.w0.source_power_w;
    p.u.uClock.value = clockAt(t, i); p.u.uOpacity.value = pair + 0.5 * pinnA;
    p.edges.material.uniforms.uOpacity.value = (pair + 0.8 * pinnA) * 0.55;
    const m = chip0.motes[i];
    m.u.uClock.value = clockAt(t, i); m.u.uHeat.value = 3.0 * (i === 0 ? M.w0.top_w : M.w0.bottom_w) / M.w0.source_power_w;
    m.u.uOpacity.value = pair; m.u.uStrength.value = 0.5;
  });

  const maxK = statAt(t, 'max') || 0;
  floorU.uOpacity.value = ramp(t, 0.5, 4.0) * show;
  floorU.uWarm.value = volOn * clamp(maxK / SCALE1) * 1.2;
  floorU.uCool.value = 0.4 + 0.6 * (hNorm(h[0]) + hNorm(h[1])) / 2;
  return target;
}

// ------------------------------------------------------------------ overlay
const hud = new Hud(overlay);
const state = { t: 0, cutX: 1.02, inset: 0 };
const v3 = new THREE.Vector3();
function project(group, x, y, z) {
  v3.set((x - 0.5) * S, (z - LZ / 2) * S, (0.5 - y) * S).applyMatrix4(group.matrixWorld).project(camera);
  return [(v3.x * 0.5 + 0.5) * overlay.width, (0.5 - v3.y * 0.5) * overlay.height];
}
const fmt = (v, d = 1) => v.toFixed(d);
const series = (xs, ys) => xs.map((x, i) => [x, ys[i]]);
const PZ = M.profile_z_mm;
const CORNERS = Object.values(M.corners).filter((c) => c.label === 'corner');
const pathX = M.sweep.h.map((_, i) => i);
const W0PZ = M.w0.z_mm;

function drawOverlay(t) {
  const prOver = overlay.width / Math.max(1, overlay.clientWidth || overlay.width);
  const cssW = overlay.width / prOver, cssH = overlay.height / prOver;
  const s0 = Math.min(cssW / 1920, cssH / 1080);
  const P = prOver * Math.max(s0, 0.56), F = prOver * Math.max(s0, 0.8);
  const inset = state.inset * prOver;
  hud.begin(P, F, inset);
  const W = overlay.width, H = overlay.height;
  const show = finish.uniforms.uFade.value;
  const narrow = cssW < 1000;
  const Mg = 40 * P;
  const slot = (name, w, h) => {
    w *= P; h *= P;
    if (name === 'tl') return [Mg, 92 * P + 10 * F, w, h];
    if (name === 'tr') return [W - Mg - w, Mg, w, h];
    if (name === 'br') return [W - Mg - w, H - inset - Mg - h, w, h];
    if (name === 'bl') return [Mg, H - inset - 120 * P - h, w, h];
    return [(W - w) / 2, H - inset - Mg - h, w, h];
  };
  const cmap = (v) => lutCss(v);

  // Chapter tag.
  CHAPTERS.forEach((c, i) => {
    if (!c.n) return;
    const next = CHAPTERS[i + 1].t;
    const a = ramp(t, c.t + 0.15, c.t + 1.0) * (1 - ramp(t, next - 0.7, next)) * (0.55 + 0.45 * (1 - ramp(t, c.t + 5, c.t + 6.5)));
    hud.chapter(c.n, c.name, a * show);
  });

  // ---------------- 1 · The chip: scale bars, layers, sources, plates
  {
    const aBar = pulse(t, 1.6, 2.6, 5.4, 6.4) * show;
    if (aBar > 0) {
      const c = hud.c;
      const bar = (p0, p1, txt, side) => {
        c.save(); c.globalAlpha = aBar; c.strokeStyle = 'rgba(200,225,255,0.85)'; c.lineWidth = Math.max(1, 1.2 * P);
        c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(p1[0], p1[1]); c.stroke();
        const dx = p1[0] - p0[0], dy = p1[1] - p0[1], L = Math.hypot(dx, dy), nx = -dy / L * 7 * P, ny = dx / L * 7 * P;
        for (const q of [p0, p1]) { c.beginPath(); c.moveTo(q[0] - nx, q[1] - ny); c.lineTo(q[0] + nx, q[1] + ny); c.stroke(); }
        c.restore();
        hud.text(txt, (p0[0] + p1[0]) / 2 + side[0] * P, (p0[1] + p1[1]) / 2 + side[1] * P, { px: 16, align: side[0] < 0 ? 'right' : side[0] > 0 ? 'left' : 'center', base: 'middle', a: aBar, mono: true });
      };
      bar(project(chip1.group, 0, -0.08, 0), project(chip1.group, 1, -0.08, 0), '1 mm', [0, 22]);
      bar(project(chip1.group, 1.06, 0, 0), project(chip1.group, 1.06, 0, LZ), '0.55 mm', [14, 0]);
    }
    const aLayer = pulse(t, 8.8, 9.8, 13.8, 14.6) * show;
    if (aLayer > 0) {
      const lift = [-0.62 * ex(t) / S, 0, 0.70 * ex(t) / S];
      const lab = [['bottom layer', 'k = 20 W/(m·K)', 0.05, 0], ['power layer', 'k = 1 W/(m·K)', 0.125, 1], ['top layer', 'k = 1 W/(m·K)', 0.35, 2]];
      for (const [name, k, z, i] of lab) {
        const [ax, ay] = project(chip1.group, 0, 0.5, z + lift[i]);
        hud.label(name, ax, ay, -70, i === 1 ? 0 : 0, aLayer, { sub: k, px: 16, subColor: i === 0 ? COL.cool : COL.dim });
      }
    }
    const aSrc = pulse(t, 9.4, 10.2, 13.8, 14.6) * show;
    if (aSrc > 0) {
      const b = M.sources_mm[9];
      const [ax, ay] = project(chip1.group, b[1], (b[2] + b[3]) / 2, (b[4] + b[5]) / 2 + 0.28 * ex(t) / S);
      hud.label('heat sources', ax, ay, 190, 30, aSrc, { sub: '13 mW in total', px: 17 });
      const tags = [[0, '0.5 mW'], [5, '1 mW'], [6, '2 mW']];
      const aTag = pulse(t, 10.0, 10.8, 13.8, 14.6) * show;
      for (const [i, txt] of tags) {
        const s = M.sources_mm[i];
        const [px, py] = project(chip1.group, (s[0] + s[1]) / 2, (s[2] + s[3]) / 2, s[5] + 0.28 * ex(t) / S);
        hud.label(txt, px, py, 0.01, -46, aTag, { px: 14, color: COL.hot });
      }
    }
    const aCool = pulse(t, 11.2, 12.0, 14.4, 15.2) * show;
    if (aCool > 0) {
      const e = ex(t);
      const [tx, ty] = project(chip1.group, 1.0, 0.5, LZ + (0.07 + 0.88 * e) / S);
      hud.label('top cooling', tx, ty, 90, -40, aCool, { sub: 'h_top 333 to 1000 W/(m²·K)', color: COL.top });
      const [bx, by] = project(chip1.group, 1.0, 0.5, -(0.07 + 0.80 * e) / S);
      hud.label('bottom cooling', bx, by, 90, 40, aCool, { sub: 'h_bot 333 to 1000 W/(m²·K)', color: COL.top });
    }
  }

  // ---------------- colour bar (W1 scale), hidden for W0 scenes
  const aBar = ramp(t, 19.0, 20.5) * (1 - pulse(t, 77.6, 78.6, 89.6, 90.6)) * (1 - ramp(t, 101.2, 102.4)) * show;
  hud.colorbar(cmap, scaleAt(t), 64 * P, H - inset - 64 * P, 250 * P, aBar);
  const aScale = pulse(t, TL.scale[0] - 0.3, TL.scale[0] + 0.3, TL.scale[1] + 1.2, TL.scale[1] + 2.2) * show;
  hud.text('colour scale widened', 64 * P + 262 * P, H - inset - 58 * P, { px: 12, color: COL.hot, a: aScale, mono: true, base: 'middle' });

  // ---------------- 2 · Heat turns on
  {
    const a = pulse(t, 19.6, 20.6, 33.2, 34.0) * show;
    if (a > 0) {
      const st = M.transient.stats.filter((s) => s.t_s > 0);
      const tp = tPhys(t), now = clamp(transientIndex(t) / (SEQ.transient.n - 1));
      const xs = st.map((s) => s.t_s);
      const steady = CENTRE.max_rise_k;
      const [x, y, w, hh] = slot('tr', 440, 250);
      hud.chart({ x, y, w, h: hh, a, title: 'hottest ΔT', sub: 'illustrative time', subColor: COL.hot,
        xr: [1e-4, 30], yr: [0, 13.5], xlog: true,
        xticks: [{ v: 1e-3, l: '1 ms' }, { v: 1e-2, l: '10 ms' }, { v: 0.1, l: '0.1 s' }, { v: 1, l: '1 s' }, { v: 10, l: '10 s' }],
        yticks: [0, 4, 8, 12].map((v) => ({ v })), ylabel: 'K',
        hlines: [{ v: steady, color: COL.dim, label: `steady ${fmt(steady)} K` }],
        series: [{ pts: series(xs, st.map((s) => s.max_rise_k)), color: COL.hot, upto: tp, glow: 6 }],
        cursors: t >= TL.heatT0 ? [{ x: Math.max(tp, 1e-4), y: statAt(t, 'max'), color: COL.hot, label: `${fmt(statAt(t, 'max'))} K` }] : [] });
      const [x2, y2, w2, h2] = slot('tl', 440, 250);
      const top = statAt(t, 'top') * 1e3, bot = statAt(t, 'bot') * 1e3;
      hud.chart({ x: x2, y: y2, w: w2, h: h2, a, title: 'heat leaving the faces', sub: 'mW',
        xr: [1e-4, 30], yr: [0, 16.5], xlog: true,
        xticks: [{ v: 1e-3, l: '1 ms' }, { v: 1e-2, l: '10 ms' }, { v: 0.1, l: '0.1 s' }, { v: 1, l: '1 s' }, { v: 10, l: '10 s' }],
        yticks: [0, 5, 10].map((v) => ({ v })),
        hlines: [{ v: 13, color: COL.hot, label: 'input 13 mW' }],
        series: [
          { pts: series(xs, st.map((s) => (s.top_w + s.bottom_w) * 1e3)), color: 'rgba(255,255,255,0.55)', upto: tp, w: 1.2, dash: [3, 3] },
          { pts: series(xs, st.map((s) => s.top_w * 1e3)), color: COL.top, upto: tp },
          { pts: series(xs, st.map((s) => s.bottom_w * 1e3)), color: COL.bottom, upto: tp }],
        legend: [{ color: COL.top, label: 'top' }, { color: COL.bottom, label: 'bottom' }, { color: 'rgba(255,255,255,0.55)', label: 'sum', dash: [3, 3] }],
        cursors: t >= TL.heatT0 ? [{ x: Math.max(tp, 1e-4), y: top, color: COL.top }, { x: Math.max(tp, 1e-4), y: bot, color: COL.bottom, label: `${fmt(top + bot)} mW out` }] : [] });
      void now;
    }
    const aFlow = pulse(t, 25.0, 25.8, 29.4, 30.2) * show;
    if (aFlow > 0) {
      const [ax, ay] = project(chip1.group, 0.12, 0.2, 0.42);
      hud.label('heat flow', ax, ay, -170, 90, aFlow, { sub: 'streaks follow q = −k∇T', px: 16 });
    }
  }

  // ---------------- 3 · Inside: profile panel, probe lines, hot spot marker, section position
  {
    const a = pulse(t, 36.0, 37.0, 45.0, 45.8) * show;
    if (a > 0) {
      const hot = M.sweep.stats[0].profile_hot, cool = M.sweep.stats[0].profile_cool;
      const reveal = 0.55 * ramp(t, 36.4, 38.4) + 0.0001;
      const [x, y, w, hh] = slot('tr', 400, 330);
      const lo = Math.floor(Math.min(...cool) - 0.4), hi = Math.ceil(Math.max(...hot) + 0.3);
      const map = hud.chart({ x, y, w, h: hh, a, title: 'ΔT along z', sub: 'centre h',
        xr: [lo, hi], yr: [0, LZ], padL: 54,
        xticks: Array.from({ length: hi - lo + 1 }, (_, i) => ({ v: lo + i })), xlabel: 'K',
        yticks: [0, 0.1, 0.15, 0.3, 0.55].map((v) => ({ v, l: v.toFixed(2) })), ylabel: 'z (mm)',
        bands: [{ axis: 'y', v0: 0.10, v1: 0.15, color: 'rgba(255,150,60,0.12)', label: 'power layer', labelColor: COL.hot, labelLeft: true },
          { axis: 'y', v0: 0.0, v1: 0.10, color: 'rgba(120,160,255,0.08)', label: 'k = 20', labelColor: COL.cool, labelLeft: true }],
        series: [
          { pts: PZ.map((z, i) => [cool[i], z]).filter((p) => p[1] <= reveal), color: COL.cool, w: 2 },
          { pts: PZ.map((z, i) => [hot[i], z]).filter((p) => p[1] <= reveal), color: COL.hot, w: 2.2, glow: 6 }],
        legend: [{ color: COL.hot, label: 'hot spot' }, { color: COL.cool, label: 'cool spot' }], legendAt: 'tr' });
      void map;
      // Probe lines in 3D.
      const aP = pulse(t, 37.6, 38.6, 44.6, 45.4) * show;
      const c = hud.c;
      const probe = (xy, color, txt) => {
        const p0 = project(chip1.group, xy[0], xy[1], 0), p1 = project(chip1.group, xy[0], xy[1], LZ);
        c.save(); c.globalAlpha = aP; c.strokeStyle = color; c.lineWidth = 1.6 * P; c.setLineDash([5 * P, 4 * P]);
        c.shadowColor = color; c.shadowBlur = 8 * P;
        c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(p1[0], p1[1]); c.stroke(); c.restore();
        hud.text(txt, p1[0], p1[1] - 12 * P, { px: 13, color, align: 'center', a: aP, mono: true, back: true });
      };
      probe([HOT[0], HOT[1]], COL.hot, 'hot spot');
      probe(M.cool_xy_mm, COL.cool, 'cool spot');
    }
    const aSec = pulse(t, 35.6, 36.4, 44.0, 44.8) * show;
    if (aSec > 0) {
      const [sx, sy] = project(chip1.group, state.cutX, 0.0, LZ + 0.02);
      hud.text(`section  x = ${fmt(clamp(state.cutX, 0, 1), 2)} mm`, sx, sy - 14 * P, { px: 15, align: 'center', a: aSec, mono: true, back: true });
    }
    const aHot = pulse(t, 41.2, 42.0, 44.4, 45.2) * show;
    if (aHot > 0) {
      const [hx, hy] = project(chip1.group, HOT[0], HOT[1], HOT[2]);
      const c = hud.c;
      c.save(); c.globalAlpha = aHot; c.strokeStyle = '#fff'; c.lineWidth = 1.5 * P; c.shadowColor = COL.hot; c.shadowBlur = 12 * P;
      c.beginPath(); c.arc(hx, hy, 9 * P, 0, Math.PI * 2); c.stroke(); c.restore();
      hud.label(`${fmt(CENTRE.max_rise_k)} K`, hx + 9 * P, hy, 120, -70, aHot, { px: 22, sub: 'hottest point', color: '#fff' });
    }
  }

  // ---------------- 4 · Cooling sweep
  {
    const a = pulse(t, TL.sweep0 - 1.2, TL.sweep0, TL.sweep1 + 0.4, TL.sweep1 + 1.6) * show;
    if (a > 0) {
      const x = clamp(sweepIndex(t), 0, SEQ.sweep.n - 1);
      const st = M.sweep.stats;
      const maxs = st.map((s) => s.max_rise_k), tops = st.map((s) => s.top_w * 1e3), bots = st.map((s) => s.bottom_w * 1e3);
      const wpIdx = [0]; M.sweep.steps_per_segment.reduce((acc, n) => { wpIdx.push(acc + n); return acc + n; }, 0);
      const wpTicks = wpIdx.map((v) => ({ v, l: ' ' }));
      const curMax = statAt(t, 'max'), curTop = statAt(t, 'top') * 1e3, curBot = statAt(t, 'bot') * 1e3;
      const [x1, y1, w1, h1] = slot('tr', 440, 250);
      const m1 = hud.chart({ x: x1, y: y1, w: w1, h: h1, a, title: 'hottest ΔT along the h path', sub: 'K',
        xr: [0, SEQ.sweep.n - 1], yr: [6, 24], xticks: wpTicks, yticks: [8, 12, 16, 20, 24].map((v) => ({ v })),
        hlines: [{ v: ISO1, color: 'rgba(255,170,100,0.7)', label: `hot zone ${ISO1} K`, left: true }],
        series: [{ pts: series(pathX, maxs), color: 'rgba(255,190,120,0.35)', w: 1.4 }, { pts: series(pathX, maxs), color: COL.hot, upto: x, glow: 6 }],
        cursors: [{ x, y: curMax, color: COL.hot, label: `${fmt(curMax)} K` }] });
      // corner dots on the x axis, coloured like the inset corners
      if (m1) wpIdx.forEach((i) => {
        const [r, g, b] = lutCss(maxs[i] / SCALE1);
        const c = hud.c; c.save(); c.globalAlpha = a; c.fillStyle = `rgb(${r},${g},${b})`;
        c.beginPath(); c.arc(m1.X(i), m1.B + 12 * P, 4 * P, 0, Math.PI * 2); c.fill(); c.restore();
      });
      const [x2, y2, w2, h2] = slot('tl', 440, 250);
      hud.chart({ x: x2, y: y2, w: w2, h: h2, a, title: 'heat out of each face', sub: 'mW',
        xr: [0, SEQ.sweep.n - 1], yr: [0, 13], xticks: wpTicks, yticks: [0, 5, 10].map((v) => ({ v })),
        hlines: [{ v: 6.5, color: COL.faint, label: 'half', left: true }],
        series: [{ pts: series(pathX, tops), color: COL.top, a: 0.3, w: 1.2 }, { pts: series(pathX, bots), color: COL.bottom, a: 0.3, w: 1.2 },
          { pts: series(pathX, tops), color: COL.top, upto: x }, { pts: series(pathX, bots), color: COL.bottom, upto: x }],
        legend: [{ color: COL.top, label: 'top' }, { color: COL.bottom, label: 'bottom' }],
        cursors: [{ x, y: curTop, color: COL.top, label: `${fmt(curTop)}`, below: curTop < curBot }, { x, y: curBot, color: COL.bottom, label: `${fmt(curBot)}`, below: curBot <= curTop }] });
      // h-box inset with readouts
      const size = 190 * P, ix = W - 96 * P - size, iy = H - inset - 70 * P - size;
      const px = (hv) => ix + hNorm(hv) * size, py = (hv) => iy + size - hNorm(hv) * size;
      const c = hud.c;
      hud.box(ix - 70 * P, iy - 128 * P, size + 136 * P, size + 186 * P, a);
      c.save(); c.globalAlpha = a;
      c.strokeStyle = 'rgba(150,185,255,0.30)'; c.lineWidth = Math.max(1, P);
      c.beginPath(); c.rect(ix, iy, size, size); c.stroke();
      for (const st2 of CORNERS) {
        const [r, g, b] = lutCss(st2.max_rise_k / SCALE1);
        const cx = px(st2.h_top), cy = py(st2.h_bot);
        const grad = c.createRadialGradient(cx, cy, 0, cx, cy, 26 * P);
        grad.addColorStop(0, `rgba(${r},${g},${b},0.85)`); grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
        c.fillStyle = grad; c.beginPath(); c.arc(cx, cy, 26 * P, 0, Math.PI * 2); c.fill();
      }
      c.strokeStyle = 'rgba(170,200,255,0.25)'; c.setLineDash([3 * P, 4 * P]);
      c.beginPath(); M.sweep.waypoints.forEach(([hx, hy], i) => (i ? c.lineTo(px(hx), py(hy)) : c.moveTo(px(hx), py(hy)))); c.stroke();
      c.setLineDash([]);
      c.strokeStyle = 'rgba(225,238,255,0.8)'; c.lineWidth = 1.6 * P;
      c.beginPath();
      for (let i = 0; i <= Math.floor(x); i++) { const [hx, hy] = M.sweep.h[i]; i ? c.lineTo(px(hx), py(hy)) : c.moveTo(px(hx), py(hy)); }
      const hh = hAt(clamp(t, TL.sweep0, TL.sweep1));
      c.lineTo(px(hh[0]), py(hh[1])); c.stroke();
      const [r, g, b] = lutCss(curMax / SCALE1);
      const grad = c.createRadialGradient(px(hh[0]), py(hh[1]), 0, px(hh[0]), py(hh[1]), 18 * P);
      grad.addColorStop(0, `rgba(${r},${g},${b},1)`); grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      c.fillStyle = grad; c.beginPath(); c.arc(px(hh[0]), py(hh[1]), 18 * P, 0, Math.PI * 2); c.fill();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(px(hh[0]), py(hh[1]), 3.6 * P, 0, Math.PI * 2); c.fill();
      c.restore();
      for (const st2 of CORNERS) {
        const right = st2.h_top > 700, up = st2.h_bot > 700;
        hud.text(`${fmt(st2.max_rise_k)} K`, px(st2.h_top) + (right ? 10 : -10) * P, py(st2.h_bot) + (up ? -14 : 18) * P,
          { px: 13, align: right ? 'left' : 'right', base: 'middle', a, mono: true, color: COL.text });
      }
      hud.text('h_top  W/(m²·K)', ix + size / 2, iy + size + 30 * P, { px: 13, align: 'center', base: 'top', a, color: COL.dim, mono: true });
      c.save(); c.translate(ix - 40 * P, iy + size / 2); c.rotate(-Math.PI / 2);
      hud.text('h_bot', 0, 0, { px: 13, align: 'center', base: 'bottom', a, color: COL.dim, mono: true }); c.restore();
      const rx = ix - 56 * P, ry = iy - 100 * P;
      hud.text(`h_top  ${hh[0].toFixed(0).padStart(4)} W/(m²·K)`, rx, ry, { px: 15, a, mono: true, color: COL.top });
      hud.text(`h_bot  ${hh[1].toFixed(0).padStart(4)} W/(m²·K)`, rx, ry + 26 * P, { px: 15, a, mono: true, color: COL.top });
      hud.text(`ΔT max ${fmt(curMax).padStart(5)} K`, rx, ry + 52 * P, { px: 15, a, mono: true, color: COL.hot, weight: 400 });
      // percentages at the plates
      const aPct = pulse(t, TL.sweep0, TL.sweep0 + 1.0, TL.sweep1, TL.sweep1 + 1.0) * show;
      const pt = Math.round(100 * curTop / (curTop + curBot));
      const [qx, qy] = project(chip1.group, 0.5, 0.0, LZ + 0.06);
      hud.text(`top cooling  ${pt}%  ·  ${fmt(curTop)} mW`, qx, qy - 16 * P, { px: 16, align: 'center', a: aPct, color: COL.top, mono: true, back: true });
      const [bx, by] = project(chip1.group, 0.5, 0.0, -0.06);
      hud.text(`bottom cooling  ${100 - pt}%  ·  ${fmt(curBot)} mW`, bx, by + 26 * P, { px: 16, align: 'center', a: aPct, color: '#8ab4ff', mono: true, back: true });
      const aZone = pulse(t, TL.sweep0 + 0.6, TL.sweep0 + 1.4, TL.sweep0 + 5.0, TL.sweep0 + 5.8) * show;
      if (aZone > 0) {
        const [zx, zy] = project(chip1.group, 0.02, 0.5, 0.22);
        hud.label('hot zone', zx, zy, -110, -40, aZone, { sub: `shell at ΔT = ${ISO1} K`, color: COL.hot });
      }
    }
  }

  // ---------------- 5 · W0 vs W1
  {
    const aPair = pulse(t, TL.pair[1] - 0.6, TL.pair[1] + 0.4, TL.pair[2] - 0.4, TL.pair[2] + 0.4) * show;
    if (aPair > 0) {
      for (const [g, txt, sub] of [[chip0.group, 'W0', 'one heat sheet · k = 0.1'], [chip1.group, 'W1', 'three layers · ten sources']]) {
        const [x, y] = project(g, 0.5, 0.5, LZ + 0.5);
        hud.text(txt, x, y, { px: 28, align: 'center', a: aPair });
        hud.text(sub, x, y + 24 * F, { px: 13, align: 'center', a: aPair, color: COL.dim, mono: true });
      }
      const [x, y, w, hh] = slot('bc', 640, 250);
      const half = (w - 24 * P) / 2;
      const p0 = W0PROF, p1 = M.sweep.stats[0].profile_hot;
      hud.chart({ x, y, w: half, h: hh, a: aPair, title: 'W0 · ΔT along z', sub: 'own scale',
        xr: [Math.floor(Math.min(...p0) * 10) / 10 - 0.05, Math.ceil(Math.max(...p0) * 10) / 10], yr: [0, LZ], padL: 54,
        xticks: [0.6, 0.9, 1.2].map((v) => ({ v, l: v.toFixed(1) })), xlabel: 'K', yticks: [0, 0.25, 0.3, 0.55].map((v) => ({ v, l: v.toFixed(2) })), ylabel: 'z (mm)',
        bands: [{ axis: 'y', v0: 0.25, v1: 0.30, color: 'rgba(255,150,60,0.14)', label: 'heat sheet', labelColor: COL.hot, labelLeft: true }],
        series: [{ pts: W0PZ.map((z, i) => [p0[i], z]), color: COL.w0, w: 2.2, glow: 6 }] });
      hud.chart({ x: x + half + 24 * P, y, w: half, h: hh, a: aPair, title: 'W1 · ΔT along z at hot spot', sub: 'own scale',
        xr: [Math.floor(Math.min(...p1)) - 0.3, Math.ceil(Math.max(...p1))], yr: [0, LZ], padL: 54,
        xticks: [9, 10, 11, 12].map((v) => ({ v })), xlabel: 'K', yticks: [0, 0.1, 0.15, 0.55].map((v) => ({ v, l: v.toFixed(2) })),
        bands: [{ axis: 'y', v0: 0.10, v1: 0.15, color: 'rgba(255,150,60,0.14)', label: 'power layer', labelColor: COL.hot, labelLeft: true }],
        series: [{ pts: PZ.map((z, i) => [p1[i], z]), color: COL.hot, w: 2.2, glow: 6 }] });
    }
  }

  // ---------------- 6 · New layout
  {
    const a = pulse(t, TL.layOut[0] - 0.6, TL.layOut[0] + 0.4, TL.layBack[1] - 0.2, TL.layBack[1] + 0.8) * show;
    if (a > 0) {
      const st = M.layout.stats, n = st.length - 1;
      const xi = layoutIndex(t), cur = statAt(t, 'max');
      const [x, y, w, hh] = slot('tr', 420, 250);
      hud.chart({ x, y, w, h: hh, a, title: 'hottest ΔT during the slide', sub: 'illustrative layout', subColor: COL.hot,
        xr: [0, n], yr: [11.5, 12.3], xticks: [{ v: 0, l: 'published' }, { v: n, l: 'spread' }],
        yticks: [11.6, 11.8, 12.0, 12.2].map((v) => ({ v, l: v.toFixed(1) })), ylabel: 'K',
        series: [{ pts: st.map((s, i) => [i, s.max_rise_k]), color: COL.hot, glow: 6 }],
        cursors: [{ x: xi, y: cur, color: '#fff', label: `${cur.toFixed(2)} K`, left: xi > n / 2 }] });
    }
  }

  // ---------------- 7 · What the PINN learns
  drawPinn(t, show, { W, H, P, F, inset, narrow, Mg });
}

function drawPinn(t, show, L) {
  const { W, H, P, F, inset, Mg } = L;
  const aCh = pulse(t, TL.pinn[1], TL.pinn[1] + 1.0, TL.pinn[2], TL.pinn[3]) * show;
  if (aCh <= 0) return;
  const isWide = wide();
  // Region for diagram and charts.
  const R = isWide ? { x: W * 0.47, y: Mg + 70 * P, w: W * 0.53 - Mg, h: H - inset - 2 * Mg - 70 * P }
    : { x: Mg, y: H * 0.46, w: W - 2 * Mg, h: H * 0.54 - inset - Mg };
  // Collocation points label.
  const aDots = pulse(t, 104.0, 104.8, 105.4, 106.0) * show;
  if (aDots > 0) {
    const [ax, ay] = project(chip0.group, 0.25, 0.1, 0.42);
    hud.label('collocation points', ax, ay, -60, -90, aDots, { sub: 'where the network is checked' });
  }
  // Network diagram.
  const aNet = pulse(t, 104.4, 105.6, 109.4, 110.4) * show;
  if (aNet > 0) {
    hud.box(R.x, R.y, R.w, R.h * 0.5, aNet);
    hud.text('parametric PINN', R.x + 16 * P, R.y + 26 * F, { px: 15, weight: 400, a: aNet });
    hud.network(R.x + 40 * P, R.y + 20 * P, R.w - 80 * P, R.h * 0.5 - 30 * P, aNet, t, {
      columns: [
        { nodes: ['z', 'h_top', 'h_bot'], label: 'inputs', color: COL.top, big: true },
        { nodes: ['•', '•', '•', '•', '⋮', '•', '•'], label: '64 · tanh', color: 'rgba(160,190,255,0.9)' },
        { nodes: ['•', '•', '•', '•', '⋮', '•', '•'], label: '64 · tanh', color: 'rgba(160,190,255,0.9)' },
        { nodes: ['•', '•', '•', '•', '⋮', '•', '•'], label: '64 · tanh', color: 'rgba(160,190,255,0.9)' },
        { nodes: ['θ'], label: 'output', color: COL.hot, big: true },
      ] });
    hud.text('W1 adds x, y', R.x + 40 * P + (R.w - 80 * P) / 10, R.y + R.h * 0.5 - 18 * P, { px: 12, align: 'center', a: aNet, color: COL.faint, mono: true });
    hud.text('θ = ΔT (K)', R.x + R.w - 40 * P - (R.w - 80 * P) / 10, R.y + R.h * 0.5 - 18 * P, { px: 12, align: 'center', a: aNet, color: COL.hot, mono: true });
    hud.text('h enters as p = k / h', R.x + 40 * P + (R.w - 80 * P) / 10, R.y + R.h * 0.5 - 36 * P, { px: 12, align: 'center', a: aNet, color: COL.faint, mono: true });
  }
  // Residual pieces at the chip.
  const aF = [106.0, 107.0, 108.0].map((t0) => pulse(t, t0, t0 + 0.8, TL.pinn[2] - 0.6, TL.pinn[2]) * show);
  {
    const [tx, ty] = project(chip0.group, 0.5, 0.5, LZ);
    hud.label('top cooling  r_top = θ + p_top θ′', tx, ty, 0.01, -64, aF[1], { color: COL.top, px: 16 });
    const [px2, py2] = project(chip0.group, 0.0, 0.5, 0.275);
    hud.label('PDE  r = κ θ″ + s', px2, py2, -40, 0, aF[0], { color: COL.pde, px: 16, sub: 's: heat sheet source' });
    const [bx, by] = project(chip0.group, 0.5, 0.5, 0);
    hud.label('bottom cooling  r_bot = θ − p_bot θ′', bx, by, 0.01, 64, aF[2], { color: '#78a8ff', px: 16 });
    const aL = pulse(t, 109.0, 109.8, TL.pinn[2] - 0.6, TL.pinn[2]) * show;
    const ly = H - inset - Mg - 10 * P;
    const lx = isWide ? Mg + 6 * P : Mg + 6 * P;
    const ly2 = isWide ? ly : 104 * P + 14 * F;
    hud.text('loss = 1 · mean r²  +  1000 · mean r_top²  +  1000 · mean r_bot²', lx, ly2, { px: 15, a: aL, mono: true });
  }
  // Training charts.
  const aC = pulse(t, 109.6, 110.6, TL.pinn[2], TL.pinn[3]) * show;
  if (aC <= 0) return;
  const xi = trainIndex(t);
  const [i0, i1, f] = split(xi, SNAPS.length);
  const s0 = SNAPS[i0], s1 = SNAPS[i1];
  const step = lerp(s0.step, s1.step, f);
  const phase = step <= ADAM_STEPS ? 'Adam' : 'L-BFGS';
  const g = 18 * P, cw = (R.w - g) / 2, ch = (R.h - g) / 2;
  const nSteps = DEMO.loss.step[DEMO.loss.step.length - 1];
  // demo tag and step readout
  hud.text('demo run · this laptop · not a study result', R.x + R.w, R.y - 16 * P, { px: 13, align: 'right', a: aC, color: COL.hot, mono: true });
  hud.text(`${phase}  step ${Math.round(step)}`, R.x, R.y - 16 * P, { px: 15, a: aC, mono: true, weight: 400 });
  // (a) θ(z): exact vs network
  const cols = ['#ffd84d', '#ff7a3d', '#c25bd6'];
  const zc = DEMO.z_curve_mm;
  const theta = DEMO.h_show.map((_, k) => s0.theta[k].map((v, i) => lerp(v, s1.theta[k][i], f)));
  hud.chart({ x: R.x, y: R.y, w: cw, h: ch, a: aC, title: 'θ(z) · exact vs network', sub: 'W0 · h 333, 667, 1000',
    xr: [0, 1.9], yr: [0, LZ], padL: 54, xticks: [0, 0.5, 1, 1.5].map((v) => ({ v, l: v.toFixed(1) })), xlabel: 'K',
    yticks: [0, 0.25, 0.3, 0.55].map((v) => ({ v, l: v.toFixed(2) })), ylabel: 'z (mm)',
    series: [
      ...DEMO.exact.map((e, k) => ({ pts: zc.map((z, i) => [e[i], z]), color: cols[k], w: 1.6, a: 0.85 })),
      ...theta.map((e, k) => ({ pts: zc.map((z, i) => [e[i], z]), color: cols[k], w: 2.2, dash: [5, 4], glow: 5 }))],
    legend: [{ color: '#ddd', label: 'exact' }, { color: '#ddd', label: 'network', dash: [5, 4] }], legendAt: 'tr' });
  // (b) loss pieces, block means over 10 Adam steps
  const smooth = (key) => {
    const out = [], st = DEMO.loss.step, v = DEMO.loss[key];
    for (let i = 0; i < st.length;) {
      if (DEMO.loss.phase[i] === 'adam') {
        let s = 0, n = 0, x = 0;
        for (let j = i; j < Math.min(i + 10, st.length) && DEMO.loss.phase[j] === 'adam'; j++) { s += v[j]; x += st[j]; n++; }
        out.push([x / n, s / n]); i += n;
      } else { out.push([st[i], v[i]]); i++; }
    }
    return out;
  };
  const LS = (DEMO._smooth ||= { pde: smooth('pde'), top: smooth('top'), bottom: smooth('bottom') });
  const all = [...LS.pde, ...LS.top, ...LS.bottom].map((p) => p[1]).filter((v) => v > 0);
  const ylo = Math.pow(10, Math.floor(Math.log10(Math.min(...all)))), yhi = Math.pow(10, Math.ceil(Math.log10(Math.max(...all))));
  const decades = [];
  for (let v = ylo; v <= yhi * 1.01; v *= 10) decades.push({ v, l: `1e${Math.round(Math.log10(v))}` });
  hud.chart({ x: R.x + cw + g, y: R.y, w: cw, h: ch, a: aC, title: 'loss pieces · mean r²', sub: 'log',
    xr: [0, nSteps], yr: [ylo, yhi], ylog: true, padL: 50,
    xticks: [0, ADAM_STEPS, nSteps].map((v) => ({ v })), yticks: decades.filter((_, i) => i % Math.ceil(decades.length / 5) === 0), xlabel: 'step',
    vlines: [{ v: ADAM_STEPS, color: COL.faint, label: 'L-BFGS' }],
    series: [{ pts: LS.pde, color: COL.pde, upto: step }, { pts: LS.top, color: COL.top, upto: step }, { pts: LS.bottom, color: '#78a8ff', upto: step }],
    legend: [{ color: COL.pde, label: 'PDE' }, { color: COL.top, label: 'top' }, { color: '#78a8ff', label: 'bottom' }],
    cursors: [{ x: step, y: interpAt(LS.pde, step), color: COL.pde }] });
  // (c) validation error
  const vs = SNAPS.map((s) => [s.step, s.val_error]);
  const cur = Math.exp(lerp(Math.log(s0.val_error), Math.log(s1.val_error), f));
  hud.chart({ x: R.x, y: R.y + ch + g, w: cw, h: ch, a: aC, title: 'validation error', sub: 'rel. L2, worst row',
    xr: [0, nSteps], yr: [3e-3, 3], ylog: true, padL: 50,
    xticks: [0, ADAM_STEPS, nSteps].map((v) => ({ v })), yticks: [1e-2, 1e-1, 1].map((v) => ({ v, l: v === 1 ? '1' : `1e${Math.round(Math.log10(v))}` })), xlabel: 'step',
    hlines: [{ v: DEMO.target, color: COL.target, label: 'target 1e-2', left: true, dash: [6, 4], a: 0.9 }],
    vlines: [{ v: ADAM_STEPS, color: COL.faint }],
    series: [{ pts: vs, color: '#ffffff', upto: step, w: 1.8, glow: 4 }],
    cursors: [{ x: step, y: cur, color: '#ffffff', label: cur.toFixed(3), left: step > nSteps * 0.6 }] });
  // (d) |r| along z, at the hottest corner
  const zr = DEMO.z_res_mm;
  const rz = s0.r_pde_abs.map((v, i) => Math.pow(10, lerp(Math.log10(v + 1e-9), Math.log10(s1.r_pde_abs[i] + 1e-9), f)));
  const aSpike = pulse(t, 119.6, 120.4, TL.pinn[2], TL.pinn[3]);
  hud.chart({ x: R.x + cw + g, y: R.y + ch + g, w: cw, h: ch, a: aC, title: 'PDE residual |r| along z', sub: 'h 333 / 333',
    xr: [0, 130], yr: [0, LZ], padL: 54,
    xticks: [0, 50, 100].map((v) => ({ v })), yticks: [0, 0.25, 0.3, 0.55].map((v) => ({ v, l: v.toFixed(2) })), ylabel: 'z (mm)', xlabel: 'K/mm²',
    hlines: [{ v: 0.25, color: COL.hot, a: 0.35 + 0.6 * aSpike, label: aSpike > 0.05 ? 'heat-sheet faces' : '' }, { v: 0.30, color: COL.hot, a: 0.35 + 0.6 * aSpike }],
    series: [{ pts: zr.map((z, i) => [rz[i], z]), color: COL.pde, w: 1.8, glow: 5 }] });
}
function interpAt(pts, x) {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (pts[i][0] >= x) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return Math.exp(lerp(Math.log(y0), Math.log(y1), (x - x0) / (x1 - x0)));
  }
  return pts[pts.length - 1][1];
}
function ex(t) { return pulse(t, ...TL.explode); }

// ------------------------------------------------------------------ entry points
window.renderAt = (seconds) => {
  const t = clamp(seconds, 0, DURATION);
  update(t);
  composer.render();
  drawOverlay(t);
  return true;
};
window.chipInfo = { duration: DURATION, fps: FPS, iso: ISO1, scale: SCALE1, chapters: CHAPTERS, renderer: (() => {
  const gl = renderer.getContext(); const e = gl.getExtension('WEBGL_debug_renderer_info');
  return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
})() };
window.chipReady = true;

if (!RENDER) {
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  let free = false, playing = true, t = 0, last = performance.now(), dragging = false;
  const bar = document.getElementById('bar'), seek = document.getElementById('seek'), play = document.getElementById('play');
  const timeEl = document.getElementById('time'), marks = document.getElementById('marks'), camBtn = document.getElementById('cam');
  bar.hidden = false;
  seek.max = String(DURATION);
  const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  for (const c of CHAPTERS) {
    const b = document.createElement('button');
    b.className = 'mark';
    b.style.left = `${(c.t / DURATION) * 100}%`;
    b.innerHTML = c.n ? `<span class="num">${c.n}</span><span class="name">${c.name}</span>` : `<span class="name">${c.name}</span>`;
    b.title = c.name;
    b.addEventListener('click', () => { t = c.t + 0.01; });
    marks.appendChild(b);
  }
  const setPlaying = (p) => { playing = p; play.classList.toggle('paused', !p); play.title = p ? 'pause (space)' : 'play (space)'; };
  play.addEventListener('click', () => setPlaying(!playing));
  seek.addEventListener('input', () => { dragging = true; t = Number(seek.value); });
  seek.addEventListener('change', () => { dragging = false; });
  camBtn.addEventListener('click', () => { free = false; camBtn.classList.remove('on'); });
  controls.addEventListener('start', () => { free = true; camBtn.classList.add('on'); });
  addEventListener('keydown', (e) => {
    if (e.code === 'Space') { e.preventDefault(); setPlaying(!playing); }
    if (e.key === 'c') { free = false; camBtn.classList.remove('on'); }
    if (e.key === 'ArrowRight') t = Math.min(DURATION, t + 5);
    if (e.key === 'ArrowLeft') t = Math.max(0, t - 5);
  });
  const loop = () => {
    requestAnimationFrame(loop);
    const now = performance.now();
    if (playing && !dragging) t += (now - last) / 1000;
    last = now;
    if (t >= DURATION) t = 0;
    state.inset = bar.offsetHeight;
    const target = update(t, free);
    if (!free && target) controls.target.copy(target);
    if (free) controls.update();
    composer.render();
    drawOverlay(t);
    if (!dragging) seek.value = String(t);
    timeEl.textContent = `${mmss(t)} / ${mmss(DURATION)}`;
    for (const [i, m] of [...marks.children].entries()) m.classList.toggle('on', t >= CHAPTERS[i].t && (i === CHAPTERS.length - 1 || t < CHAPTERS[i + 1].t));
  };
  setPlaying(true);
  loop();
}
