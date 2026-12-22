// Break-even bench: two arms bolted to a post at the setup costs and tilted by the cost of one query.
// The carriage counts queries; its two riders read what each method has cost so far.
import { cases, RANGE, END } from "./data.mjs";
import * as R from "./rig.mjs";

export const W = 760, H = 470;
const PLATE = { x: -142, y: -40, w: 284, d: 92, r: 8 }, PH = 12, FH = 5;
const X0 = -110, X1 = 110, Z0 = 15, ZS = 0.62, FROM = 22;
const POST_TOP = 122, DECK = 8, KNOB = [121, 36];
const DIM = { X0, X1, Z0, ZS, END, RANGE, FROM };

export function xOf(n, D) { return D.X0 + (n / D.END) * (D.X1 - D.X0); }
export function zOf(cost, D) { return D.Z0 + D.ZS * cost; }
// Both arms with their spacers and bolts, redrawn whenever a tilt or a setup cost changes.
export function armsOf(k, R, c, D, P) {
  const arm = (s, e, y0, y1, lit) => {
    const z = (x) => zOf(s + (e * (x - D.X0) * D.END) / (D.X1 - D.X0), D);
    const slope = (z(D.X1) - z(D.X0)) / (D.X1 - D.X0), len = Math.hypot(1, slope), t = [1 / len, slope / len];
    const bar = (a, b, h) => [[a, -h], [b, -h], [b, h], [a, h]].map(([x, side]) => [x - t[1] * side, z(x) + t[0] * side]);
    const style = { tone: lit ? "hi" : "mid", lit, crease: "lo" };
    const slot = k.pathOf(bar(D.X0 + 15, D.X1 - 15, 1).map(([x, q]) => k.iso([x, y1, q], P)), true);
    const ends = [D.X0, D.X1].map((x) => [x, z(x)]);
    const rivets = [D.X0 - 8, D.X1 + 8].map((x) => k.iso([x, y1, z(x)], P));
    return {
      body: k.solidSvg(R.plateXZ(k, bar(D.X0 - 12, D.X1 + 12, 3.4), y0, y1, P), style) + `<path class="slot" d="${slot}"/>` + k.dotsSvg(rivets, { size: 0.55 }),
      spacers: (which, a, b) => which.map((i) => ends[i]).map(([x, q]) => k.solidSvg(R.discXZ(k, x, q, 3.4, a, b, P), { tone: "mid" })).join(""),
      bolts: (which, a, b) => which.map((i) => ends[i]).map(([x, q]) => k.solidSvg(R.discXZ(k, x, q, 2.6, a, b, P, 6), { tone: "mid" }) + k.lineSvg(R.circleXZ(k, x, q, 1.2, b, P, 14), { tone: "lo" })).join(""),
    };
  };
  // The arms run side by side, 0.6 apart, so they appear to cross where their costs are equal.
  const c0 = arm(c.sC, c.eC, 2.8, 5.4, false), p0 = arm(c.sP, c.eP, 6, 8.6, true);
  return c0.spacers([0, 1], 2, 2.8) + c0.body + p0.spacers([0], 2, 6) + p0.body + p0.bolts([0], 8.6, 11);
}
export function costs(c, n) { return [c.sP + c.eP * n, c.sC + c.eC * n]; }

export function bench(k) {
  const P = k.fitProjection([...k.boxCorners(PLATE, -PH - FH, 0), [X1 + 12, 10, 112], [X0, 0, POST_TOP]], W, H, { pad: 26, azimuth: 78, elevation: 24 });
  const S = k.solidSvg, L = k.lineSvg, D = k.dotsSvg, at = (p) => k.iso(p, P);
  const near = (points) => [...points].sort((a, b) => k.depthOf([...a, 0], P) - k.depthOf([...b, 0], P));
  const bolt = (x, y, z, r = 1.7) => L(k.ring(x, y, r, z, P, 14), { tone: "lo" }) + D([at([x, y, z])], { size: 0.45 });
  const out = [];

  // Base: feet, plate, groove, corner screws, query ruler, label plate.
  out.push(`<path class="iso-halo" d="${k.haloOf(PLATE, -PH - FH, PH, P)}"/>`);
  for (const [x, y] of near(k.corners(PLATE, 20))) out.push(S(k.cylinder(x, y, 7, -PH - FH, 1.6, P, 28), { tone: "lo" }), S(k.cylinder(x, y, 5.4, -PH - FH + 1.6, FH - 1.6, P, 28), { tone: "mid" }));
  out.push(S(k.slabOf(PLATE, -PH, PH, P, 8, 1.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(PLATE, 4), 0, P), { tone: "faint" }));
  for (const [x, y] of k.corners(PLATE, 9)) out.push(bolt(x, y, 0, 2.2));
  const strip = { x: X0 - 6, y: 31, w: X1 - X0 + 2, d: 8, r: 1 };
  out.push(S(k.slabOf(strip, 0, 0.7, P, 3), { tone: "lo", crease: "none" }));
  const t = k.topTicks(X0, X1 - 11, 5.5, 5, strip.y, 0.7, [2.2, 4.4], P);
  out.push(L(t.minor, { tone: "lo" }), L(t.major, { tone: "mid" }));
  const label = { x: X0 - 6, y: 43, w: 46, d: 6, r: 1 };
  out.push(S(k.slabOf(label, 0, 0.7, P, 3), { tone: "lo", crease: "none" }), D([at([label.x + 2, 46, 0.7]), at([label.x + 44, 46, 0.7])], { size: 0.4 }));
  [[5, 30, 44.8], [5, 24, 46], [5, 34, 47.2]].forEach(([a, b, y]) => out.push(L(k.lineOnTop([label.x + a, y], [label.x + b, y], 0.7, P), { tone: "lo", free: true })));

  // Rails with their screws and end blocks.
  for (const y of [-27, 13]) {
    out.push(S(k.slabOf({ x: -96, y, w: 192, d: 5, r: 1 }, 0, 3, P, 3, 0.4), { tone: "mid" }));
    out.push(D([-88, -44, 0, 44, 88].map((x) => at([x, y + 2.5, 3])), { size: 0.42 }));
  }
  for (const x of [-101, 96]) out.push(S(k.slabOf({ x, y: -30, w: 5, d: 51, r: 1.2 }, 0, 6, P, 3, 0.5), { tone: "mid" }), D([at([x + 2.5, -25, 6]), at([x + 2.5, 16, 6])], { size: 0.45 }));
  // Post feet.
  for (const x of [X0, X1]) {
    out.push(S(k.slabOf({ x: x - 9, y: -13, w: 18, d: 22, r: 2.5 }, 0, 4, P, 4, 0.6), { tone: "mid" }));
    for (const [sx, sy] of [[-6, -10], [6, -10], [-6, 6], [6, 6]]) out.push(D([at([x + sx, sy, 4])], { size: 0.5 }));
  }

  // Carriage at x = 0: bushings on the rails, a deck, a pointer over the ruler and a hand knob.
  const car = [];
  for (const y of [-29, 11]) for (const x of [-13, 5]) car.push(S(k.slabOf({ x, y, w: 8, d: 9, r: 1.2 }, 3, 2.4, P, 3), { tone: "mid" }));
  car.push(S(k.slabOf({ x: -14, y: -30, w: 28, d: 51, r: 2.5 }, 5.4, DECK - 5.4, P, 5, 0.5), { tone: "mid" }));
  car.push(L(k.planOutline(k.insetPlan({ x: -14, y: -30, w: 28, d: 51, r: 2.5 }, 2.4), DECK, P), { tone: "faint" }));
  for (const [x, y] of [[-10, -26], [10, -26], [-10, 17], [10, 17]]) car.push(bolt(x, y, DECK, 1.4));
  car.push(S(k.slabOf({ x: -1.6, y: 21, w: 3.2, d: 10.5, r: 0.8 }, 5, 1.8, P, 2), { tone: "hi", crease: "lo" }));
  car.push(S(k.slabOf({ x: -6, y: -7, w: 12, d: 24, r: 2 }, DECK, 3, P, 4, 0.5), { tone: "mid" }));
  // Rear mast with a cost scale: a tick every 10 cost units, a long one every 50. A thin front rod carries the PINN rider.
  const mast = [S(k.slabOf({ x: -3.6, y: -4.8, w: 7.2, d: 4.8, r: 0.8 }, DECK + 3, POST_TOP - DECK - 7, P, 3), { tone: "mid" }), L(k.segment([2.8, 0, DECK + 3], [2.8, 0, POST_TOP - 4], P), { tone: "lo" })];
  for (let v = 0; v <= 160; v += 10) mast.push(L(k.segment([-2.8, 0, Z0 + ZS * v], [v % 50 ? -0.4 : 2.8, 0, Z0 + ZS * v], P), { tone: v % 50 ? "lo" : "mid" }));
  const rod = S(k.cylinder(0, 13.4, 1.2, DECK + 3, POST_TOP - DECK - 7, P, 18), { tone: "mid", crease: "none" })
    + S(k.slabOf({ x: -4.8, y: -6, w: 9.6, d: 22, r: 1.4 }, POST_TOP - 4, 3, P, 3, 0.4), { tone: "mid" }) + D([-2.4, 13.4].map((y) => at([0, y, POST_TOP - 1])), { size: 0.5 });
  // Riders at z = 0: one behind the arms and one in front, so they can pass each other.
  const rider = (y0, y1, w, lit) => {
    const style = { tone: lit ? "hi" : "mid", lit };
    return S(R.plateXZ(k, [[-w, -3.4], [w, -3.4], [w, 3.4], [-w, 3.4]], y0, y1, P), style) + D([-w + 1.7, w - 1.7].map((x) => at([x, y1, 0])), { size: 0.45 });
  };
  const collar = S(k.cylinder(0, 13.4, 2.8, -3.4, 6.8, P, 26), { tone: "hi", lit: true }) + L(k.knurl(0, 13.4, 2.8, -3.4, 3.4, 18, P), { tone: "lo" });

  const post = (x) => {
    const parts = [S(k.slabOf({ x: x - 4, y: -6, w: 8, d: 8, r: 1 }, 4, POST_TOP - 4, P, 3), { tone: "mid" })];
    parts.push(L(k.segment([x - 2.6, 2, 4], [x - 2.6, 2, POST_TOP], P) + k.segment([x + 2.6, 2, 4], [x + 2.6, 2, POST_TOP], P), { tone: "faint" }));
    parts.push(S(k.slabOf({ x: x - 5.4, y: -7.4, w: 10.8, d: 10.8, r: 1.6 }, POST_TOP, 3.4, P, 4, 0.5), { tone: "mid" }), D([at([x, -2, POST_TOP + 3.4])], { size: 0.5 }));
    return parts.join("");
  };
  // The stop block at the end of the measured range.
  const xr = xOf(RANGE, DIM) + 15;
  const stop = [S(k.slabOf({ x: xr, y: -30, w: 7, d: 51, r: 1.4 }, 3, 8, P, 3, 0.6), { tone: "hi", crease: "lo" }), D([at([xr + 3.5, -25, 11]), at([xr + 3.5, 16, 11])], { size: 0.5 })];
  stop.push(S(k.slabOf({ x: xr + 2, y: 21, w: 3, d: 10.5, r: 0.8 }, 5, 1.8, P, 2), { tone: "hi", crease: "lo" }));
  for (const y of [-14, 5]) stop.push(S(k.cylinder(xr + 3.5, y, 2.9, 11, 4, P, 22), { tone: "mid" }), L(k.knurl(xr + 3.5, y, 2.9, 11, 15, 20, P), { tone: "lo" }));
  // The case selector: a six-position knob.
  const sel = [S(k.cylinder(KNOB[0], KNOB[1], 11, 0, 1.4, P, 40), { tone: "lo" }), S(k.cylinder(KNOB[0], KNOB[1], 7, 1.4, 6, P, 36, 0.6), { tone: "mid" }), L(k.knurl(KNOB[0], KNOB[1], 7, 1.4, 7.4, 40, P), { tone: "lo" })];
  const mark = k.radialTicks(KNOB[0], KNOB[1], 10.6, 6, 1, 1.4, [2.2, 2.2], P);
  sel.push(L(mark.minor + mark.major, { tone: "mid" }));

  const c = cases[0], n0 = 100, arms = armsOf(k, R, c, DIM, P), [cp, cc] = costs(c, n0);
  const move = (z) => k.translateAlong(P, [xOf(n0, DIM), 0, z]);
  const body = [
    out.join(""), stop.join(""), sel.join(""), `<path data-b="pointer" class="iso-line" data-tone="hi" data-free style="stroke-width:1.1" d=""/>`,
    `<g data-b="car" transform="${move(0)}">${car.join("")}</g>`,
    post(X0), `<g data-b="mast" transform="${move(0)}">${mast.join("")}</g>`, post(X1),
    `<g data-b="rc" transform="${move(zOf(cc, DIM))}">${rider(0, 2.8, 7.4, false)}</g>`, `<g data-b="arms">${arms}</g>`,
    `<g data-b="rp" transform="${move(zOf(cp, DIM))}">${rider(8.6, 11, 5.6, true)}</g>`, `<g data-b="rod" transform="${move(0)}">${rod}</g>`,
    `<g data-b="collar" transform="${move(zOf(cp, DIM))}">${collar}</g>`,
  ];
  const svg = k.figureSvg({
    width: W, height: H, body,
    label: "A measuring bench with two arms. Each arm is bolted to the left post at the setup cost of one method and tilted by that method's cost per query. A carriage slides along a ruler of queries. Its two riders show what each method has cost so far, and they stand level where the two costs are equal.",
  });
  return { svg, P, DIM, KNOB };
}

export const benchLive = ({ P, DIM, KNOB }) => `{
const D = ${JSON.stringify(DIM)}, P = ${JSON.stringify(P)}, cases = ${JSON.stringify(cases)}, KNOB = ${JSON.stringify(KNOB)};
const card = document.querySelector("#bench"), stage = card.querySelector(".iso-stage"), svg = stage.querySelector("svg");
const part = Object.fromEntries([...svg.querySelectorAll("[data-b]")].map((e) => [e.dataset.b, e]));
const readout = card.querySelector("[data-readout]"), note = card.querySelector("[data-note]"), tabs = [...card.querySelectorAll("[data-case]")];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let index = 0, n = 100, want = 100, now = { ...cases[0] }, turn = 0, touring = !calm.matches, seen = false, frame = 0, last = 0, clock = 0, sway = 0, idle = 0, drawn = "";
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
function draw() {
  const live = { ...now, eP: now.eP + (cases[index].sway ?? 0) * Math.sin(sway) };
  const key = [live.sP, live.eP, live.sC, live.eC].map((v) => v.toFixed(4)).join();
  if (key !== drawn) { part.arms.innerHTML = armsOf(k, R, live, D, P); drawn = key; }
  const [cp, cc] = costs(live, n), x = xOf(n, D), move = (e, z) => e.setAttribute("transform", translateAlong(P, [x, 0, z]));
  for (const e of [part.car, part.mast, part.rod]) move(e, 0);
  move(part.rc, zOf(cc, D)); move(part.rp, zOf(cp, D)); move(part.collar, zOf(cp, D));
  const a = turn * Math.PI / 3;
  part.pointer.setAttribute("d", lineOnTop([KNOB[0], KNOB[1]], [KNOB[0] + 5.6 * Math.sin(a), KNOB[1] - 5.6 * Math.cos(a)], 7.4, P));
  const gap = cp - cc, who = cases[index].sway ? "too close to call" : Math.abs(gap) < 0.6 ? "equal cost" : gap > 0 ? "classical cheaper so far" : "PINN cheaper so far";
  const text = Math.round(n) + " queries · PINN " + cp.toFixed(0) + " · classical " + cc.toFixed(0) + " · " + who;
  if (readout.textContent !== text) { readout.textContent = text; stage.setAttribute("aria-valuetext", cases[index].short + ": " + text); stage.setAttribute("aria-valuenow", String(Math.round(n))); }
}
function pick(i) {
  index = (i + cases.length) % cases.length; clock = 0; sway = 0;
  tabs.forEach((t, j) => t.setAttribute("aria-pressed", String(j === index)));
  note.textContent = cases[index].text;
  if (calm.matches) { now = { ...cases[index] }; turn = index; n = want; draw(); }
}
function tick(t) {
  const dt = last ? Math.min((t - last) / 1000, 1 / 30) : 1 / 60; last = t;
  const ease = 1 - Math.exp(-dt / 0.32);
  clock += dt;
  if (touring) { want = D.FROM + (D.RANGE - D.FROM) * (0.5 - 0.5 * Math.cos(clock * 0.7)); if (clock > 9) pick(index + 1); }
  if (cases[index].sway && !calm.matches) sway += dt * 1.1;
  let busy = touring || !!cases[index].sway;
  for (const key of ["sP", "eP", "sC", "eC"]) { const d = cases[index][key] - now[key]; if (Math.abs(d) > 1e-4) { now[key] += d * ease; busy = true; } else now[key] = cases[index][key]; }
  if (Math.abs(index - turn) > 1e-3) { turn += (index - turn) * ease; busy = true; } else turn = index;
  if (Math.abs(want - n) > 0.02) { n += (want - n) * ease; busy = true; } else n = want;
  draw();
  frame = seen && busy && !calm.matches ? requestAnimationFrame(tick) : 0;
}
const run = () => { if (calm.matches) { n = want; draw(); } else if (!frame && seen) { last = 0; frame = requestAnimationFrame(tick); } };
const hold = () => { touring = false; clearTimeout(idle); if (!calm.matches) idle = setTimeout(() => { touring = true; clock = 0; run(); }, 12000); };
new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; run(); }, { rootMargin: "80px 0px" }).observe(stage);
stage.addEventListener("pointermove", (e) => { const b = svg.getBoundingClientRect(); hold(); want = clamp(D.FROM + ((e.clientX - b.left) / b.width - 0.2) / 0.5 * (D.RANGE - D.FROM), D.FROM, D.RANGE); run(); });
stage.addEventListener("keydown", (e) => {
  const step = { ArrowRight: 10, ArrowUp: 10, ArrowLeft: -10, ArrowDown: -10, Home: -999, End: 999 }[e.key], digit = +e.key;
  if (step) want = clamp(want + step, D.FROM, D.RANGE); else if (digit >= 1 && digit <= cases.length) pick(digit - 1); else return;
  e.preventDefault(); hold(); run();
});
tabs.forEach((t, i) => t.addEventListener("click", () => { hold(); pick(i); run(); }));
pick(0); draw();
}`;
