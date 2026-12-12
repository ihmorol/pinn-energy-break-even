// 2D overlay for the chip film: panels with small charts, 3D-anchored labels, chapter tags, the colour bar,
// the h-box inset and the network diagram. Everything is drawn again each frame from data, so it is deterministic.
export const FONT = '"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';
export const MONO = '"IBM Plex Mono", "DejaVu Sans Mono", monospace';
export const COL = {
  text: 'rgba(226,236,255,0.95)', dim: 'rgba(172,192,228,0.72)', faint: 'rgba(150,175,225,0.40)',
  grid: 'rgba(150,180,240,0.13)', axis: 'rgba(160,190,240,0.42)',
  panel: 'rgba(6,10,20,0.64)', border: 'rgba(140,175,255,0.20)',
  hot: '#ffb24a', warm: '#ff7a3d', cool: '#5fd4ff', top: '#86e6ff', bottom: '#4d8cff', pde: '#ffa043',
  exact: '#ffffff', w0: '#ff9b5a', target: '#7dffb0',
};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

export class Hud {
  constructor(canvas) {
    this.cv = canvas;
    this.c = canvas.getContext('2d');
  }

  // P scales sizes, F scales fonts (both in device px per design px at 1920 x 1080); inset is the bottom bar height.
  begin(P, F, inset) {
    this.W = this.cv.width; this.H = this.cv.height; this.P = P; this.F = F; this.inset = inset;
    this.c.setTransform(1, 0, 0, 1, 0, 0);
    this.c.clearRect(0, 0, this.W, this.H);
    this.c.letterSpacing = `${0.6 * F}px`;
  }

  font(px, weight = 300, mono = false) { return `${weight} ${(px * this.F).toFixed(2)}px ${mono ? MONO : FONT}`; }

  box(x, y, w, h, a = 1) {
    const c = this.c, r = 10 * this.P;
    c.save();
    c.globalAlpha *= a;
    c.fillStyle = COL.panel;
    c.strokeStyle = COL.border;
    c.lineWidth = Math.max(1, this.P);
    c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); c.stroke();
    c.restore();
  }

  text(s, x, y, { px = 15, weight = 300, mono = false, color = COL.text, align = 'left', base = 'alphabetic', a = 1, glow = 0, back = false } = {}) {
    if (a <= 0.003 || !s) return 0;
    const c = this.c;
    c.save();
    c.globalAlpha *= a;
    c.font = this.font(px, weight, mono);
    if (back) {
      const w = c.measureText(s).width, hpx = px * this.F, P = this.P;
      const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
      const yc = base === 'middle' ? y : base === 'top' ? y + hpx * 0.55 : y - hpx * 0.35;
      c.fillStyle = 'rgba(4,7,15,0.62)';
      c.beginPath(); c.roundRect(x0 - 8 * P, yc - hpx * 0.75 - 2 * P, w + 16 * P, hpx * 1.5 + 4 * P, 6 * P); c.fill();
    }
    c.fillStyle = color; c.textAlign = align; c.textBaseline = base;
    if (glow) { c.shadowColor = color; c.shadowBlur = glow * this.P; }
    c.fillText(s, x, y);
    const w = c.measureText(s).width;
    c.restore();
    return w;
  }

  // A label tied to a screen point (ax, ay) with a thin leader line.
  label(s, ax, ay, dx, dy, a, { color = COL.text, px = 17, dot = true, sub = null, subColor = COL.dim } = {}) {
    if (a <= 0.003) return;
    const c = this.c, P = this.P;
    let tx = ax + dx * P;
    const ty = ay + dy * P;
    {
      // Keep the label on screen: slide it in from the edge when it would be cut.
      this.c.font = this.font(px); let w = this.c.measureText(s).width;
      if (sub) { this.c.font = this.font(px * 0.8, 300, true); w = Math.max(w, this.c.measureText(sub).width); }
      const lo = 10 * P, hi = this.W - 10 * P;
      if (dx < 0 && tx - w - 12 * P < lo) tx = lo + w + 12 * P;
      if (dx >= 0 && tx + w + 12 * P > hi) tx = hi - w - 12 * P;
    }
    c.save();
    c.globalAlpha *= a;
    c.strokeStyle = 'rgba(170,205,255,0.55)';
    c.lineWidth = Math.max(1, P);
    c.beginPath(); c.moveTo(ax, ay); c.lineTo(tx - Math.sign(dx || 1) * 6 * P, ty); c.stroke();
    if (dot) { c.fillStyle = 'rgba(225,238,255,0.95)'; c.beginPath(); c.arc(ax, ay, 2.6 * P, 0, Math.PI * 2); c.fill(); }
    c.restore();
    const align = dx >= 0 ? 'left' : 'right';
    const x = tx + Math.sign(dx || 1) * 2 * P;
    {
      c.save(); c.globalAlpha *= a;
      c.font = this.font(px); const w1 = c.measureText(s).width;
      c.font = this.font(px * 0.8, 300, true); const w2 = sub ? c.measureText(sub).width : 0;
      const w = Math.max(w1, w2), hpx = px * this.F, hh = hpx * 1.4 + (sub ? 19 * this.F : 0);
      const x0 = align === 'left' ? x : x - w;
      c.fillStyle = 'rgba(4,7,15,0.58)';
      c.beginPath(); c.roundRect(x0 - 8 * P, ty - hpx * 0.75, w + 16 * P, hh + 4 * P, 6 * P); c.fill();
      c.restore();
    }
    this.text(s, x, ty, { px, color, align, base: 'middle', a });
    if (sub) this.text(sub, x, ty + 19 * this.F, { px: px * 0.8, color: subColor, align, base: 'middle', a, mono: true });
  }

  chapter(n, name, a) {
    if (a <= 0.003) return;
    const P = this.P, x = 46 * P, y = 58 * P;
    const w = this.text(`${n}`, x, y, { px: 28, weight: 300, mono: true, color: COL.hot, a, glow: 10 });
    this.text('·', x + w + 10 * P, y, { px: 28, color: COL.dim, a });
    this.text(name, x + w + 30 * P, y, { px: 28, weight: 300, a });
    const c = this.c;
    c.save(); c.globalAlpha *= a * 0.6;
    const g = c.createLinearGradient(x, 0, x + 360 * P, 0);
    g.addColorStop(0, 'rgba(255,178,74,0.8)'); g.addColorStop(1, 'rgba(255,178,74,0)');
    c.fillStyle = g; c.fillRect(x, y + 14 * P, 360 * P, Math.max(1, 1.2 * P));
    c.restore();
  }

  // Generic chart inside a panel. Values are mapped with optional log axes.
  chart(o) {
    const c = this.c, P = this.P, F = this.F;
    if (o.a <= 0.003) return;
    c.save();
    c.globalAlpha *= o.a;
    this.box(o.x, o.y, o.w, o.h);
    this.text(o.title, o.x + 14 * P, o.y + 24 * F + 2 * P, { px: 15, weight: 400 });
    if (o.sub) this.text(o.sub, o.x + o.w - 14 * P, o.y + 24 * F + 2 * P, { px: 12, color: o.subColor || COL.dim, align: 'right', mono: true });
    const L = o.x + (o.padL ?? 50) * P, R = o.x + o.w - (o.padR ?? 16) * P;
    const T = o.y + (34 + (o.padT ?? 12)) * P + 10 * (F - P), B = o.y + o.h - (o.padB ?? 34) * P - 8 * (F - P);
    const tx = (v) => (o.xlog ? Math.log10(v) : v), ty = (v) => (o.ylog ? Math.log10(v) : v);
    const X = (v) => L + (tx(v) - tx(o.xr[0])) / (tx(o.xr[1]) - tx(o.xr[0])) * (R - L);
    const Y = (v) => B - (ty(v) - ty(o.yr[0])) / (ty(o.yr[1]) - ty(o.yr[0])) * (B - T);
    o.map = { X, Y, L, R, T, B };
    // bands, grid, axes
    for (const b of o.bands || []) {
      c.fillStyle = b.color;
      if (b.axis === 'y') c.fillRect(L, Y(b.v1), R - L, Y(b.v0) - Y(b.v1));
      else c.fillRect(X(b.v0), T, X(b.v1) - X(b.v0), B - T);
      if (b.label) this.text(b.label, b.axis === 'y' ? (b.labelLeft ? L + 6 * P : R - 4 * P) : X(b.v1) - 4 * P, b.axis === 'y' ? Y(b.v1) - 4 * P : T + 12 * F, { px: 11, color: b.labelColor || COL.dim, align: b.labelLeft ? 'left' : 'right', mono: true });
    }
    c.lineWidth = Math.max(1, P);
    c.strokeStyle = COL.grid;
    for (const t of o.yticks || []) { c.beginPath(); c.moveTo(L, Y(t.v)); c.lineTo(R, Y(t.v)); c.stroke(); }
    for (const t of o.xticks || []) { c.beginPath(); c.moveTo(X(t.v), T); c.lineTo(X(t.v), B); c.stroke(); }
    c.strokeStyle = COL.axis;
    c.beginPath(); c.moveTo(L, T); c.lineTo(L, B); c.lineTo(R, B); c.stroke();
    for (const t of o.yticks || []) this.text(t.l ?? String(t.v), L - 6 * P, Y(t.v), { px: 11, color: COL.dim, align: 'right', base: 'middle', mono: true });
    for (const t of o.xticks || []) this.text(t.l ?? String(t.v), X(t.v), B + 6 * P, { px: 11, color: COL.dim, align: 'center', base: 'top', mono: true });
    if (o.xlabel) this.text(o.xlabel, R, o.y + o.h - 7 * P, { px: 11, color: COL.dim, align: 'right', mono: true });
    if (o.ylabel) this.text(o.ylabel, L + 4 * P, T - 6 * P, { px: 11, color: COL.dim, align: 'left', mono: true });
    // reference lines
    for (const h of o.hlines || []) {
      c.save(); c.strokeStyle = h.color; c.setLineDash((h.dash || [4, 4]).map((d) => d * P)); c.globalAlpha *= h.a ?? 0.8;
      c.beginPath(); c.moveTo(L, Y(h.v)); c.lineTo(R, Y(h.v)); c.stroke(); c.restore();
      if (h.label) this.text(h.label, h.left ? L + 6 * P : R - 4 * P, Y(h.v) - 5 * P, { px: 11, color: h.color, align: h.left ? 'left' : 'right', mono: true });
    }
    for (const v of o.vlines || []) {
      c.save(); c.strokeStyle = v.color; c.setLineDash((v.dash || [3, 4]).map((d) => d * P)); c.globalAlpha *= v.a ?? 0.7;
      c.beginPath(); c.moveTo(X(v.v), T); c.lineTo(X(v.v), B); c.stroke(); c.restore();
      if (v.label) this.text(v.label, X(v.v) + 4 * P, T + 11 * F, { px: 11, color: v.color, mono: true });
    }
    // series
    c.save();
    c.beginPath(); c.rect(L, T - 2 * P, R - L, B - T + 4 * P); c.clip();
    for (const s of o.series || []) {
      if (!s.pts || s.pts.length < 2) continue;
      c.save();
      c.globalAlpha *= s.a ?? 1;
      c.strokeStyle = s.color; c.lineWidth = (s.w ?? 1.8) * P; c.lineJoin = 'round';
      if (s.dash) c.setLineDash(s.dash.map((d) => d * P));
      if (s.glow) { c.shadowColor = s.color; c.shadowBlur = s.glow * P; }
      c.beginPath();
      let started = false;
      for (const [vx, vy] of s.pts) {
        if (s.upto !== undefined && vx > s.upto) break;
        if (!(isFinite(vx) && isFinite(vy))) continue;
        const px = X(vx), py = Y(vy);
        if (started) c.lineTo(px, py); else { c.moveTo(px, py); started = true; }
      }
      c.stroke();
      c.restore();
    }
    c.restore();
    for (const k of o.cursors || []) {
      const px = X(k.x), py = Y(k.y);
      if (!(isFinite(px) && isFinite(py))) continue;
      c.save();
      c.shadowColor = k.color; c.shadowBlur = 12 * P;
      c.fillStyle = k.color; c.beginPath(); c.arc(px, py, 4.2 * P, 0, Math.PI * 2); c.fill();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(px, py, 1.8 * P, 0, Math.PI * 2); c.fill();
      c.restore();
      if (k.label) this.text(k.label, px + (k.left ? -8 : 8) * P, py + (k.below ? 18 : -8) * P, { px: 12, color: k.color, align: k.left ? 'right' : 'left', mono: true, weight: 400, back: true });
    }
    if (o.legend) {
      let lx = L + 8 * P;
      const ly = o.legendAt === 'br' ? B - 10 * F : T + 10 * F;
      if (o.legendAt === 'tr' || o.legendAt === 'br') {
        c.font = this.font(11, 300, true);
        const tot = o.legend.reduce((acc, g) => acc + 32 * P + c.measureText(g.label).width, 0);
        lx = R - tot - 4 * P;
      }
      for (const g of o.legend) {
        c.save(); c.strokeStyle = g.color; c.lineWidth = 2 * P; if (g.dash) c.setLineDash(g.dash.map((d) => d * P));
        c.beginPath(); c.moveTo(lx, ly); c.lineTo(lx + 16 * P, ly); c.stroke(); c.restore();
        lx += 20 * P + this.text(g.label, lx + 20 * P, ly, { px: 11, color: COL.dim, base: 'middle', mono: true }) + 12 * P;
      }
    }
    c.restore();
    return o.map;
  }

  colorbar(lut, scale, x, y, w, a, title = 'ΔT (K)') {
    if (a <= 0.003) return;
    const c = this.c, P = this.P, h = 6 * P;
    c.save(); c.globalAlpha *= a;
    const g = c.createLinearGradient(x, 0, x + w, 0);
    for (let i = 0; i <= 24; i++) { const [r, gg, b] = lut(i / 24); g.addColorStop(i / 24, `rgb(${r},${gg},${b})`); }
    c.fillStyle = g; c.beginPath(); c.roundRect(x, y, w, h, h / 2); c.fill();
    c.restore();
    this.text(title, x, y - 10 * P, { px: 12, color: COL.dim, a, mono: true });
    for (let v = 0; v <= scale + 1e-6; v += 5) {
      const px = x + (v / scale) * w;
      const edge = clamp((scale - v) / 1.2);  // a tick fades in as the scale grows past it
      c.save(); c.globalAlpha *= a * (0.4 + 0.6 * edge); c.fillStyle = COL.text; c.fillRect(px - 0.5 * P, y + h + 2 * P, Math.max(1, P), 5 * P); c.restore();
      this.text(String(v), px, y + h + 9 * P, { px: 12, color: COL.text, align: 'center', base: 'top', a: a * edge, mono: true });
    }
  }

  // Simple fully connected network drawing: columns of nodes with labels, edges and travelling pulses.
  network(x, y, w, h, a, t, opts) {
    if (a <= 0.003) return;
    const c = this.c, P = this.P;
    const cols = opts.columns;  // [{nodes: [labels], label, color, ghost}]
    const n = cols.length;
    const pos = cols.map((col, i) => {
      const cx = x + (i + 0.5) * w / n;
      const k = col.nodes.length;
      return col.nodes.map((_, j) => [cx, y + h * 0.18 + (j + 0.5) * (h * 0.66) / k]);
    });
    c.save(); c.globalAlpha *= a;
    // edges
    for (let i = 0; i < n - 1; i++) {
      for (const [x0, y0] of pos[i]) for (const [x1, y1] of pos[i + 1]) {
        c.strokeStyle = 'rgba(150,185,255,0.10)'; c.lineWidth = Math.max(1, 0.8 * P);
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
      }
    }
    // pulses: a few bright dots that travel left to right, deterministic in t
    c.shadowColor = COL.hot; c.shadowBlur = 8 * P;
    for (let q = 0; q < 26; q++) {
      const s = ((t * 0.55 + q * 0.6180339) % 1 + 1) % 1;
      const seg = Math.min(n - 2, Math.floor(s * (n - 1)));
      const f = s * (n - 1) - seg;
      const A = pos[seg][(q * 7) % pos[seg].length], Bp = pos[seg + 1][(q * 3 + 1) % pos[seg + 1].length];
      c.fillStyle = 'rgba(255,190,110,0.9)';
      c.beginPath(); c.arc(A[0] + (Bp[0] - A[0]) * f, A[1] + (Bp[1] - A[1]) * f, 2.2 * P, 0, Math.PI * 2); c.fill();
    }
    c.restore();
    cols.forEach((col, i) => {
      pos[i].forEach(([px, py], j) => {
        const lbl = col.nodes[j];
        c.save(); c.globalAlpha *= a * (col.ghost ? 0.35 : 1);
        c.shadowColor = col.color; c.shadowBlur = 14 * P;
        c.fillStyle = 'rgba(8,12,24,0.95)'; c.strokeStyle = col.color; c.lineWidth = 1.6 * P;
        const r = (lbl === '⋮' ? 0 : col.big ? 15 : 8) * P;
        if (r > 0) { c.beginPath(); c.arc(px, py, r, 0, Math.PI * 2); c.fill(); c.stroke(); }
        c.restore();
        if (lbl && lbl !== '•') this.text(lbl, col.big ? (i === 0 ? px - 22 * P : px + 22 * P) : px, py, { px: col.big ? 16 : 14, color: col.ghost ? COL.faint : COL.text, align: col.big ? (i === 0 ? 'right' : 'left') : 'center', base: 'middle', a, mono: true });
      });
      this.text(col.label, pos[i][0][0], y + h * 0.10, { px: 13, color: col.ghost ? COL.faint : COL.dim, align: 'center', a, mono: true });
    });
  }
}
