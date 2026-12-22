// Plain SVG charts for the visual guide, 760 units wide. Blue is the PINN and orange is the classical solver, as in the paper.
import { cases, END, gates, RANGE, stops, studyEnergy, training, w1Query } from "./data.mjs";

const PINN = "#0072B2", CLAS = "#D55E00", INK = "#18181a", SOFT = "#57575a", GRID = "#e4e4e1", PALE = "#8fc1de";
const W = 760, r1 = (v) => Math.round(v * 10) / 10;
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
const T = (x, y, s, { size = 12, anchor = "start", fill = SOFT, weight = 400 } = {}) => `<text x="${r1(x)}" y="${r1(y)}" font-size="${size}" text-anchor="${anchor}" fill="${fill}" font-weight="${weight}">${esc(s)}</text>`;
const line = (x1, y1, x2, y2, stroke = GRID, w = 1, extra = "") => `<line x1="${r1(x1)}" y1="${r1(y1)}" x2="${r1(x2)}" y2="${r1(y2)}" stroke="${stroke}" stroke-width="${w}" ${extra}/>`;
const dot = (x, y, fill, tip, hollow) => `<circle cx="${r1(x)}" cy="${r1(y)}" r="5" fill="${hollow ? "#fff" : fill}" stroke="${hollow ? fill : "#fff"}" stroke-width="2"><title>${esc(tip)}</title></circle>`;
// A bar with a rounded data end and a square base.
const barH = (x, y, w, h, fill, tip, round = true) => { const r = round ? Math.min(4, w / 2) : 0; return `<path d="M${r1(x)} ${y}h${r1(w - r)}q${r} 0 ${r} ${r}v${h - 2 * r}q0 ${r} ${-r} ${r}h${r1(r - w)}z" fill="${fill}"><title>${esc(tip)}</title></path>`; };
const key = (x, y, items) => items.map(([fill, name, hollow]) => { const s = dot(x + 5, y - 4, fill, name, hollow) + T(x + 15, y, name); x += 30 + name.length * 6.3; return s; }).join("");
const target = (x1, y1, x2, y2) => line(x1, y1, x2, y2, SOFT, 1.5, 'stroke-dasharray="6 4"');
const svg = (h, label, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" role="img" aria-label="${esc(label)}" font-family="ui-sans-serif, 'Segoe UI', Arial, sans-serif">${body}</svg>`;
const log = (v, a, b, x0, x1) => x0 + ((Math.log10(v) - Math.log10(a)) / (Math.log10(b) - Math.log10(a))) * (x1 - x0);
const sci = (v) => v.toExponential(2).replace("e-", "e-");

function outcomes() {
  const out = [], pw = 218, ph = 118;
  cases.forEach((c, i) => {
    const x0 = 18 + (i % 3) * 248, y0 = 46 + Math.floor(i / 3) * 186, X = (n) => x0 + (n / END) * pw, Y = (v) => y0 + ph - (v / 170) * ph;
    out.push(T(x0, y0 - 12, c.short, { size: 13, fill: INK, weight: 600 }), `<rect x="${x0}" y="${y0}" width="${r1(X(RANGE) - x0)}" height="${ph}" fill="#f3f3f0"/>`, line(x0, y0 + ph, x0 + pw, y0 + ph, "#b4b4b8"), line(x0, y0, x0, y0 + ph, "#b4b4b8"));
    if (c.sway) out.push(`<path d="M${X(0)} ${Y(c.sP)}L${X(END)} ${r1(Y(c.sP + (c.eP + c.sway) * END))}V${r1(Y(c.sP + (c.eP - c.sway) * END))}Z" fill="${PINN}" opacity=".14"/>`);
    out.push(line(X(0), Y(c.sC), X(END), Y(c.sC + c.eC * END), CLAS, 2), line(X(0), Y(c.sP), X(END), Y(c.sP + c.eP * END), PINN, 2));
    const n = (c.sP - c.sC) / (c.eC - c.eP);
    if (n > 0 && n < END && !c.sway) out.push(`<circle cx="${r1(X(n))}" cy="${r1(Y(c.sP + c.eP * n))}" r="5" fill="${INK}" stroke="#fff" stroke-width="2"/>`);
    out.push(T(x0, y0 + ph + 15, "0", { size: 11 }), T(X(RANGE), y0 + ph + 15, "last measured query", { size: 11, anchor: "middle" }));
  });
  out.push(key(18, 408, [[PINN, "PINN, total cost"], [CLAS, "Classical solver, total cost"], [INK, "Crossing"]]), T(742, 408, "Invented numbers, shapes only", { anchor: "end" }));
  return svg(420, "Six small charts of total cost against the number of queries, one for each way the PINN line and the classical line can meet.", out.join(""));
}

function states() {
  const out = ['<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#57575a"/></marker></defs>'];
  const box = (x, y, w, h, title, sub, { fill = "#fff", stroke = "#8a8a8f", dash } = {}) => { out.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" fill="${fill}" stroke="${stroke}" stroke-width="1.2" ${dash ? 'stroke-dasharray="4 3"' : ""}/>`, T(x + w / 2, y + (sub ? h / 2 - 3 : h / 2 + 4), title, { size: 13, anchor: "middle", fill: INK, weight: 600 })); if (sub) out.push(T(x + w / 2, y + h / 2 + 14, sub, { size: 11, anchor: "middle" })); };
  const go = (d) => out.push(`<path d="${d}" fill="none" stroke="#57575a" stroke-width="1.3" marker-end="url(#tip)"/>`);
  const label = (x, y, s, a = "middle") => out.push(T(x, y, s, { size: 11, anchor: a }));
  label(20, 22, "1. Train", "start"); label(20, 105, "2. How the attempt ended", "start"); label(740, 105, "The time cap or a bad loss can also end the Adam phase.", "end"); label(120, 262, "3. Choose and judge", "start");
  box(20, 34, 150, 52, "Adam", "new points every step"); box(236, 34, 170, 52, "L-BFGS", "one fixed point set"); box(472, 34, 268, 52, "Keep the best state", "lowest validation error during L-BFGS");
  go("M170 60H234"); go("M406 60H470");
  const seen = { fill: "#e6f1f8", stroke: PINN }, idle = { dash: true };
  const n = (s) => (stops[s] ? `${stops[s]} of ${Object.values(stops).reduce((a, b) => a + b)} runs` : "not seen yet");
  [["budget_done", "fixed budget used up"], ["lbfgs_converged", "gradient under tolerance"], ["optimizer_stalled", "no step, gradient high"], ["stopped", "time cap reached"], ["diverged", "loss NaN or infinite"]].forEach(([s, why], i) => {
    const x = 20 + i * 146; box(x, 148, 136, 50, s, why, stops[s] ? seen : idle); label(x + 68, 214, n(s));
  });
  go("M321 86V112H88V146"); [234, 380, 526, 672].forEach((x) => go(`M321 112H${x}V146`));
  box(20, 276, 176, 56, "Pick the recipe", "validation pairs only"); go("M108 220V274");
  box(256, 276, 176, 56, "Accuracy gate", "worst of 20 held-out pairs"); go("M196 304H254");
  box(500, 246, 240, 36, "passed", null, seen); box(500, 290, 240, 36, "missed_some_parameters", null, idle); box(500, 334, 240, 36, "missed_target", null, seen);
  [264, 308, 352].forEach((y) => go(`M432 304H466V${y}H498`));
  label(620, 386, "Every attempt is charged, whatever its label."); label(108, 350, "A diverged run has no model to pick."); label(344, 350, "Mean passes but the worst does not:"); label(344, 364, "missed_some_parameters.");
  return svg(398, "State diagram of a training attempt: Adam, then L-BFGS, then one of five endings, then recipe choice and the accuracy gate with three labels.", out.join(""));
}

function path() {
  const X = (v) => log(v, 1, 30, 70, 730), Y = (v) => log(v, 7e-4, 0.3, 330, 40), out = [];
  for (const v of [1, 2, 5, 10, 20]) out.push(line(X(v), 40, X(v), 330), T(X(v), 348, v, { anchor: "middle" }));
  for (const [v, s] of [[1e-3, "0.001"], [1e-2, "0.01"], [1e-1, "0.1"]]) out.push(line(70, Y(v), 730, Y(v)), T(62, Y(v) + 4, s, { anchor: "end" }));
  out.push(target(70, Y(1e-2), 730, Y(1e-2)), target(70, Y(1e-3), 730, Y(1e-3)), T(76, Y(1e-2) - 6, "target 1e-2"), T(76, Y(1e-3) - 6, "target 1e-3"));
  const at = { "Base recipe": [-10, -10, "end"], "4000 points": [10, 14], "Adam 10k, L-BFGS 10k": [0, -13, "middle"], "Adam 30k, L-BFGS 10k": [40, 21, "end"], "Weight 100": [10, 4], "Weight 1000": [-10, 4, "end"], "Picked recipe, seed 0": [-10, 4, "end"], "Picked recipe, seed 2": [10, 2], "Split network, width 32": [-10, 4, "end"], "Split network, width 64": [10, 4] };
  for (const t of training.filter((r) => r.error)) {
    const [dx, dy, a] = at[t.name] ?? [];
    out.push(dot(X(t.kJ), Y(t.error), PINN, `${t.name}: ${t.kJ.toFixed(1)} kJ, validation error ${t.error}`, t.weight === 1));
    if (a !== undefined || dx) out.push(T(X(t.kJ) + dx, Y(t.error) + dy, { "Weight 1000": "Weight 1000 and 10000", "Picked recipe, seed 2": "Picked recipe, seeds 1 and 2" }[t.name] ?? t.name, { anchor: a ?? "start", fill: INK }));
  }
  out.push(T(400, 368, "Energy of one training attempt (kJ, CPU package plus GPU board, log scale)", { anchor: "middle" }), T(70, 24, "Best validation error (log scale)"), key(70, 392, [[PINN, "Boundary weight 1", true], [PINN, "Boundary weight 100 or more"]]));
  return svg(402, "Scatter chart of best validation error against training energy for twelve W0 attempts.", out.join(""));
}

function phases() {
  const rows = [...training].sort((a, b) => a.kJ - b.kJ), X = (v) => 210 + (v / 24) * 500, out = [], h = 14;
  for (const v of [0, 5, 10, 15, 20]) out.push(line(X(v), 26, X(v), 26 + rows.length * 21), T(X(v), 44 + rows.length * 21, v, { anchor: "middle" }));
  rows.forEach((r, i) => {
    const y = 30 + i * 21, tip = `${r.name}: Adam ${r.adam.toFixed(2)} kJ, L-BFGS ${r.lbfgs.toFixed(2)} kJ, ${r.s.toFixed(0)} s`;
    out.push(T(202, y + 11, r.name, { anchor: "end", fill: INK }));
    const both = r.lbfgs > 0.05; // the Adam-only attempt spends under 2 J after Adam
    out.push(barH(X(0), y, X(r.adam) - X(0) - (both ? 2 : 0), h, PALE, tip, !both));
    if (both) out.push(barH(X(r.adam), y, X(r.kJ) - X(r.adam), h, PINN, tip));
    out.push(T(X(r.kJ) + 6, y + 11, r.kJ.toFixed(1)));
  });
  const b = 66 + rows.length * 21;
  out.push(T(460, b, "Energy of one training attempt (kJ, CPU package plus GPU board)", { anchor: "middle" }), key(210, b + 26, [[PALE, "Adam"], [PINN, "L-BFGS"]]));
  return svg(b + 36, "Stacked bars of Adam and L-BFGS energy for seventeen W0 training attempts.", out.join(""));
}

function gateChart() {
  const X = (v) => log(v, 2e-4, 1e-1, 190, 700), out = [], rows = [gates[0], gates[2], gates[4], gates[5]];
  for (const [v, s] of [[1e-3, "0.001"], [1e-2, "0.01"], [1e-1, "0.1"]]) out.push(line(X(v), 34, X(v), 206), T(X(v), 224, s, { anchor: "middle" }));
  for (const [v, s] of [[1e-2, "target 1e-2"], [1e-3, "target 1e-3"]]) out.push(target(X(v), 34, X(v), 206), T(X(v), 26, s, { anchor: "middle" }));
  rows.forEach((g, i) => {
    const y = 58 + i * 42, c = g.method === "pinn" ? PINN : CLAS;
    out.push(T(180, y + 4, g.name, { anchor: "end", fill: INK, size: 13 }), line(X(g.mean), y, X(g.worst), y, c, 2), dot(X(g.mean), y, c, `${g.name}: mean ${sci(g.mean)}`, true), dot(X(g.worst), y, c, `${g.name}: worst ${sci(g.worst)}`), T(X(g.worst) + 11, y + 4, sci(g.worst), { fill: INK }));
  });
  out.push(T(445, 244, "Relative L2 error over the 20 held-out pairs (log scale)", { anchor: "middle" }), key(190, 270, [[SOFT, "Mean", true], [SOFT, "Worst, which decides the gate"], [PINN, "PINN"], [CLAS, "Classical"]]));
  return svg(280, "Mean and worst held-out error of four W0 models against the two accuracy targets.", out.join(""));
}

function ledger() {
  const X = (v) => 250 + (v / 100) * 440, out = [], n = studyEnergy.length;
  for (const v of [0, 25, 50, 75, 100]) out.push(line(X(v), 14, X(v), 18 + n * 30), T(X(v), 36 + n * 30, v, { anchor: "middle" }));
  studyEnergy.forEach((g, i) => {
    const y = 20 + i * 30, p = g["package-0"], q = g["gpu-0"], tip = `${g.name}: CPU package ${p.toFixed(1)} kJ, GPU board ${q ? q.toFixed(1) + " kJ" : "not metered"}`;
    out.push(T(242, y + 14, g.name, { anchor: "end", fill: INK }), barH(X(0), y, X(p) - X(0) - (q ? 2 : 0), 18, SOFT, tip, !q));
    if (q) out.push(barH(X(p), y, Math.max(1.5, X(p + q) - X(p)), 18, "#b4b4b8", tip));
    out.push(T(X(p + q) + 6, y + 14, (p + q).toFixed(1)));
  });
  const b = 58 + n * 30;
  out.push(T(470, b, "Energy used by the study so far (kJ, whole run windows)", { anchor: "middle" }), key(250, b + 26, [[SOFT, "CPU package"], ["#b4b4b8", "GPU board, where metered"]]));
  return svg(b + 36, "Bars of the study's measured energy grouped by activity.", out.join(""));
}

function query() {
  const X = (v) => 210 + (v / 30) * 480, out = [];
  for (const v of [0, 5, 10, 15, 20, 25, 30]) out.push(line(X(v), 14, X(v), 200), T(X(v), 218, v, { anchor: "middle" }));
  w1Query.forEach((q, i) => { const y = 20 + i * 30, c = q.method === "pinn" ? PINN : CLAS; out.push(T(202, y + 14, q.name, { anchor: "end", fill: INK }), barH(X(0), y, X(q.J) - X(0), 18, c, `${q.name}: about ${q.J} J per query`), T(X(q.J) + 6, y + 14, q.J.toFixed(1))); });
  out.push(T(450, 238, "Energy of one W1 query (J, CPU package plus GPU board, estimates)", { anchor: "middle" }), key(210, 264, [[PINN, "PINN, short timing run"], [CLAS, "Classical, before the interpolation fix"]]));
  return svg(274, "Bars of estimated energy per W1 query for four PINN placements and two classical settings.", out.join(""));
}

function progress() {
  const steps = [
    ["Check the solver", "order near 2", 2], ["W0 pilot", "PINN missed its gate", 2], ["W0 split check", "passes 1e-2", 2], ["W1 references", "error 2.4e-5", 2], ["W1 classical sweep", "to be run again", 1], ["W1 step cost", "CPU is cheaper", 2],
    ["W1 budget cap", "needs approval", 0], ["W1 recipe search", "seed 0", 0], ["Predict N*", "before full training", 0], ["Train and gate", "seeds 0, 1 and 2", 0], ["Query trials", "both methods", 0], ["Break-even", "N* with interval", 0],
  ];
  const out = [], look = [["#fff", "#8a8a8f", INK, true], ["#cfe3f0", PINN, INK, false], [PINN, PINN, "#fff", false]];
  steps.forEach(([a, b, s], i) => {
    const x = 14 + (i % 6) * 124, y = 16 + Math.floor(i / 6) * 84, [fill, stroke, ink, dash] = look[s];
    out.push(`<rect x="${x}" y="${y}" width="112" height="56" rx="6" fill="${fill}" stroke="${stroke}" stroke-width="1.2" ${dash ? 'stroke-dasharray="4 3"' : ""}/>`, T(x + 56, y + 24, a, { size: 11.5, anchor: "middle", fill: ink, weight: 600 }), T(x + 56, y + 41, b, { size: 10.5, anchor: "middle", fill: s === 2 ? "#fff" : SOFT }));
    if (i % 6 < 5) out.push(line(x + 112, y + 28, x + 124, y + 28, "#8a8a8f", 1.3));
  });
  out.push(`<path d="M746 44H752V86H8V128H14" fill="none" stroke="#8a8a8f" stroke-width="1.3"/>`);
  [[2, "Done, with a record"], [1, "Done, provisional"], [0, "Not run"]].forEach(([s, name], i) => out.push(`<rect x="${14 + i * 170}" y="176" width="16" height="12" rx="2" fill="${look[s][0]}" stroke="${look[s][1]}" ${look[s][3] ? 'stroke-dasharray="3 2"' : ""}/>`, T(36 + i * 170, 187, name)));
  return svg(200, "Twelve steps of the study in order. Six have records, and the W1 budget approval and everything after it has not run.", out.join(""));
}

const table = (head, rows) => ({ head, rows });
const kj = (v) => v.toFixed(2);
export const charts = [
  { file: "outcomes", fig: "2", title: "Six ways the comparison can end", svg: outcomes(), caption: "The same six cases as the bench, drawn as cost lines. The shaded part is the range the trials would cover. The numbers are invented to show the shapes; no W1 break-even has been measured." },
  { file: "training-states", fig: "3", title: "The states of one training attempt", svg: states(), caption: `Labels are the ones the code writes. All ${stops.budget_done} recorded trainings, short step-cost runs included, ended on their fixed budget. The dashed states exist in the code but no recorded run has reached them.` },
  { file: "recipe-path", fig: "4", title: "More training alone did not lower the error", svg: path(), caption: "Twelve W0 attempts whose validation error is written in the research plan. The longest run used eight times the energy of the base recipe and had about the same error. Raising the weight of the cooled faces lowered the error at the same energy. Splitting the network at the heat layer lowered it again, for 1.6 to 2.5 times the energy of the picked recipe. Five attempts are left out because their exact values are only in raw files on the pilot machine.", table: table(["Attempt", "kJ", "Validation error"], training.map((t) => [t.name, kj(t.kJ), t.error ?? "not in the documents"])) },
  { file: "training-energy", fig: "5", title: "Where the training energy goes", svg: phases(), caption: "Energy in the training window of all 17 W0 attempts. L-BFGS takes about half or more in every attempt that uses it, except the one with 30,000 Adam steps. Every attempt counts as PINN setup cost: the 15 pilot attempts for W0 and the two split-network checks for W1.", table: table(["Attempt", "Adam kJ", "L-BFGS kJ", "Total kJ", "Seconds"], training.map((t) => [t.name, kj(t.adam), kj(t.lbfgs), kj(t.kJ), t.s.toFixed(0)])) },
  { file: "gate-errors", fig: "7", title: "The worst pair decides", svg: gateChart(), caption: "Mean and worst error at the held-out gate. The split network's mean (1.06e-3) is just above the tighter target and its worst is well above it, so it misses 1e-3 on either reading. The 22-cell solver was judged only at 1e-2, the target it was chosen for.", table: table(["Model", "Target", "Mean", "Worst", "Gate"], gates.map((g) => [g.name, g.target.toExponential(0), sci(g.mean), sci(g.worst), g.passes ? "passed" : "missed"])) },
  { file: "query-signal", fig: "8", title: "An early W1 signal, not a result", svg: query(), caption: "Estimates from short timing runs. The PINN values are upper estimates, because they include an error check. The classical values include an estimated 16 W for the idle GPU board and will fall once the solver stops rebuilding its interpolation in every query. If the trials confirm this order, W1 may have no crossing.", table: table(["Method", "J per query"], w1Query.map((q) => [q.name, q.J])) },
  { file: "study-energy", fig: "9", title: "What the study itself has used", svg: ledger(), caption: "Run windows in the study ledger. The W1 sweep and references metered only the CPU package. This is the cost of doing the research, and it is kept apart from the setup cost in the break-even formula.", table: table(["Activity", "CPU package kJ", "GPU board kJ"], studyEnergy.map((g) => [g.name, kj(g["package-0"]), g["gpu-0"] ? kj(g["gpu-0"]) : "not metered"])) },
  { file: "progress", fig: "10", title: "Where the study stands", svg: progress(), caption: "Status on 22 December 2026, from the run records and the research plan. Everything after the budget cap waits for approval." },
];
