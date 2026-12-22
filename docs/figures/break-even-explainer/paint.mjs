// Draws the film. Every frame is a pure function of time, so any frame can be drawn on its own.
import fs from "node:fs";
import { createCanvas, loadImage, Path2D } from "@napi-rs/canvas";
import { C, FONTS, width, wrap } from "./lib.mjs";
import { scenes, content } from "./scenes.mjs";

export const W = 1920, H = 1080, PITCH = 2200, MOVE = 1.1, LEAD = 0.85, OPEN = 1.5, END = 4;
const icons = {};
for (const s of scenes) for (const e of s.els) for (const p of e.prims) if (p.t === "i") {
  const key = p.name + p.color;
  if (!icons[key]) icons[key] = await loadImage(Buffer.from(fs.readFileSync(`node_modules/@tabler/icons/icons/outline/${p.name}.svg`, "utf8").replace("currentColor", p.color).replace('width="24"', 'width="192"').replace('height="24"', 'height="192"')));
}

// ---- timeline ----
export function timeline(lengths) { // lengths: seconds of speech per beat, in order
  let t = OPEN, k = 0;
  const st = scenes.map((s, i) => {
    const from = i ? t : 0; if (i) t += LEAD;
    const beats = s.station.beats.map(() => { const audio = lengths[k++], b = { start: t, audio, end: t + audio + content.meta.pause_s }; t = b.end; return b; });
    if (i === scenes.length - 1) t += END;
    return { from, to: t, beats };
  });
  return { stations: st, total: t };
}

const clamp = (v) => Math.max(0, Math.min(1, v));
const out3 = (t) => 1 - (1 - t) ** 3, io = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
const back = (t) => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2;
const len = (pts) => pts.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
function along(pts, f) {
  let left = len(pts) * f; const got = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (left <= d) { const q = d ? left / d : 0; got.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * q, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * q]); return got; }
    left -= d; got.push(pts[i]);
  }
  return got;
}
function prim(g, p, f = 1) {
  g.setLineDash(p.dash ? [14, 10] : []); g.lineJoin = g.lineCap = "round";
  if (p.t === "r" || p.t === "o" || p.t === "p") {
    g.beginPath();
    if (p.t === "r") { if (f < 1) { g.rect(p.x, p.y, p.w * f, p.h); } else p.r ? g.roundRect(p.x, p.y, p.w, p.h, Math.min(p.r, p.h / 2, p.w / 2)) : g.rect(p.x, p.y, p.w, p.h); }
    else if (p.t === "o") g.ellipse(p.x + p.w / 2, p.y + p.h / 2, p.w / 2, p.h / 2, 0, 0, 7);
    else { p.pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); }
    g.fillStyle = p.fill; g.fill();
    if (p.stroke) { g.strokeStyle = p.stroke; g.lineWidth = p.sw; g.stroke(); }
  } else if (p.t === "l") {
    const pts = f < 1 ? along(p.pts, f) : p.pts;
    g.strokeStyle = g.fillStyle = p.color; g.lineWidth = p.sw;
    const [a, b] = pts.slice(-2), ang = Math.atan2(b[1] - a[1], b[0] - a[0]), s = 4 + p.sw * 2.6;
    g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
    g.stroke();
    if (p.arrow) { g.setLineDash([]); g.beginPath(); g.moveTo(b[0] + 2 * Math.cos(ang), b[1] + 2 * Math.sin(ang)); for (const d of [2.6, -2.6]) g.lineTo(b[0] + s * 1.25 * Math.cos(ang + d), b[1] + s * 1.25 * Math.sin(ang + d)); g.closePath(); g.fill(); }
  } else if (p.t === "i") g.drawImage(icons[p.name + p.color], p.x, p.y, p.size, p.size);
  else if (p.t === "t") {
    g.font = `${p.size}px ${FONTS[p.font]}`; g.fillStyle = p.color; g.textAlign = { l: "left", c: "center", r: "right" }[p.align]; g.textBaseline = "alphabetic";
    const lh = p.size * 1.25, top = p.va === "t" ? p.y : p.y + (p.h - p.lines.length * lh) / 2, x = p.align === "c" ? p.x + p.w / 2 : p.align === "r" ? p.x + p.w : p.x;
    p.lines.forEach((l, i) => g.fillText(l, x, top + i * lh + p.size * 0.97));
  } else if (p.t === "c") {
    g.font = `${p.size}px ${FONTS.c}`; g.textAlign = "left"; g.textBaseline = "alphabetic"; const cw = p.size * 0.6, by = p.y + p.h * 0.74;
    g.fillStyle = C.soft; g.fillText(p.no.padStart(3), p.x, by); let x = p.x + cw * 4.5;
    for (const r of p.runs) { g.fillStyle = r.color; for (const ch of r.s) { if (ch !== " ") g.fillText(ch, x, by); x += cw; } } // one by one: no joined signs
  }
}
function box(e) {
  if (e.box) return e.box;
  const xs = [], ys = [];
  for (const p of e.prims) { if (p.pts) p.pts.forEach(([x, y]) => (xs.push(x), ys.push(y))); else { xs.push(p.x, p.x + (p.w ?? p.size)); ys.push(p.y, p.y + (p.h ?? p.size)); } }
  return (e.box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]);
}
export { box };

function element(g, e, beats, t) {
  let f = 1, a = 1, k = 1;
  if (e.b) {
    const bt = beats[e.b - 1], t0 = bt.start + (e.f !== undefined ? e.f * bt.audio : e.d);
    if (t < t0) return;
    if (e.fx === "flow") {
      let q = (t - t0) / e.dur;
      if (e.loop) { if (t > bt.end - 0.3 && ((t - t0) % e.loop) / e.dur > 1) return; if (t - ((t - t0) % e.loop) > bt.end - e.dur) return; q = ((t - t0) % e.loop) / e.dur; }
      if (q > 1) return;
      const [x, y] = along(e.path, q).at(-1); prim(g, { ...e.prims[0], x: x - e.prims[0].w / 2, y: y - e.prims[0].h / 2 }); return;
    }
    if (e.fx === "pop") { const q = clamp((t - t0) / 0.45); k = 0.8 + 0.2 * back(q); a = clamp(q * 2.5); }
    if (e.fx === "fade") a = clamp((t - t0) / 0.35);
    if (e.fx === "draw") f = io(clamp((t - t0) / 0.6));
    if (e.out) a *= 1 - clamp((t - beats[e.out - 1].start) / 0.25);
  } else if (e.fx === "flow") return;
  if (a <= 0 || f <= 0) return;
  const [x0, y0, x1, y1] = box(e), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  g.save();
  if (k !== 1 || e.rot) { g.translate(cx, cy); g.rotate(((e.rot ?? 0) * Math.PI) / 180); g.scale(k, k); g.translate(-cx, -cy); }
  if (a < 1) { g.globalAlpha = a; }
  for (const p of e.prims) prim(g, p, f);
  g.restore();
}

export const backdrop = (g, w, h, ox = 0) => { g.fillStyle = C.bg; g.fillRect(0, 0, w, h); g.fillStyle = C.shade; for (let x = ((24 - ox) % 48 + 48) % 48; x < w; x += 48) for (let y = 24; y < h; y += 48) { g.beginPath(); g.ellipse(x, y, 2.5, 2.5, 0, 0, 7); g.fill(); } };
export const rail = (g, x0, x1) => { g.strokeStyle = C.shade; g.lineWidth = 3; g.lineCap = "butt"; g.setLineDash([]); g.beginPath(); for (let x = Math.floor(x0 / 24) * 24; x < x1; x += 24) { g.moveTo(x, 72); g.lineTo(x + 20, 52); } g.stroke(); g.strokeStyle = C.ink; g.beginPath(); for (const y of [52, 72]) { g.moveTo(x0, y); g.lineTo(x1, y); } g.stroke(); };
export const plaqueW = (title) => Math.max(330, Math.ceil(width(title, 28, "b") / 0.92) + 100);
export function plaque(g, id, title) {
  const w = plaqueW(title), x = 960 - w / 2;
  prim(g, { t: "r", x: x + 6, y: 41, w, h: 54, r: 27, fill: C.shade }); prim(g, { t: "r", x, y: 35, w, h: 54, r: 27, fill: C.yellow, stroke: C.ink, sw: 3 });
  prim(g, { t: "o", x: x + 7, y: 42, w: 40, h: 40, fill: C.paper, stroke: C.ink, sw: 3 });
  prim(g, { t: "t", x: x + 7, y: 42, w: 40, h: 40, size: 20, font: "b", color: C.ink, align: "c", lines: [String(+id)] });
  prim(g, { t: "t", x: x + 54, y: 35, w: w - 74, h: 54, size: 28, font: "b", color: C.ink, align: "c", lines: [title] });
}
export function captionBox(c) {
  let lines = [c]; if (width(c, 33) > 1580) { const w = c.split(" "); let best = null; for (let i = 1; i < w.length; i++) { const l = [w.slice(0, i).join(" "), w.slice(i).join(" ")], m = Math.max(...l.map((s) => width(s, 33))); if (!best || m < best[0]) best = [m, l]; } lines = best[1]; }
  const w = Math.min(1680, Math.max(...lines.map((l) => width(l, 33))) + 90), h = lines.length * 44 + 30;
  return { lines, x: 960 - w / 2, y: 1058 - h, w, h };
}
const captions = {};
export function frame(g, tl, t) {
  const n = tl.stations.length; let i = tl.stations.findIndex((s) => t < s.to); if (i < 0) i = n - 1;
  const st = tl.stations[i], m = i ? clamp((t - st.from) / MOVE) : 1, e = io(m);
  const next = tl.stations[i + 1];
  const drift = (s, tt) => -15 + 30 * clamp((tt - s.from) / (s.to - s.from));
  const cam = i && m < 1 ? (i - 1) * PITCH + drift(tl.stations[i - 1], st.from) + (PITCH + drift(st, t) - drift(tl.stations[i - 1], st.from)) * e : i * PITCH + drift(st, t);
  const z = 1 - 0.06 * Math.sin(Math.PI * m) * (m < 1 ? 1 : 0);
  backdrop(g, W, H, cam);
  g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2 - cam, -H / 2);
  rail(g, cam - 100, cam + W + 100);
  for (const j of m < 1 ? [i - 1, i] : [i]) {
    g.save(); g.translate(j * PITCH, 0);
    if (j || t >= 1) { g.globalAlpha = j ? 1 : clamp((t - 1) / 0.35); plaque(g, content.stations[j].id, content.stations[j].title); g.globalAlpha = 1; }
    for (const el of scenes[j].els) element(g, el, tl.stations[j].beats, t);
    g.restore();
  }
  g.restore();
  // The caption is fixed to the screen.
  const bi = st.beats.findIndex((b) => t >= b.start - 0.05 && t < b.end - 0.05);
  if (bi >= 0) {
    const b = st.beats[bi], c = content.stations[i].beats[bi].c, cb = (captions[c] ??= captionBox(c)), a = Math.min(clamp((t - b.start + 0.05) / 0.3), clamp((b.end - 0.05 - t) / 0.2));
    g.save(); g.globalAlpha = a; g.translate(0, 10 * (1 - out3(clamp((t - b.start + 0.05) / 0.3))));
    prim(g, { t: "r", ...cb, r: 18, fill: C.paper, stroke: C.ink, sw: 3 }); prim(g, { t: "t", ...cb, size: 33, font: "m", color: C.ink, align: "c", lines: cb.lines });
    g.restore();
  }
  const fade = Math.max(1 - t / 0.5, (t - (tl.total - 1)) / 1);
  if (fade > 0) { g.globalAlpha = clamp(fade); g.fillStyle = C.bg; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
}
