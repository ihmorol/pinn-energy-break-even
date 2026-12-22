// Drawing vocabulary shared by the video and the deck. A scene is a list of elements, an element is a list of
// primitives in 1920x1080 pixels, plus the beat it enters on. Nothing here knows which output it is for.
import fs from "node:fs";
import { createCanvas, GlobalFonts } from "@napi-rs/canvas";

export const C = { bg: "#FFF7DC", paper: "#FFFCEF", ink: "#281101", soft: "#6B5A4E", shade: "#ECDDB4", calm: "#EDF6F7",
  yellow: "#F9D656", blue: "#68CDE9", orange: "#FE7443", coral: "#F0787A", kw: "#B3402A", num: "#1F6E86", str: "#8A5A00" };
export const FONTS = { b: "PopB", m: "PopM", c: "Mono" };
GlobalFonts.registerFromPath("fonts/Poppins_700Bold.ttf", FONTS.b);
GlobalFonts.registerFromPath("fonts/Poppins_500Medium.ttf", FONTS.m);
GlobalFonts.registerFromPath("fonts/JetBrainsMono_400Regular.ttf", FONTS.c);
const mc = createCanvas(8, 8).getContext("2d");
export const width = (s, size, font = "m") => { mc.font = `${size}px ${FONTS[font]}`; return mc.measureText(s).width; };

export const problems = [];
export const wrap = (s, size, font, w) => s.split("\n").flatMap((par) => {
  const out = []; let line = "";
  for (const word of par.split(" ")) {
    const next = line ? `${line} ${word}` : word;
    if (line && width(next, size, font) > w) { out.push(line); line = word; } else line = next;
  }
  return [...out, line];
});

// Text keeps 8% spare width, because the deck may be shown with slightly wider letters.
export function T(x, y, w, h, s, size, o = {}) {
  const { font = "m", color = C.ink, align = "l", va = "m", min = 20 } = o;
  let lines;
  for (; ; size--) {
    lines = wrap(s, size, font, w * 0.92);
    const ok = lines.length * size * 1.25 <= h + 2 && lines.every((l) => width(l, size, font) <= w * 0.92 + 1);
    if (ok) break;
    if (size <= min) { problems.push(`text does not fit: "${s}" in ${w}x${h}`); break; }
  }
  return { t: "t", x, y, w, h, s, size, font, color, align, va, lines };
}
export const R = (x, y, w, h, fill, o = {}) => ({ t: "r", x, y, w, h, fill, stroke: o.stroke === undefined ? C.ink : o.stroke, sw: o.sw ?? 3, r: o.r ?? 0, dash: o.dash });
export const O = (cx, cy, r, fill, o = {}) => ({ t: "o", x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill, stroke: o.stroke === undefined ? C.ink : o.stroke, sw: o.sw ?? 3 });
export const L = (pts, o = {}) => ({ t: "l", pts, color: o.color ?? C.ink, sw: o.sw ?? 4, dash: o.dash, arrow: o.arrow });
export const P = (pts, fill, o = {}) => ({ t: "p", pts, fill, stroke: o.stroke === undefined ? C.ink : o.stroke, sw: o.sw ?? 3 });
export const I = (name, x, y, size, color = C.ink) => {
  const f = `node_modules/@tabler/icons/icons/outline/${name}.svg`;
  if (!fs.existsSync(f)) problems.push(`no icon ${name}`);
  return { t: "i", name, x, y, size, color };
};

const mix = (hex, a) => "#" + [1, 3, 5].map((i) => Math.round(parseInt(hex.slice(i, i + 2), 16) * a + parseInt(C.bg.slice(i, i + 2), 16) * (1 - a)).toString(16).padStart(2, "0")).join("").toUpperCase();
export const dimmed = (prims, a = 0.3) => prims.map((p) => {
  const q = { ...p };
  for (const k of ["fill", "stroke", "color"]) if (q[k]) q[k] = mix(q[k], a);
  return q;
});

// ---- composite shapes ----
const on = (fill) => (fill === C.paper || fill === C.calm ? C.soft : C.ink); // grey text only on pale cards
export const panel = (x, y, w, h, fill = C.paper, o = {}) => [R(x + 9, y + 9, w, h, C.shade, { stroke: null, r: o.r ?? 16 }), R(x, y, w, h, fill, { r: 16, ...o })];
export function card(x, y, w, h, { title, note, icon, fill = C.paper, size = 32, ns = 26, stack = false }) {
  const out = panel(x, y, w, h, fill);
  if (stack) { // icon above, everything centred
    let yy = y + 20;
    if (icon) { out.push(I(icon, x + w / 2 - 34, yy, 68)); yy += 76; }
    const rest = y + h - 16 - yy, th = note ? Math.min(rest * 0.5, size * 2.6) : rest;
    out.push(T(x + 14, yy, w - 28, th, title, size, { font: "b", align: "c" }));
    if (note) out.push(T(x + 14, yy + th, w - 28, rest - th, note, ns, { color: on(fill), align: "c", va: "t" }));
    return out;
  }
  const ix = icon ? 88 : 24;
  if (icon) out.push(I(icon, x + 20, y + (note ? 22 : h / 2 - 26), 52));
  const th = note ? Math.min(64, h * 0.45) : h - 16;
  out.push(T(x + ix, y + (note ? 16 : 8), w - ix - 14, th, title, size, { font: "b" }));
  if (note) out.push(T(x + ix, y + 16 + th, w - ix - 14, h - th - 28, note, ns, { color: on(fill), va: "t" }));
  return out;
}
export const chipW = (s, size = 26) => Math.ceil(width(s, size, "m") / 0.92 + 44);
export function chip(x, y, s, fill = C.paper, o = {}) { // x is the left edge, or the centre with o.mid
  const size = o.size ?? 26, w = o.w ?? chipW(s, size), h = o.h ?? 50, x0 = o.mid ? x - w / 2 : x;
  return [R(x0, y, w, h, fill, { r: h / 2 }), T(x0 + 12, y, w - 24, h, s, size, { align: "c" })];
}
export function stamp(cx, cy, s, fill = C.yellow, size = 34) {
  const w = width(s, size, "b") / 0.92 + 60, h = size * 2;
  return [R(cx - w / 2 + 7, cy - h / 2 + 7, w, h, C.shade, { stroke: null, r: 10 }), R(cx - w / 2, cy - h / 2, w, h, fill, { r: 10 }), T(cx - w / 2, cy - h / 2, w, h, s, size, { font: "b", align: "c" })];
}
export const big = (x, y, w, h, n, label, fill = C.paper) => [...panel(x, y, w, h, fill), T(x + 12, y + 14, w - 24, h * 0.55, n, 72, { font: "b", align: "c" }), T(x + 16, y + h * 0.6, w - 32, h * 0.36, label, 28, { color: on(fill), align: "c", va: "t" })];
export const mark = (cx, cy, ok, r = 34) => [O(cx, cy, r, ok ? C.blue : C.coral), I(ok ? "check" : "x", cx - r * 0.7, cy - r * 0.7, r * 1.4)];
export const arrow = (x1, y1, x2, y2, o = {}) => [L([[x1, y1], [x2, y2]], { arrow: true, ...o })];
export const curve = (f, a, b, n = 40) => Array.from({ length: n + 1 }, (_, i) => f(a + ((b - a) * i) / n));

export class Scene {
  constructor(station) { this.station = station; this.els = []; }
  // b: beat it enters on (1-based, 0 = already there). d: seconds after the click. f: video only, share of the beat.
  // fx: pop, fade, draw, none. out: beat it leaves on. rot: degrees.
  add(name, b, prims, o = {}) {
    if (this.els.some((e) => e.name === name)) problems.push(`${this.station.id}: two elements named ${name}`);
    this.els.push({ name, b, prims: prims.flat(Infinity), fx: "pop", d: 0, ...o });
    return this;
  }
  // A faded version from the start, and the solid one on beat b.
  wake(name, b, prims, o = {}) {
    prims = prims.flat(Infinity);
    this.add(`${name} (dim)`, o.from ?? 0, dimmed(prims), { fx: "fade" });
    return this.add(name, b, prims, { fx: "fade", ...o });
  }
  // A dot that travels along pts, then disappears.
  flow(name, b, pts, o = {}) { this.els.push({ name, b, d: 0.3, dur: 1.2, r: 13, fill: C.yellow, ...o, path: pts, prims: [O(pts[0][0], pts[0][1], o.r ?? 13, o.fill ?? C.yellow)], fx: "flow" }); return this; }
}

// ---- code window ----
const KW = /^(def|while|for|in|if|elif|else|return|raise|lambda|not|and|or|is|with|None|True|False|import|from|zip|range|sum|float|bool|len|enumerate)$/;
export function tokens(line) {
  const out = [], re = /(#.*$)|(f?"[^"]*")|([A-Za-z_]\w*)|(\d[\w.]*)|(\s+|.)/g;
  for (const m of line.matchAll(re)) {
    const color = m[1] ? C.soft : m[2] ? C.str : m[3] && KW.test(m[3]) ? C.kw : m[4] ? C.num : C.ink;
    const last = out.at(-1);
    if (last && last.color === color) last.s += m[0]; else out.push({ s: m[0], color });
  }
  return out;
}
export function codeWindow(scene, name, b, file, source, blocks, beats, o = {}) {
  const x = o.x ?? 90, y = o.y ?? 112, w = o.w ?? 1740, maxH = o.maxH ?? 450;
  const rows = [];
  blocks.forEach(([lo, hi], k) => { if (k) rows.push([null, "…"]); for (let n = lo; n <= hi; n++) rows.push([n, source[n - 1]]); });
  const cut = Math.min(...rows.filter((r) => r[0] && r[1].trim()).map((r) => r[1].match(/^ */)[0].length));
  rows.forEach((r) => { if (r[0]) r[1] = r[1].slice(cut); });
  const longest = Math.max(...rows.map((r) => r[1].length));
  const size = Math.min(28, Math.floor((w - 130) / 0.92 / 0.6 / longest * 0.92), Math.floor((maxH - 74) / rows.length / 1.32));
  if (size < 20) problems.push(`${scene.station.id} ${name}: code is only ${size} px, ${rows.length} rows, longest ${longest}`);
  const lh = size * 1.32, h = Math.max(o.minH ?? 0, 46 + 16 + rows.length * lh + 12), ty = (i) => y + 46 + 14 + i * lh;
  const win = [R(x + 9, y + 9, w, h, C.shade, { stroke: null, r: 14 }), R(x, y, w, h, C.paper, { r: 14 }), R(x, y, w, 46, C.ink, { r: 14 }), R(x, y + 24, w, 22, C.ink, { stroke: null }),
    ...[C.coral, C.yellow, C.blue].map((c, i) => O(x + 30 + i * 32, y + 23, 9, c, { stroke: null })), T(x + 140, y, w - 200, 46, file, 24, { font: "c", color: C.paper })];
  scene.add(name, b, win, { fx: b ? "fade" : "none" });
  beats.forEach((hl, k) => {
    if (!hl?.length) return;
    const idx = rows.map((r, i) => (hl.includes(r[0]) ? i : -1)).filter((i) => i >= 0);
    if (!idx.length) return;
    const prims = idx.flatMap((i) => [R(x + 6, ty(i) - 1, w - 12, lh, C.yellow, { stroke: null }), R(x + 6, ty(i) - 1, 9, lh, C.coral, { stroke: null })]);
    const next = beats.findIndex((v, j) => j > k);
    scene.add(`Highlight lines ${hl.join(", ")}`, k + 1, prims, { fx: "fade", out: next > 0 && (o.last === undefined || k + 1 < o.last) ? k + 2 : undefined });
  });
  scene.add(`${name} text`, b, rows.map(([n, s], i) => ({ t: "c", x: x + 24, y: ty(i), w: w - 40, h: lh, size, no: n === null ? "" : String(n), runs: tokens(s) })), { fx: b ? "fade" : "none" });
  return y + h;
}
