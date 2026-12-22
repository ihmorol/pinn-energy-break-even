// Accuracy gate: a loading gauge. The trolley carries a mast as tall as a method's worst held-out error (log scale).
// Two crossbars hang at the two targets, so one parameter pair that is too far off is enough to stop the trolley.
import { gates } from "./data.mjs";
import * as R from "./rig.mjs";

export const W = 760, H = 450;
const PLATE = { x: -150, y: -48, w: 300, d: 96, r: 8 }, PH = 12, FH = 5;
const DECK = 17, PER = 25, FLOOR = 1e-4, BARS = [{ x: -25, t: 1e-2 }, { x: 55, t: 1e-3 }], START = -112, END = 112, MR = 3.2;
const rise = (e) => PER * Math.log10(e / FLOOR);
const [p2, p3, s2, s3, c2, c3] = gates;
// Where each trolley stops follows from its worst error and the target it was judged at.
const stopOf = (worst, last) => { const b = BARS.find(({ t }) => worst > t); return b && b.t >= last ? b.x - 2.5 - MR : last === 1e-2 ? (BARS[0].x + BARS[1].x) / 2 : END; };
export const runs = [
  { short: "PINN, W0 pilot", ...p2, last: p3.target, text: "Worst error 4.82e-2 over the 20 held-out pairs. The mast hits the 1e-2 bar, so the PINN misses both targets and gets no query trials. That failure is the W0 result." },
  { short: "PINN, split network", ...s2, last: s3.target, text: "One network on each side of the heat-layer faces. The worst error falls to 3.64e-3: it clears 1e-2 and stops at 1e-3. This was a recipe check for W1, so it does not replace the W0 result." },
  { short: "Classical, 22 cells", ...c2, last: c2.target, text: "Chosen for the 1e-2 target and judged only there. Worst error 1.56e-3, so it clears the first bar and stops at the siding, ready for query trials at 1e-2." },
  { short: "Classical, 44 cells", ...c3, last: c3.target, text: "Chosen for the 1e-3 target. Worst error 3.68e-4 clears both bars, so its query trials at 1e-3 could run." },
].map((g) => ({ ...g, h: rise(g.worst), m: rise(g.mean), stop: stopOf(g.worst, g.last) }));

export function gateRig(k) {
  const P = k.fitProjection([...k.boxCorners(PLATE, -PH - FH, 0), [BARS[0].x, -34, 96], [START, 0, DECK + 70]], W, H, { pad: 26, azimuth: 56 });
  const S = k.solidSvg, L = k.lineSvg, D = k.dotsSvg, at = (p) => k.iso(p, P);
  const near = (points) => [...points].sort((a, b) => k.depthOf([...a, 0], P) - k.depthOf([...b, 0], P));
  const base = [`<path class="iso-halo" d="${k.haloOf(PLATE, -PH - FH, PH, P)}"/>`];
  for (const [x, y] of near(k.corners(PLATE, 20))) base.push(S(k.cylinder(x, y, 7, -PH - FH, 1.6, P, 28), { tone: "lo" }), S(k.cylinder(x, y, 5.4, -PH - FH + 1.6, FH - 1.6, P, 28), { tone: "mid" }));
  base.push(S(k.slabOf(PLATE, -PH, PH, P, 8, 1.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(PLATE, 4), 0, P), { tone: "faint" }));
  for (const [x, y] of k.corners(PLATE, 9)) base.push(L(k.ring(x, y, 2.2, 0, P, 14), { tone: "lo" }), D([at([x, y, 0])], { size: 0.5 }));
  // Sleepers, two rails, and a buffer at each end.
  for (let x = -130; x <= 130; x += 13) base.push(S(k.slabOf({ x: x - 2.6, y: -19, w: 5.2, d: 38, r: 0.6 }, 0, 1.8, P, 2), { tone: "lo" }), D([-15.5, -8.5, 8.5, 15.5].map((y) => at([x, y, 1.8])), { size: 0.36 }));
  for (const y of [-13.4, 10.6]) base.push(S(k.slabOf({ x: -138, y, w: 276, d: 2.8, r: 0.4 }, 1.8, 3, P, 2), { tone: "mid" }));
  for (const x of [-142, 136]) {
    base.push(S(k.slabOf({ x, y: -18, w: 6, d: 36, r: 1.2 }, 0, 14, P, 3, 0.5), { tone: "mid" }));
    base.push(D([-14, 14].map((y) => at([x + 3, y, 14])), { size: 0.5 }));
  }

  // Spare masts wait in a rack; the one on the trolley leaves its seat empty. A label plate and a query meter complete the base.
  const rack = { x: -132, y: -43, w: 84, d: 15, r: 2 };
  base.push(S(k.slabOf(rack, 0, 6, P, 4, 0.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(rack, 2), 6, P), { tone: "faint" }));
  runs.forEach((r, i) => {
    const x = rack.x + 12 + i * 20, y = rack.y + 7.5;
    base.push(L(k.ring(x, y, MR + 1, 6, P, 22), { tone: "mid" }), `<g data-spare="${i}"${i ? "" : ' visibility="hidden"'}>${S(k.cylinder(x, y, MR, 6, r.h, P, 26, 0.5), { tone: "mid" })}${L(k.sideArc(x, y, MR, 6 + r.m, P, 18), { tone: "mid" })}</g>`);
  });
  const label = { x: -132, y: 33, w: 52, d: 8, r: 1 };
  base.push(S(k.slabOf(label, 0, 0.7, P, 3), { tone: "lo", crease: "none" }), D([label.x + 2, label.x + 50].map((x) => at([x, 37, 0.7])), { size: 0.4 }));
  [[5, 40, 35], [5, 30, 37], [5, 44, 39]].forEach(([a, b, y]) => base.push(L(k.lineOnTop([label.x + a, y], [label.x + b, y], 0.7, P), { tone: "lo", free: true })));
  const [mx, my] = [112, 34], ticks = k.radialTicks(mx, my, 7.6, 30, 5, 8, [1.1, 2.2], P);
  base.push(S(k.cylinder(mx, my, 10, 0, 8, P, 44, 0.6), { tone: "mid" }), L(k.knurl(mx, my, 10, 5.4, 8, 52, P), { tone: "lo" }), L(k.ring(mx, my, 8.4, 8, P, 44), { tone: "lo" }));
  base.push(L(ticks.minor, { tone: "lo" }), L(ticks.major, { tone: "mid" }), L(k.lineOnTop([mx, my], [mx, my - 6], 8, P), { tone: "hi", free: "end" }), D([at([mx, my, 8])], { size: 0.8 }));

  // Each portal: a far post, a crossbar and a near post. The far and near halves let the trolley pass between them.
  const post = (x, y, t) => {
    const z = DECK + rise(t), parts = [S(k.slabOf({ x: x - 8, y: y - 6, w: 16, d: 12, r: 2 }, 0, 3, P, 4, 0.5), { tone: "mid" }), D([[-5.5, -3.5], [5.5, -3.5], [-5.5, 3.5], [5.5, 3.5]].map(([a, b]) => at([x + a, y + b, 3])), { size: 0.45 })];
    const column = (z0, z1) => S(k.slabOf({ x: x - 2.6, y: y - 2.6, w: 5.2, d: 5.2, r: 0.7 }, z0, z1 - z0, P, 3), { tone: "mid" });
    parts.push(column(3, z - 3));
    // Scale on the visible face: a tick for every tenth of a decade in height, a long one at each decade.
    for (let d = 0; d <= 30; d += 2) { const q = DECK + (d / 10) * PER; if (q > 5 && q < z - 4) parts.push(L(k.segment([x + 2.6, y - 2.2, q], [x + 2.6, y + (d % 10 ? 0 : 1.6), q], P), { tone: d % 10 ? "lo" : "mid" })); }
    const top = S(k.slabOf({ x: x - 4.4, y: y - 4.4, w: 8.8, d: 8.8, r: 1.4 }, z - 3, 9, P, 3, 0.4), { tone: "mid" }) + column(z + 6, 96) + S(k.slabOf({ x: x - 3.6, y: y - 3.6, w: 7.2, d: 7.2, r: 1.2 }, 96, 2.4, P, 3, 0.4), { tone: "mid" }) + D([at([x, y, 98.4])], { size: 0.5 });
    const screw = S(k.slabOf({ x: x - 1.2, y: y + 4.4, w: 2.4, d: 2.4, r: 0.5 }, z, 3, P, 2), { tone: "mid" }) + S(R.discXZ(k, x, z + 1.5, 3, y + 6.8, y + 9.4, P, 18), { tone: "mid" }) + L(R.circleXZ(k, x, z + 1.5, 1.5, y + 9.4, P, 14), { tone: "lo" });
    return parts.join("") + top + screw;
  };
  const bar = ({ x, t }) => {
    const z = DECK + rise(t), plan = { x: x - 2.5, y: -29.6, w: 5, d: 59.2, r: 0.6 };
    return S(k.slabOf(plan, z, 6, P, 3, 0.4), { tone: "hi", crease: "lo" }) + D([-24, 24].map((y) => at([x + 2.5, y, z + 3])), { size: 0.5 })
      + k.faceTextSvg(k.sideMatrix([x + 2.5, 0, z + 1.4], z + 1.4, P, "right"), t === 1e-2 ? "1e-2" : "1e-3", { size: 4, tone: "hi", anchor: "middle" });
  };

  // Trolley at x = 0.
  const car = [];
  for (const y of [-14, 11]) for (const x of [-10, 10]) if (y < 0) car.push(S(R.discXZ(k, x, 8.4, 3.6, y, y + 3, P), { tone: "mid" }));
  car.push(S(k.slabOf({ x: -18, y: -11, w: 36, d: 22, r: 1.5 }, 8, 5, P, 4, 0.5), { tone: "mid" }));
  for (const x of [-10, 10]) car.push(S(R.discXZ(k, x, 8.4, 3.6, 11, 14, P), { tone: "mid" }), L(R.circleXZ(k, x, 8.4, 1.4, 14, P, 14), { tone: "lo" }));
  const deck = { x: -20, y: -15, w: 40, d: 30, r: 2 };
  car.push(S(k.slabOf(deck, 13, DECK - 13, P, 5, 0.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(deck, 2.4), DECK, P), { tone: "faint" }));
  for (const [x, y] of k.corners(deck, 5)) car.push(L(k.ring(x, y, 1.5, DECK, P, 12), { tone: "lo" }), D([at([x, y, DECK])], { size: 0.45 }));
  const mast = `<g data-g="mast">${mastOf(k, runs[0].h, runs[0].m, MR, DECK, P)}</g>`;

  const n = (x) => k.translateAlong(P, [x, 0, 0]);
  const body = [base.join(""), ...BARS.map((b) => post(b.x, -34, b.t)), `<g data-g="car" transform="${n(runs[0].stop)}">${car.join("")}${mast}</g>`];
  for (const b of BARS) body.push(bar(b), post(b.x, 34, b.t));
  const svg = k.figureSvg({
    width: W, height: H, body,
    label: "A loading gauge on a short railway. A trolley carries a mast whose height is the worst held-out error of one method on a log scale. The first crossbar hangs at an error of 1e-2 and the second at 1e-3. The trolley stops at the first bar its mast cannot pass under.",
  });
  return { svg, P };
}
// The mast stands on the deck. The dark cap is the worst error; the collar is the mean.
export function mastOf(k, h, m, r, deck, P) {
  const S = k.solidSvg;
  return S(k.cylinder(0, 0, 7, deck, 2.4, P, 32, 0.5), { tone: "mid" })
    + S(k.cylinder(0, 0, r, deck + 2.4, m - 3.6, P, 26), { tone: "hi", lit: true, crease: "none" })
    + S(k.cylinder(0, 0, r + 2, deck + m - 1.2, 2.4, P, 28), { tone: "hi", crease: "lo" })
    + (h - m > 1.4 ? S(k.cylinder(0, 0, r, deck + m + 1.2, h - m - 1.2, P, 26), { tone: "hi", lit: true }) : "")
    + k.dotsSvg([k.iso([0, 0, deck + Math.max(h, m + 1.2)], P)], { size: 0.6 });
}

export const gateLive = ({ P }) => `{
const P = ${JSON.stringify(P)}, runs = ${JSON.stringify(runs)}, START = ${START}, R0 = ${MR}, DECK = ${DECK};
const card = document.querySelector("#gate"), stage = card.querySelector(".iso-stage"), svg = stage.querySelector("svg");
const car = svg.querySelector('[data-g="car"]'), mast = svg.querySelector('[data-g="mast"]');
const readout = card.querySelector("[data-readout]"), note = card.querySelector("[data-note]"), tabs = [...card.querySelectorAll("[data-case]")];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const spares = [...svg.querySelectorAll("[data-spare]")];
let shown = 0, index = 0, x = START, h = runs[0].h, m = runs[0].m, clock = 0, seen = false, frame = 0, last = 0, touring = !calm.matches, idle = 0, drawn = "";
const verdict = (r) => r.worst > r.target ? "misses 1e-2 and 1e-3" : r.last < r.target ? "passes 1e-2, misses 1e-3" : r.target === 1e-2 ? "passes 1e-2" : "passes 1e-3";
function draw() {
  const key = h.toFixed(2) + m.toFixed(2);
  spares.forEach((e, i) => e.setAttribute("visibility", i === shown ? "hidden" : "visible"));
  if (key !== drawn) { mast.innerHTML = mastOf(k, h, m, R0, DECK, P); drawn = key; }
  car.setAttribute("transform", translateAlong(P, [x, 0, 0]));
  const r = runs[index], there = Math.abs(x - r.stop) < 0.6;
  const text = "worst " + r.worst.toExponential(2) + " · mean " + r.mean.toExponential(2) + " · " + (there ? verdict(r) : "rolling to the gate");
  if (readout.textContent !== text) { readout.textContent = text; stage.setAttribute("aria-valuetext", r.short + ": " + text); stage.setAttribute("aria-valuenow", String(index + 1)); }
}
function pick(i) {
  index = (i + runs.length) % runs.length; clock = 0;
  tabs.forEach((t, j) => t.setAttribute("aria-pressed", String(j === index)));
  note.textContent = runs[index].text;
  if (calm.matches) { shown = index; x = runs[index].stop; h = runs[index].h; m = runs[index].m; draw(); }
}
function tick(t) {
  const dt = last ? Math.min((t - last) / 1000, 1 / 30) : 1 / 60; last = t; clock += dt;
  const r = runs[index], ease = (tau) => 1 - Math.exp(-dt / tau);
  // Roll back to the start, swap the mast there, then roll forward to the bar.
  const swapped = Math.abs(h - r.h) < 0.03 && Math.abs(m - r.m) < 0.03, home = x < START + 1.5;
  if (!swapped) { if (home) { shown = index; h += (r.h - h) * ease(0.16); m += (r.m - m) * ease(0.16); } else x += (START - x) * ease(0.3); }
  else { h = r.h; m = r.m; x += Math.sign(r.stop - x) * Math.min(Math.abs(r.stop - x), Math.min(95, 14 + 2.6 * Math.abs(r.stop - x)) * dt); }
  if (touring && clock > 7.5) pick(index + 1);
  draw();
  frame = seen && (touring || !swapped || x !== r.stop) ? requestAnimationFrame(tick) : 0;
}
const run = () => { if (!calm.matches && !frame && seen) { last = 0; frame = requestAnimationFrame(tick); } };
const hold = () => { touring = false; clearTimeout(idle); if (!calm.matches) idle = setTimeout(() => { touring = true; clock = 0; run(); }, 12000); };
new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; run(); }, { rootMargin: "80px 0px" }).observe(stage);
stage.addEventListener("pointerenter", hold);
stage.addEventListener("keydown", (e) => {
  const step = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key], digit = +e.key;
  if (step) pick(index + step); else if (digit >= 1 && digit <= runs.length) pick(digit - 1); else return;
  e.preventDefault(); hold(); run();
});
tabs.forEach((t, i) => t.addEventListener("click", () => { hold(); pick(i); run(); }));
pick(0); draw();
}`;
