// The test chip W1, cut through its hottest point and opened at the heat layer. The colours are the solver temperature.
// Shape at true scale: 1 mm x 1 mm x 0.55 mm. Four guide rods carry the lifted top part.
import { chip } from "./data.mjs";

export const W = 760, H = 520;
const U = 136, YC = chip.y_cut_mm * U, X0 = -U / 2, Y0 = -YC / 2 - 6, LIFT = 74;
const PLATE = { x: -112, y: Y0 - 26, w: 224, d: YC + 78, r: 8 }, PH = 12, FH = 5, SEAT = 8;
const zAt = (mm) => SEAT + mm * U;

export function chipRig(k) {
  const P = k.fitProjection([...k.boxCorners(PLATE, -PH - FH, 0), [0, Y0, zAt(0.55) + LIFT + 14]], W, H, { pad: 24, azimuth: 62, elevation: 26 });
  const S = k.solidSvg, L = k.lineSvg, D = k.dotsSvg, at = (p) => k.iso(p, P), out = [];
  const near = (points) => [...points].sort((a, b) => k.depthOf([...a, 0], P) - k.depthOf([...b, 0], P));
  // One path per colour level, so thousands of cells stay a small file.
  const field = (levels, cell) => {
    const paths = chip.colours.map(() => "");
    levels.forEach((column, i) => column.forEach((level, j) => { const c = cell(i, j); if (c) paths[level] += k.pathOf(c.map(at), true); }));
    return paths.map((d, i) => (d ? `<path d="${d}" style="fill:${chip.colours[i]};stroke:${chip.colours[i]};stroke-width:.7"/>` : "")).join("");
  };
  const x = (i, n) => X0 + (i / n) * U, nx = chip.cut.length, z = chip.z_mm, front = Y0 + YC;
  const cut = (from, to) => field(chip.cut, (i, j) => (j >= from && j < to ? [[x(i, nx), front, zAt(z[j])], [x(i + 1, nx), front, zAt(z[j])], [x(i + 1, nx), front, zAt(z[j + 1])], [x(i, nx), front, zAt(z[j + 1])]] : null));
  const block = (z0, z1) => S(k.slabOf({ x: X0, y: Y0, w: U, d: YC, r: 0 }, zAt(z0), (z1 - z0) * U, P, 1), { tone: "hi", crease: "mid" });
  const seam = (mm) => L(k.pathOf([[X0, front, zAt(mm)], [X0 + U, front, zAt(mm)], [X0 + U, Y0, zAt(mm)]].map(at)), { tone: "hi" });

  // Base: feet, plate, corner screws, a colour scale.
  out.push(`<path class="iso-halo" d="${k.haloOf(PLATE, -PH - FH, PH, P)}"/>`);
  for (const [a, b] of near(k.corners(PLATE, 20))) out.push(S(k.cylinder(a, b, 7, -PH - FH, 1.6, P, 28), { tone: "lo" }), S(k.cylinder(a, b, 5.4, -PH - FH + 1.6, FH - 1.6, P, 28), { tone: "mid" }));
  out.push(S(k.slabOf(PLATE, -PH, PH, P, 8, 1.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(PLATE, 4), 0, P), { tone: "faint" }));
  for (const [a, b] of k.corners(PLATE, 10)) out.push(L(k.ring(a, b, 2.2, 0, P, 14), { tone: "lo" }), D([at([a, b, 0])], { size: 0.5 }));
  const bar = { x: -70, y: PLATE.y + PLATE.d - 21, w: 140, d: 9, r: 1 }, n = chip.colours.length;
  out.push(S(k.slabOf(k.insetPlan(bar, -2), 0, 1.6, P, 3), { tone: "mid", crease: "none" }));
  out.push(chip.colours.map((c, i) => `<path d="${k.pathOf([[bar.x + (i / n) * bar.w, bar.y], [bar.x + ((i + 1) / n) * bar.w, bar.y], [bar.x + ((i + 1) / n) * bar.w, bar.y + bar.d], [bar.x + (i / n) * bar.w, bar.y + bar.d]].map(([a, b]) => at([a, b, 1.6])), true)}" style="fill:${c};stroke:${c};stroke-width:.6"/>`).join(""));
  const text = (a, b, words, anchor) => k.faceTextSvg(k.topMatrix([a, b, 0], 0, P), words, { size: 7, tone: "hi", anchor });
  out.push(text(bar.x - 5, bar.y + 7.6, `${chip.low_k.toFixed(1)} K`, "end"), text(bar.x + bar.w + 5, bar.y + 7.6, `${chip.high_k.toFixed(1)} K`, "start"));

  // Seat, guide rods and the crosshead that carries the top part.
  const seat = { x: X0 - 6, y: Y0 - 5, w: U + 12, d: YC + 10, r: 2 };
  out.push(S(k.slabOf(seat, 0, SEAT, P, 4, 0.8), { tone: "mid" }));
  const rods = [[X0 - 20, Y0 + 4], [X0 + U + 20, Y0 + 4], [X0 - 20, front - 4], [X0 + U + 20, front - 4]], topOf = zAt(0.55) + LIFT + 8;
  const rod = ([a, b]) => S(k.cylinder(a, b, 6.4, 0, 4, P, 26, 0.6), { tone: "mid" }) + D([0, 1, 2, 3].map((i) => at([a + 4.4 * Math.cos(i * Math.PI / 2 + 0.7), b + 4.4 * Math.sin(i * Math.PI / 2 + 0.7), 4])), { size: 0.4 })
    + S(k.cylinder(a, b, 2.2, 4, topOf - 4, P, 20), { tone: "mid" }) + S(k.cylinder(a, b, 3.6, topOf, 4, P, 22, 0.5), { tone: "mid" }) + L(k.knurl(a, b, 3.6, topOf, topOf + 4, 20, P), { tone: "lo" });
  const clamp = ([a, b]) => {
    const side = a < 0 ? 1 : -1, z0 = zAt(0.3), arm = side > 0 ? { x: a, y: b - 2.6, w: X0 - a, d: 5.2, r: 0.6 } : { x: X0 + U, y: b - 2.6, w: a - X0 - U, d: 5.2, r: 0.6 };
    return S(k.slabOf(arm, z0 + 2, 5, P, 2), { tone: "mid" }) + S(k.cylinder(a, b, 5, z0, 9, P, 24, 0.5), { tone: "mid" }) + L(k.knurl(a, b, 5, z0, z0 + 9, 24, P), { tone: "lo" });
  };
  const [, heat0, heat1, top] = chip.layers_mm, open = z[chip.z_open];
  const outline = ([a, b, c, d]) => { const y1 = Math.min(d, chip.y_cut_mm); return c < y1 ? L(k.onTop([[X0 + a * U, Y0 + c * U], [X0 + b * U, Y0 + c * U], [X0 + b * U, Y0 + y1 * U], [X0 + a * U, Y0 + y1 * U]], zAt(open), P, true), { tone: "hi", free: true }) : ""; };
  const back = near(rods.filter(([a]) => a < 0)), fore = near(rods.filter(([a]) => a > 0));
  out.push(back.map(rod).join(""));
  // Lower part: bottom layer and the heat layer, with the temperature on the cut face and on the opened face.
  out.push(block(0, open), field(chip.top, (i, j) => { const m = chip.top.length, h = YC / chip.top[0].length; return [[x(i, m), Y0 + j * h, zAt(open)], [x(i + 1, m), Y0 + j * h, zAt(open)], [x(i + 1, m), Y0 + (j + 1) * h, zAt(open)], [x(i, m), Y0 + (j + 1) * h, zAt(open)]]; }));
  out.push(cut(0, chip.z_open), chip.sources_mm.map(outline).join(""), seam(heat0));
  const upper = back.map(clamp).join("") + block(open, top) + cut(chip.z_open, z.length - 1) + seam(heat1)
    + k.corners({ x: X0, y: Y0, w: U, d: YC }, 9).map(([a, b]) => L(k.ring(a, b, 2, zAt(top), P, 14), { tone: "lo" }) + D([at([a, b, zAt(top)])], { size: 0.45 })).join("");
  out.push(`<g data-c="top" transform="${k.translateAlong(P, [0, 0, LIFT])}">${upper}</g>`);
  for (const r of fore) out.push(rod(r), `<g data-c="top" transform="${k.translateAlong(P, [0, 0, LIFT])}">${clamp(r)}</g>`);
  const svg = k.figureSvg({ width: W, height: H, body: out, label: "The test chip cut through its hottest point and opened at the heat layer. Colours show the temperature above ambient: hot blocks where the heat sources are, and a smooth fall towards the top." });
  return { svg, P, LIFT };
}

export const chipLive = ({ P, LIFT }) => `{
const P = ${JSON.stringify(P)}, LIFT = ${LIFT}, card = document.querySelector("#chip"), stage = card.querySelector(".iso-stage"), parts = [...card.querySelectorAll('[data-c="top"]')];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let now = 1, want = 1, frame = 0, last = 0;
const draw = () => { for (const e of parts) e.setAttribute("transform", translateAlong(P, [0, 0, LIFT * now])); stage.setAttribute("aria-valuenow", String(Math.round(100 * now))); };
function tick(t) { const dt = last ? Math.min((t - last) / 1000, 1 / 30) : 1 / 60; last = t; now += (want - now) * (1 - Math.exp(-dt / 0.18)); if (Math.abs(want - now) < 0.002) now = want; draw(); frame = now === want ? 0 : requestAnimationFrame(tick); }
const go = (v) => { want = Math.min(1, Math.max(0, v)); if (calm.matches) { now = want; draw(); } else if (!frame) { last = 0; frame = requestAnimationFrame(tick); } };
stage.addEventListener("click", () => go(want > 0.5 ? 0 : 1));
stage.addEventListener("keydown", (e) => { const s = { ArrowUp: 0.2, ArrowRight: 0.2, ArrowDown: -0.2, ArrowLeft: -0.2, Home: -1, End: 1 }[e.key]; if (s) { e.preventDefault(); go(want + s); } });
}`;
