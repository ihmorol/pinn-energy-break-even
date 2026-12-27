// Five pairs of measuring columns: the energy of one query for each solver step (orange) beside the PINN (blue), on a log scale.
import { ladder, steps } from "./data.mjs";

export const W = 760, H = 470;
const PLATE = { x: -156, y: -44, w: 312, d: 100, r: 8 }, PH = 12, FH = 5, SOLE = 6, FLOOR = 0.01, PER = 25, R0 = 8.2, GAP = 60, HALF = 11.5;
const X = steps.map((_, i) => (i - 2) * GAP);
export const heightOf = (J, D) => D.PER * Math.log10(J / D.FLOOR);
export const label = (J) => `${J >= 100 ? J.toFixed(0) : J.toPrecision(3)} J`;
export function columnOf(k, x, h, solver, D, P) {
  const look = solver ? { tone: "hi", className: "solver" } : { tone: "hi", lit: true };
  // A groove at every power of ten above 0.01 J.
  let grooves = "";
  for (let z = D.PER; z < h - 1.5; z += D.PER) grooves += k.sideArc(x, 0, D.R0, D.SOLE + z, P, 30);
  return k.solidSvg(k.cylinder(x, 0, D.R0, D.SOLE, h, P, 36, 0.8), look) + k.lineSvg(grooves, { tone: "hi" }) + k.dotsSvg([k.iso([x, 0, D.SOLE + h], P)], { size: 0.7 });
}

export function ladderRig(k) {
  const D = { SOLE, FLOOR, PER, R0 };
  const P = k.fitProjection([...k.boxCorners(PLATE, -PH - FH, 0), [X[0] - HALF, -8, SOLE + 106]], W, H, { pad: 24, azimuth: 66, elevation: 26 });
  const S = k.solidSvg, L = k.lineSvg, Dots = k.dotsSvg, at = (p) => k.iso(p, P), out = [];
  const near = (points) => [...points].sort((a, b) => k.depthOf([...a, 0], P) - k.depthOf([...b, 0], P));
  out.push(`<path class="iso-halo" d="${k.haloOf(PLATE, -PH - FH, PH, P)}"/>`);
  for (const [x, y] of near(k.corners(PLATE, 20))) out.push(S(k.cylinder(x, y, 7, -PH - FH, 1.6, P, 28), { tone: "lo" }), S(k.cylinder(x, y, 5.4, -PH - FH + 1.6, FH - 1.6, P, 28), { tone: "mid" }));
  out.push(S(k.slabOf(PLATE, -PH, PH, P, 8, 1.6), { tone: "mid" }), L(k.planOutline(k.insetPlan(PLATE, 4), 0, P), { tone: "faint" }));
  for (const [x, y] of k.corners(PLATE, 10)) out.push(L(k.ring(x, y, 2.2, 0, P, 14), { tone: "lo" }), Dots([at([x, y, 0])], { size: 0.5 }));
  const boxes = ladder[0].solver.map((_, i) => {
    const plan = { x: X[i] - 25, y: -14, w: 50, d: 28, r: 4 }, parts = [S(k.slabOf(plan, 0, SOLE, P, 5, 0.8), { tone: "mid" })];
    for (const [a, b] of k.corners(plan, 3.4)) parts.push(Dots([at([a, b, SOLE])], { size: 0.45 }));
    for (const s of [-1, 1]) parts.push(L(k.ring(X[i] + s * HALF, 0, R0 + 2, SOLE, P, 34), { tone: "lo" }));
    parts.push(k.faceTextSvg(k.topMatrix([X[i], 32, 0], 0, P), steps[i].slice(2), { size: 8.6, tone: "hi", anchor: "middle" }), `<g data-v>${k.faceTextSvg(k.topMatrix([X[i], 43, 0], 0, P), label(ladder[1].solver[i]), { size: 8.6, tone: "mid", anchor: "middle" })}</g>`);
    return parts.join("") + `<g data-l="${i}">${[[-HALF, ladder[1].solver[i], true], [HALF, ladder[1].pinn, false]].map(([dx, J, solver]) => columnOf(k, X[i] + dx, heightOf(J, D), solver, D, P)).join("")}</g>`;
  });
  out.push(boxes.join(""));
  const svg = k.figureSvg({ width: W, height: H, body: out, label: "Five pairs of columns on a log scale. The orange column is the energy of one solver query and falls from step 1 to step 5. The blue column is the PINN and has the same height in every pair. At steps 4 and 5 the solver column is the shorter one." });
  return { svg, P, D, X, HALF };
}

export const ladderLive = ({ P, D, X, HALF }) => `{
const P = ${JSON.stringify(P)}, D = ${JSON.stringify(D)}, X = ${JSON.stringify(X)}, data = ${JSON.stringify(ladder)};
const card = document.querySelector("#ladder"), stage = card.querySelector(".iso-stage"), groups = [...card.querySelectorAll("[data-l]")], tabs = [...card.querySelectorAll("[data-case]")], readout = card.querySelector("[data-readout]"), values = [...card.querySelectorAll("[data-v] text")];
const calm = matchMedia("(prefers-reduced-motion: reduce)"), goal = (i) => [...data[i].solver, data[i].pinn].map((J) => heightOf(J, D));
let index = 0, now = goal(0), frame = 0, last = 0;
const draw = () => groups.forEach((g, i) => { g.innerHTML = columnOf(k, X[i] - ${HALF}, now[i], true, D, P) + columnOf(k, X[i] + ${HALF}, now[5], false, D, P); });
function tick(t) { const dt = last ? Math.min((t - last) / 1000, 1 / 30) : 1 / 60, to = goal(index); last = t; let busy = false; now = now.map((v, i) => { const d = to[i] - v; if (Math.abs(d) < 0.05) return to[i]; busy = true; return v + d * (1 - Math.exp(-dt / 0.2)); }); draw(); frame = busy ? requestAnimationFrame(tick) : 0; }
function pick(i) {
  index = (i + data.length) % data.length; tabs.forEach((t, j) => t.setAttribute("aria-pressed", String(j === index)));
  readout.textContent = "PINN " + label(data[index].pinn); values.forEach((t, j) => { t.textContent = label(data[index].solver[j]); }); stage.setAttribute("aria-valuenow", String(index + 1));
  if (calm.matches) { now = goal(index); draw(); } else if (!frame) { last = 0; frame = requestAnimationFrame(tick); }
}
tabs.forEach((t, i) => t.addEventListener("click", () => pick(i)));
stage.addEventListener("keydown", (e) => { const s = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (s) { e.preventDefault(); pick(index + s); } });
draw(); pick(0);
}`;
