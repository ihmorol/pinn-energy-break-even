// One picture per station. The words, captions and code lines come from content.json, never from here.
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { C, T, R, O, L, P, I, panel, card, chip, chipW, stamp, big, mark, arrow, curve, Scene, codeWindow, problems } from "./lib.mjs";

export const content = JSON.parse(fs.readFileSync("content.json", "utf8"));
const { meta } = content;
const cache = {};
const source = (f) => (cache[f] ??= execFileSync("git", ["show", `${meta.commit}:${f}`], { encoding: "utf8" }).split(/\r?\n/));
const YP = 625; // top of the picture area under a code window

function code(s) { // pages: [first beat, first block, end block]; a later page covers the one before it
  const { file, lines, pages = [[1, 0, lines.length]] } = s.station.code, hl = s.station.beats.map((b) => b.hl);
  pages.forEach(([first, lo, hi], k) => {
    const end = pages[k + 1]?.[0] ?? Infinity;
    const bottom = codeWindow(s, pages.length > 1 ? `Code window ${k + 1}` : "Code window", k ? first : 0, file, source(file), lines.slice(lo, hi),
      hl.slice(0, end - 1).map((h, i) => (i + 1 >= first ? h : null)), { minH: pages.length > 1 ? 456 : 0 });
    if (bottom > 590) problems.push(`${s.station.id}: code window ends at ${bottom}`);
  });
}
const row = (n, x, w, gap) => Array.from({ length: n }, (_, i) => x + i * (w + gap));
const LAYERS = [["Upper layer", "k = 1", C.paper], ["Heat layer", "k = 1", C.orange], ["Bottom layer", "k = 20", C.calm]];
const slab = (x, y, w, h, fill, t, note) => [...panel(x, y, w, h, fill, { r: 10 }), ...(t ? [T(x + 20, y, w * 0.6, h, t, 28, { font: "b" })] : []), ...(note ? [T(x + w * 0.62, y, w * 0.38 - 20, h, note, 26, { align: "r" })] : [])];
const net = (x, y, w, h, cols, colors) => {
  const pos = cols.map((n, i) => Array.from({ length: n }, (_, k) => [x + (w * i) / (cols.length - 1), y + h / 2 + (k - (n - 1) / 2) * (h / Math.max(...cols))]));
  const lines = pos.slice(1).flatMap((c, i) => c.flatMap((q) => pos[i].map((p) => L([p, q], { sw: 1.5, color: C.soft }))));
  return [lines, pos.flatMap((c, i) => c.map(([a, b]) => O(a, b, 13, colors[i])))].flat(2);
};
const bars = (s, items, { x, y, w, h, gap, max }) => items.forEach(([name, v, label, fill, b, o = {}], i) => { // bars standing on y+h
  const bh = Math.max(6, (v / max) * h), bx = x + i * (w + gap);
  s.add(`Bar ${name}`, b, [R(bx, y + h - bh, w, bh, fill), T(bx - gap / 2 + 4, y + h - bh - 60, w + gap - 8, 54, label, 34, { font: "b", align: "c" }), T(bx - gap / 2 + 4, y + h + 10, w + gap - 8, 76, name, 26, { color: C.soft, align: "c", va: "t" })], o);
});

const draw = {
  "01"(s) {
    s.add("Title card", 1, [panel(260, 170, 1400, 330), T(310, 190, 1300, 250, meta.title, 56, { font: "b", align: "c" }), T(310, 436, 1300, 46, "Green Computing project", 28, { color: C.soft, align: "c" })], { d: 0.2 });
    meta.names.forEach((n, i) => s.add(`Name ${n}`, 2, chip(100 + i * 440, 560, n, C.blue, { w: 400, h: 62, size: 28 }), { d: 0.15 * i, f: 0.08 + 0.2 * i }));
    s.add("Status stamp", 3, stamp(960, 760, "No break-even result yet"), { rot: -2, f: 0.45, d: 0.4 });
  },
  "02"(s) {
    LAYERS.forEach(([t, , f], i) => s.add(t, 1, slab(110, 190 + i * 100, 470, 86, f, t), { d: 0.15 * (2 - i) }));
    s.flow("Heat dot 1", 1, [[250, 330], [250, 170]], { d: 1.2, fill: C.coral, dur: 1.6, loop: 2.2 }).flow("Heat dot 2", 1, [[430, 330], [430, 170]], { d: 1.7, fill: C.coral, dur: 1.6, loop: 2.2 });
    [["Weak cooling", C.coral], ["Medium cooling", C.yellow], ["Strong cooling", C.blue]].forEach(([t, f], i) => s.add(t, 2, [...panel(690 + i * 380, 200, 340, 250), T(710 + i * 380, 210, 300, 56, t, 28, { font: "b", align: "c" }), ...Array.from({ length: 15 }, (_, k) => R(740 + i * 380 + (k % 5) * 48, 280 + ((k / 5) | 0) * 48, 46, 46, [f, f, C.paper, C.calm][(k * 7 + i) % 4 > 1 ? ((k + i) % 3) + 1 : 0], { sw: 1.5 }))], { d: 0.2 * i }));
    s.add("Training block", 3, [...panel(110, 545, 470, 300, C.orange), T(130, 565, 430, 90, "About 2 hours of training", 34, { font: "b", align: "c" }), T(130, 660, 430, 60, "one published chip model", 26, { align: "c" })], { f: 0.55, d: 0.8 });
    s.add("Quick answer", 3, chip(150, 760, "then a quick answer", C.blue, { w: 390 }));
    ["Training", "Tuning search", "Failed runs"].forEach((t, i) => s.add(t, 4, card(690, 545 + i * 104, 420, 90, { title: t, icon: ["brain", "settings", "x"][i], fill: [C.orange, C.orange, C.coral][i], size: 30 }), { d: 0.2 * i, f: 0.12 + 0.17 * i }));
    s.add("Paper wall", 5, [T(1180, 535, 340, 44, "59 papers collected", 28, { font: "b", va: "t" }), ...Array.from({ length: 59 }, (_, k) => R(1184 + (k % 10) * 33, 585 + ((k / 10) | 0) * 43, 25, 35, C.calm, { sw: 2 }))]);
    s.wake("Empty slot", 6, [...panel(1560, 545, 270, 300, C.yellow), T(1574, 560, 242, 90, "Both methods metered", 28, { font: "b", align: "c" }), T(1574, 655, 242, 170, "one machine\nsame accuracy\nevery attempt", 25, { align: "c" })], { from: 5 });
  },
  "03"(s) {
    const a = (n, b, p) => s.add(n, b, [L(p, { arrow: true })], { fx: "draw", d: 0.3 });
    s.wake("Query", 1, card(100, 400, 280, 170, { title: "Query", note: "one cooling setting", icon: "temperature", fill: C.blue }));
    s.wake("Classical solver", 2, card(520, 210, 340, 180, { title: "Classical solver", note: "works out each case", icon: "grid-dots", fill: C.orange, size: 30 }));
    s.wake("Neural network", 3, card(520, 590, 340, 180, { title: "Neural network", note: "trained once, then one pass", icon: "brain", fill: C.orange, size: 30 }));
    s.wake("Accuracy gate", 4, card(980, 390, 250, 190, { title: "Gate", note: "the same check for both", icon: "target" }));
    s.wake("Meter", 5, card(1310, 390, 240, 190, { title: "Meter", note: "joules and seconds", icon: "gauge" }));
    s.wake("Break-even", 6, [...panel(1620, 340, 210, 290, C.yellow), T(1630, 350, 190, 60, "Break-even", 30, { font: "b", align: "c" }), L([[1650, 590], [1800, 440]], { color: C.ink }), L([[1650, 520], [1800, 480]], { color: C.kw }), T(1630, 590, 190, 36, "or none", 24, { align: "c" })]);
    a("Arrow to classical", 2, [[384, 440], [512, 330]]); a("Arrow to network", 3, [[384, 540], [512, 660]]);
    a("Arrow classical to gate", 4, [[868, 320], [972, 430]]); a("Arrow network to gate", 4, [[868, 660], [972, 550]]);
    a("Arrow to meter", 5, [[1238, 485], [1302, 485]]); a("Arrow to break-even", 6, [[1558, 485], [1612, 485]]);
    s.flow("Query dot 1", 2, [[384, 440], [512, 330]], { d: 0.9 }).flow("Query dot 2", 3, [[384, 540], [512, 660]], { d: 0.9 });
    s.flow("Wrong answer", 4, [[868, 660], [972, 550], [1010, 800]], { d: 1, f: 0.5, dur: 1.6, fill: C.coral });
    s.add("Wrong answer label", 4, chip(1010, 790, "Fast but wrong: turned away", C.coral, { mid: true }), { d: 1.6, f: 0.62 });
    s.flow("Passed answer", 5, [[1238, 485], [1302, 485]], { d: 0.9, dur: 0.8, fill: C.blue });
  },
  "04"(s) {
    s.add("Heat equation", 1, card(100, 180, 360, 130, { title: "Heat equation", icon: "math-function", fill: C.yellow, size: 30 }));
    s.add("Network", 1, card(620, 180, 330, 130, { title: "PINN", icon: "brain", fill: C.orange, size: 38 }), { d: 0.3 });
    s.add("Arrow equation", 1, arrow(468, 245, 612, 245), { fx: "draw", d: 0.5 });
    s.add("Solved examples", 1, [...card(100, 350, 360, 110, { title: "Solved examples", icon: "book", size: 28 }), ...mark(500, 405, false)], { d: 0.9, f: 0.65 });
    const X = [1130, 1500];
    s.add("Ground line", 2, [L([[1040, 740], [1830, 740]]), T(1080, 750, 330, 50, "PINN", 30, { font: "b", align: "c" }), T(1450, 750, 330, 50, "Classical", 30, { font: "b", align: "c" })], { fx: "fade" });
    s.add("PINN setup", 2, [R(X[0], 500, 230, 240, C.orange), T(X[0], 500, 230, 240, "setup", 32, { align: "c" })], { d: 0.2 });
    s.add("Classical setup", 2, [R(X[1], 700, 230, 40, C.blue), T(X[1], 700, 230, 40, "setup", 24, { align: "c" })], { d: 0.35 });
    for (let k = 0; k < 4; k++) s.add(`Query step ${k + 1}`, 3, [R(X[0], 480 - k * 20, 230, 20, C.yellow, { sw: 2 }), R(X[1], 650 - k * 50, 230, 50, C.yellow, { sw: 2 })], { d: 0.2 * k, f: 0.1 + 0.2 * k });
    s.add("Query label", 3, chip(1430, 330, "each step = one query", C.yellow, { mid: true }), { d: 0.8 });
    s.add("Total formula", 4, [...panel(100, 540, 850, 250, C.yellow), T(130, 560, 790, 80, "Total cost", 40, { font: "b", align: "c" }), T(130, 645, 790, 110, "setup cost + queries × query cost", 40, { align: "c" })]);
  },
  "05"(s) {
    LAYERS.forEach(([t, , f], i) => s.add(t, 1, slab(110, 190 + i * 125, 640, 110, f, t), { d: 0.15 * (2 - i) }));
    s.add("Ten sources", 1, Array.from({ length: 10 }, (_, k) => R(400 + k * 33, 345, 24, 52, C.coral, { sw: 2 })), { d: 0.8, f: 0.6 });
    s.add("Width label", 1, [L([[110, 580], [750, 580]], { sw: 3 }), L([[110, 568], [110, 592]], { sw: 3 }), L([[750, 568], [750, 592]], { sw: 3 }), T(330, 588, 200, 44, "1 mm", 28, { align: "c" })], { d: 0.4, fx: "fade" });
    LAYERS.forEach(([, k], i) => s.add(`Conductivity ${i + 1}`, 2, chip(775, 220 + i * 125, k, i === 2 ? C.yellow : C.paper), { d: 0.15 * i, f: 0.5 }));
    s.add("Total heat", 2, chip(110, 650, "13 mW in total", C.coral, { w: 300 }));
    const M = 400, x0 = 1000, y0 = 180;
    const src = [[.36, .46, .13, .53, 1], [.37, .77, .15, .25, 1], [.19, .39, .63, .83, 2], [.38, .63, .44, .60, 2], [.48, .68, .11, .31, 2], [.70, .86, .70, .95, 2], [.01, .17, .69, .94, 4], [.29, .54, .12, .28, 4], [.38, .58, .70, .90, 4], [.63, .83, .65, .85, 4]];
    s.add("Sources from above", 3, [...panel(x0, y0, M, M, C.calm, { r: 8 }), ...src.map(([a, b, c, d, q]) => R(x0 + a * M, y0 + M - d * M, (b - a) * M, (d - c) * M, q === 4 ? C.orange : q === 2 ? C.yellow : C.paper, { sw: 2 })), T(x0, y0 + M + 14, M, 40, "The sources seen from above", 26, { color: C.soft, align: "c" })]);
    s.add("Peak", 3, big(1470, 190, 340, 200, "12.1 K", "hottest point, middle cooling"), { d: 0.5, f: 0.4 });
    s.add("Weak cooling bar", 4, [R(1470, 440, 340, 56, C.coral), T(1480, 440, 320, 56, "weak: 21.9 K", 28, { font: "b" })], { f: 0.25 });
    s.add("Strong cooling bar", 4, [R(1470, 520, 137, 56, C.blue), T(1620, 520, 210, 56, "strong: 8.8 K", 28, { font: "b" })], { d: 0.4, f: 0.7 });
    s.add("Input chip", 5, chip(460, 650, "In: top h, bottom h", C.blue, { w: 370 }));
    s.add("Output chip", 5, chip(880, 650, "Out: 571,256 temperatures", C.yellow, { w: 440 }), { d: 0.4, f: 0.5 });
    s.add("W0 pilot", 6, [...panel(110, 735, 1300, 150), T(135, 745, 260, 130, "W0", 60, { font: "b" }), R(270, 755, 300, 110, C.orange, { r: 8 }), T(270, 755, 300, 110, "one block, heat changes with height", 25, { align: "c" }), L(curve((t) => [620 + t * 300, 850 - 80 * Math.sin(Math.PI * t)], 0, 1), { color: C.kw, sw: 6 }), T(960, 750, 430, 120, "exact answer known", 32, { font: "b" })]);
    s.add("Pilot stamp", 6, stamp(1640, 805, "Pilot"), { rot: -2, d: 0.5 });
  },
  "06"(s) {
    s.add("Heat equation card", 1, [...panel(100, 170, 560, 240, C.yellow), T(120, 180, 520, 60, "Heat equation", 32, { font: "b", align: "c" }), T(120, 240, 520, 90, "∇ · (k ∇θ) + q = 0", 46, { align: "c" }), T(120, 332, 520, 60, "flow out balances heat made inside", 26, { color: C.soft, align: "c" })]);
    s.add("Small piece", 1, [R(810, 210, 170, 170, C.orange, { r: 10 }), T(810, 210, 170, 170, "heat q", 32, { font: "b", align: "c" })], { d: 0.3 });
    s.add("Heat leaves", 1, [...arrow(990, 295, 1060, 295), ...arrow(800, 295, 730, 295), ...arrow(895, 200, 895, 140), ...arrow(895, 390, 895, 450)], { d: 0.9, f: 0.6, fx: "fade" });
    s.add("Cooling card", 2, [...panel(1190, 170, 630, 240, C.blue), T(1210, 180, 590, 60, "Cooling rule", 32, { font: "b", align: "c" }), T(1210, 240, 590, 90, "heat out = h × θ", 46, { align: "c" }), T(1210, 332, 590, 60, "h: how strong the cooling is", 26, { align: "c" })]);
    s.add("Bend plot", 3, [...panel(100, 510, 800, 370, C.calm), L([[500, 530], [500, 860]], { dash: true, sw: 3, color: C.soft }), T(160, 520, 300, 50, "layer A", 28, { color: C.soft, align: "c" }), T(540, 520, 300, 50, "layer B", 28, { color: C.soft, align: "c" })]);
    s.add("Temperature curve", 3, [L([[140, 830], [500, 760], [860, 590]], { sw: 7, color: C.kw })], { fx: "draw", d: 0.4 });
    s.add("Bend mark", 3, [O(500, 760, 16, C.yellow), T(520, 775, 340, 60, "same value, new slope", 26, { font: "b" })], { d: 1, f: 0.55 });
    s.add("Full temperature", 4, [R(1040, 530, 170, 340, C.paper), R(1040, 530, 170, 14, C.coral), T(1040, 560, 170, 310, "298 K", 34, { font: "b", align: "c" })]);
    s.add("Zoom lines", 4, [L([[1215, 530], [1420, 530]], { sw: 3, dash: true }), L([[1215, 544], [1420, 870]], { sw: 3, dash: true })], { fx: "draw", d: 0.4 });
    s.add("Only the rise", 4, [R(1430, 530, 170, 340, C.coral), T(1430, 530, 170, 340, "12 K", 44, { font: "b", align: "c" }), T(1620, 620, 210, 150, "the rise: what we compare", 28, {})], { d: 0.7, f: 0.4 });
  },
  "07"(s) {
    const st = [["Fix the problem", "flag", "split the settings into groups"], ["Check the solver", "list-check", "half the cell, about a quarter of the error"], ["Pick the baseline", "grid-dots", "cheapest one that is accurate enough"], ["Train the PINN", "brain", "log every attempt"], ["Gate", "target", "20 settings never used before"], ["Meter", "gauge", "joules, seconds, break-even"]];
    const at = (i) => [130 + (i % 3) * 580, i < 3 ? 170 : 490];
    st.forEach(([t, ic, n], i) => { const [x, y] = at(i); s.wake(`${i + 1}. ${t}`, i + 1, card(x, y, 470, 210, { title: `${i + 1}. ${t}`, note: n, icon: ic, fill: [C.paper, C.blue, C.blue, C.orange, C.yellow, C.yellow][i], ns: 28 })); });
    [[0, 1], [1, 2], [3, 4], [4, 5]].forEach(([a, b]) => s.add(`Arrow ${a + 1} to ${b + 1}`, b + 1, arrow(at(a)[0] + 480, at(a)[1] + 105, at(b)[0] - 10, at(b)[1] + 105), { fx: "draw" }));
    s.add("Arrow 3 to 4", 4, [L([[1525, 392], [1525, 435], [365, 435], [365, 480]], { arrow: true })], { fx: "draw" });
    s.add("Failure exit", 6, chip(960, 790, "If one fails, that failure and its cost are the result", C.coral, { mid: true, size: 30, h: 62 }), { d: 0.8, f: 0.55 });
  },
  "08"(s) {
    [["problems.py", "the chip and its settings", "cpu"], ["classical.py", "the classical solver", "grid-dots"], ["pinn.py", "the network", "brain"], ["evaluate.py", "the accuracy check", "target"], ["measure.py", "energy and time", "gauge"], ["crossover.py", "break-even", "scale"]].forEach(([t, n, ic], i) => s.add(t, 1, card(100 + (i % 3) * 580, 150 + ((i / 3) | 0) * 160, 540, 135, { title: t, note: n, icon: ic, fill: C.calm }), { d: 0.12 * i, f: 0.08 * i }));
    s.add("Settings file", 2, card(100, 530, 330, 150, { title: "Settings", note: "one TOML file", icon: "settings", fill: C.blue }));
    s.add("Script", 2, card(560, 530, 360, 150, { title: "Script", note: "meter running", icon: "file-code", fill: C.orange }), { d: 0.3, f: 0.3 });
    s.add("Arrow settings", 2, arrow(440, 605, 550, 605), { fx: "draw", d: 0.5 }); s.flow("Settings dot", 2, [[440, 605], [550, 605]], { d: 1, dur: 0.9 });
    s.add("Record", 3, card(1060, 490, 350, 115, { title: "Record", icon: "database", fill: C.yellow })); s.add("Ledger", 3, card(1060, 625, 350, 115, { title: "Energy ledger", icon: "book", fill: C.yellow, size: 28 }), { d: 0.2 });
    s.add("Arrows to files", 3, [...arrow(930, 590, 1050, 550), ...arrow(930, 625, 1050, 680)], { fx: "draw", d: 0.3 });
    s.flow("Record dot", 3, [[930, 590], [1050, 550]], { d: 0.9 }).flow("Ledger dot", 3, [[930, 625], [1050, 680]], { d: 1.1 });
    s.add("Also when it fails", 3, chip(1450, 585, "also when it fails", C.coral, { w: 330 }), { d: 1.2, f: 0.7 });
    s.add("Key 1", 4, card(100, 770, 440, 105, { title: "Solver check passed", icon: "key", fill: C.blue, size: 28 }));
    s.add("Key 2", 4, card(600, 770, 380, 105, { title: "Gate passed", icon: "key", fill: C.blue, size: 28 }), { d: 0.25 });
    s.add("Arrow keys", 4, arrow(990, 822, 1110, 822), { fx: "draw", d: 0.7 });
    s.add("Trial opens", 4, card(1120, 770, 420, 105, { title: "Trial may start", icon: "door", fill: C.yellow, size: 28 }), { d: 0.9, f: 0.3 });
  },
  "09"(s) {
    code(s);
    const x = 200, y = 640, w = 560, h = 230, pt = (a, b) => [x + a * w, y + h - b * h];
    s.add("Cooling square", 0, [R(x, y, w, h, C.calm), T(x - 105, y, 90, h, "bottom h", 24, { color: C.soft, align: "c" }), T(x, y + h + 4, w, 34, "top h: 333 to 1000", 24, { color: C.soft, align: "c" })], { fx: "none" });
    const dots = (n, b, a, f, r) => s.add(n, b, a.map(([p, q]) => O(...pt(p, q), r, f)), { d: 0.2 });
    dots("Four corners", 1, [[0, 0], [1, 0], [0, 1], [1, 1]], C.orange, 15);
    dots("Validation settings", 2, [[.06, .52], [.93, .31], [.55, .94], [.42, .12], [.29, .76], [.66, .44], [.81, .68], [.18, .27]], C.blue, 12);
    dots("Inner corners", 3, [[.08, .12], [.92, .12], [.08, .88], [.92, .88]], C.yellow, 13);
    dots("Held-out settings", 4, [[.13, .41], [.24, .57], [.35, .33], [.36, .89], [.47, .62], [.48, .38], [.56, .19], [.61, .73], [.69, .09], [.71, .86], [.76, .27], [.78, .51], [.86, .79], [.96, .6], [.22, .07], [.03, .68]], C.orange, 9);
    s.add("Legend corners", 1, [O(870, 665, 13, C.orange), T(900, 640, 880, 50, "4 corners: weak or strong cooling on each face", 28)], { fx: "fade", d: 0.3 });
    s.add("Legend validation", 2, [O(870, 720, 13, C.blue), T(900, 695, 880, 50, "8 validation settings: used to choose", 28)], { fx: "fade", d: 0.3 });
    s.add("Legend inner", 3, [O(870, 775, 13, C.yellow), T(900, 750, 880, 50, "4 more for W1, just inside the corners", 28)], { fx: "fade", d: 0.3 });
    s.add("Legend held-out", 4, [O(870, 830, 9, C.orange), T(900, 805, 880, 50, "16 more for the final test, 20 with the corners", 28)], { fx: "fade", d: 0.3 });
    s.add("No overlap", 5, stamp(1655, 745, "No overlap allowed", C.coral, 30), { rot: -2 });
    s.add("Positions note", 0, [T(870, 862, 900, 36, "Dot positions are only an illustration.", 24, { color: C.soft })], { fx: "none" });
  },
  "10"(s) {
    code(s);
    s.add("Two cells", 1, [...panel(120, YP + 20, 240, 200, C.calm, { r: 6 }), R(360, YP + 20, 240, 200, C.orange), T(120, YP + 225, 240, 44, "cell A", 28, { align: "c" }), T(360, YP + 225, 240, 44, "cell B", 28, { align: "c" })]);
    s.add("Halves", 2, [R(240, YP + 20, 120, 200, C.yellow), R(360, YP + 20, 120, 200, C.yellow), T(240, YP + 20, 120, 70, "half A", 26, { align: "c" }), T(360, YP + 20, 120, 70, "half B", 26, { align: "c" })], { fx: "fade" });
    s.add("Sum of resistances", 3, [T(660, YP + 30, 420, 60, "resistance A", 30, { align: "c" }), T(660, YP + 85, 420, 40, "+", 32, { align: "c", font: "b" }), T(660, YP + 125, 420, 60, "resistance B", 30, { align: "c" }), T(660, YP + 190, 420, 70, "like pipes in a row", 26, { color: C.soft, align: "c" })], { d: 0.3 });
    s.add("Centre dots", 3, [O(240, YP + 150, 12, C.ink), O(480, YP + 150, 12, C.ink)], { fx: "fade" });
    s.flow("Heat crosses", 3, [[240, YP + 150], [480, YP + 150]], { d: 0.6, dur: 1.6, fill: C.coral, loop: 2.4 });
    const n = 9, c = 27, mx = 1190, my = YP + 14, cell = (i, j, f) => R(mx + j * c, my + i * c, c, c, f, { sw: 1.5 });
    s.add("Matrix", 4, [R(mx, my, n * c, n * c, C.paper), ...[...Array(n)].flatMap((_, i) => [-3, -1, 0, 1, 3].filter((k) => i + k >= 0 && i + k < n).map((k) => cell(i, i + k, k ? C.calm : C.blue))), T(mx + n * c + 24, my, 330, 110, "one row per cell, mostly empty", 28)]);
    s.add("Cooled cells", 5, [cell(0, 0, C.yellow), cell(8, 8, C.yellow), O(mx + n * c + 40, my + 166, 13, C.yellow), T(mx + n * c + 66, my + 126, 300, 90, "only the cooled cells change", 28)]);
  },
  "11"(s) {
    code(s);
    s.add("LU", 1, card(110, YP + 15, 400, 230, { title: "LU", note: "direct, in one go\ngood for small problems", icon: "bolt", fill: C.blue, size: 40, ns: 28 }));
    s.add("CG", 2, [...panel(570, YP + 15, 560, 230), T(590, YP + 20, 520, 56, "CG: better with every step", 30, { font: "b" }), ...[130, 84, 54, 34, 20, 11].map((h, i) => R(600 + i * 86, YP + 225 - h, 60, h, i === 5 ? C.blue : C.orange))]);
    s.add("Multigrid", 3, [...[8, 4, 2].flatMap((n, k) => Array.from({ length: n * n }, (_, i) => R(1190 + k * 150 + (i % n) * (130 / n), YP + 30 + ((i / n) | 0) * (130 / n), 130 / n, 130 / n, C.calm, { sw: 1.5 }))), T(1180, YP + 170, 450, 76, "fine to rough grids, built once", 28, { align: "c" })]);
    s.add("Failed setting", 4, [...mark(1735, YP + 70, false, 44), T(1645, YP + 130, 180, 120, "failed, and kept in the record", 25, { align: "c", va: "t" })]);
  },
  "12"(s) {
    code(s);
    s.add("Network drawing", 1, [...net(150, YP + 5, 560, 210, [5, 6, 6, 6, 1], [C.blue, C.orange, C.orange, C.orange, C.yellow]), T(80, YP + 222, 150, 50, "5 in", 26, { align: "c" }), T(250, YP + 222, 360, 50, "3 hidden layers of 64", 26, { align: "c" }), T(640, YP + 222, 160, 50, "1 out", 26, { align: "c" })]);
    s.add("Smooth curve", 2, [...panel(850, YP + 10, 290, 160, C.calm), L(curve((t) => [870 + t * 250, YP + 90 - 60 * Math.tanh(6 * (t - 0.5))], 0, 1), { sw: 6, color: C.kw })]);
    s.add("Same start", 2, chip(995, YP + 195, "same seed, same start", C.paper, { mid: true, size: 24, w: 330 }), { d: 0.5 });
    s.add("Scaling", 3, [R(1210, YP + 40, 60, 24, C.blue), R(1210, YP + 90, 210, 24, C.blue), ...arrow(1300, YP + 140, 1300, YP + 180), T(1190, YP + 185, 250, 60, "−1 to 1", 34, { font: "b", align: "c" })]);
    ["Upper network", "Heat network", "Bottom network"].forEach((t, i) => s.add(t, 4, card(1490, YP + 5 + i * 92, 340, 78, { title: t, icon: "brain", fill: [C.paper, C.orange, C.calm][i], size: 28 }), { d: 0.15 * i }));
  },
  "13"(s) {
    code(s);
    s.add("Bend", 1, [...panel(100, YP + 10, 330, 190, C.calm), L(curve((t) => [130 + t * 270, YP + 185 - 140 * Math.sin(Math.PI * t)], 0, 1), { sw: 6, color: C.kw }), L([[190, YP + 35], [340, YP + 35]], { dash: true, sw: 4 }), T(100, YP + 210, 330, 44, "slope and bend", 26, { align: "c" })]);
    s.add("Balance", 2, [R(500, YP + 60, 90, 150, C.orange), R(610, YP + 90, 90, 120, C.blue), T(475, YP + 212, 130, 44, "source", 26, { align: "c" }), T(605, YP + 212, 100, 44, "bend", 26, { align: "c" })]);
    s.add("Leftover", 2, [R(720, YP + 180, 90, 30, C.coral), T(705, YP + 212, 125, 44, "left over", 26, { align: "c" })], { d: 0.7, f: 0.65 });
    [["Upper", C.paper], ["Heat", C.orange], ["Bottom", C.calm]].forEach(([t, f], i) => s.add(`Layer ${t}`, 0, [R(900, YP + 30 + i * 70, 330, 70, f), T(900, YP + 30 + i * 70, 330, 70, t, 26, { align: "c" })], { fx: "none" }));
    s.add("Cooled faces", 3, [R(892, YP + 18, 346, 18, C.blue), R(892, YP + 234, 346, 18, C.blue)], { fx: "fade" });
    s.add("Joints", 4, [R(892, YP + 92, 346, 16, C.yellow), R(892, YP + 162, 346, 16, C.yellow)], { fx: "fade" });
    [["equation", C.coral], ["cooling", C.blue], ["joints", C.yellow]].forEach(([t, f], i) => s.add(`Part ${t}`, 5, chip(1290, YP + 30 + i * 74, t, f, { w: 210 }), { d: 0.15 * i }));
    s.add("Loss", 5, [...arrow(1515, YP + 130, 1575, YP + 130), ...big(1585, YP + 25, 235, 210, "loss", "one number", C.yellow)], { d: 0.7, f: 0.4 });
  },
  "14"(s) {
    code(s);
    const rnd = [...Array(46)].map((_, i) => [Math.abs(Math.sin(i * 12.9898 + 4) * 43758.5453) % 1, Math.abs(Math.sin(i * 78.233 + 1) * 43758.5453) % 1]);
    s.add("Random points", 1, [R(100, YP + 15, 330, 200, C.calm), ...rnd.map(([a, b]) => O(115 + a * 300, YP + 30 + b * 170, 6, C.orange, { sw: 1.5 })), T(100, YP + 220, 330, 44, "new points every step", 26, { align: "c" })]);
    const f = (t) => [490 + t * 300, YP + 200 - 170 * (2 * t - 1.15) ** 2 / 1.33];
    s.add("Error valley", 2, [L(curve(f, 0, 1), { sw: 5 }), T(480, YP + 220, 320, 44, "small steps downhill", 26, { align: "c" })]);
    s.flow("Training step", 2, curve(f, 0, 0.56, 8).map(([x, y]) => [x + 6, y - 16]), { d: 0.5, dur: 2, loop: 3, fill: C.yellow, r: 14 });
    s.add("Loss and error", 3, [...stamp(1000, YP + 80, "loss ≠ error", C.coral, 30), T(870, YP + 130, 260, 90, "so we check the real error", 26, { align: "c" })], { rot: 0 });
    s.add("Adam", 4, card(1190, YP + 15, 290, 105, { title: "1. Adam", note: "", icon: "repeat", fill: C.orange, size: 30 }));
    s.add("L-BFGS", 4, card(1190, YP + 145, 290, 105, { title: "2. L-BFGS", icon: "route", fill: C.orange, size: 30 }), { d: 0.25 });
    s.add("Best version", 5, card(1540, YP + 60, 290, 150, { title: "Best version kept", note: "lowest validation error", icon: "flag", fill: C.yellow, size: 28, ns: 24 }));
  },
  "15"(s) {
    code(s);
    const f = (t) => [130 + t * 420, YP + 190 - 130 * Math.sin(Math.PI * t)], g = (t) => [130 + t * 420, YP + 190 - 165 * Math.sin(Math.PI * t) ** 1.2];
    s.add("Distance", 1, [P([...curve(f, 0, 1), ...curve(g, 1, 0)], C.coral, { stroke: null }), L(curve(f, 0, 1), { sw: 5 }), L(curve(g, 0, 1), { sw: 5, color: C.kw }), T(130, YP + 205, 420, 44, "answer against reference", 26, { align: "c" })]);
    const e = [.2, .3, .15, .4, .35, .25, .5, .3, .2, .45, .35, .3, .95, .25, .4, .2, .3, .5, .35, .25], X = (i) => 670 + i * 34, Y = (v) => YP + 220 - v * 190;
    s.add("One error each", 2, [L([[650, YP + 225], [1340, YP + 225]]), ...e.map((v, i) => O(X(i), Y(v), 11, C.blue)), T(650, YP + 228, 690, 40, "20 cooling settings", 26, { align: "c" })]);
    s.add("Worst one", 3, [O(X(12), Y(.95), 15, C.coral), T(X(12) + 24, Y(.95) - 26, 230, 52, "the worst one", 28, { font: "b" })]);
    s.add("Target line", 4, [L([[650, Y(.65)], [1340, Y(.65)]], { dash: true, color: C.kw })], { fx: "draw" });
    s.add("Target 1%", 4, chip(1420, YP + 60, "target 1%", C.yellow, { w: 330, h: 64, size: 32 }), { d: 0.3 }); s.add("Target 0.1%", 4, chip(1420, YP + 150, "target 0.1%", C.yellow, { w: 330, h: 64, size: 32 }), { d: 0.45 });
  },
  "16"(s) {
    code(s);
    s.add("Processor counter", 1, card(110, YP + 10, 380, 105, { title: "Processor", icon: "cpu", fill: C.orange }), { f: 0.2 }); s.add("Graphics counter", 1, card(110, YP + 140, 380, 105, { title: "Graphics card", icon: "cpu", fill: C.orange }), { d: 0.2, f: 0.3 });
    s.add("Start mark", 1, [L([[590, YP + 30], [590, YP + 180]], { sw: 6 }), T(520, YP + 185, 140, 46, "start", 28, { align: "c" })], { d: 0.6, f: 0.7 });
    s.add("Work", 2, [R(600, YP + 70, 440, 70, C.yellow), T(600, YP + 70, 440, 70, "work", 32, { align: "c" })], { fx: "draw" });
    s.add("End mark", 2, [L([[1050, YP + 30], [1050, YP + 180]], { sw: 6 }), T(980, YP + 185, 140, 46, "end", 28, { align: "c" })], { d: 0.7, f: 0.5 });
    s.add("Difference", 3, [...panel(1190, YP + 30, 610, 190, C.blue), T(1210, YP + 45, 570, 80, "end − start", 48, { font: "b", align: "c" }), T(1210, YP + 130, 570, 70, "= joules used", 34, { align: "c" })]);
  },
  "17"(s) {
    code(s);
    const bx = row(5, 110, 200, 22);
    s.add("Block of queries", 1, [R(bx[1], YP + 20, 200, 110, C.yellow), ...Array.from({ length: 24 }, (_, k) => R(bx[1] + 14 + (k % 8) * 22, YP + 36 + ((k / 8) | 0) * 28, 16, 20, C.paper, { sw: 1.5 })), T(bx[1] - 5, YP + 138, 210, 44, "one block", 26, { align: "c" })]);
    s.add("Warm-up block", 2, [R(bx[0], YP + 20, 200, 110, C.shade, { dash: true }), T(bx[0], YP + 20, 200, 110, "warm-up, not counted", 26, { color: C.soft, align: "c" })], { fx: "fade" });
    s.add("Counted blocks", 2, bx.slice(1).flatMap((x, i) => [R(x, YP + 20, 200, 110, C.blue), T(x, YP + 20, 200, 110, `block ${i + 1}`, 28, { align: "c" })]), { d: 0.4 });
    s.add("Per query", 2, [T(560, YP + 138, 660, 50, "energy of the block ÷ its queries", 30, { font: "b", align: "c" })], { d: 0.8, f: 0.6 });
    s.add("Boundary", 3, [R(1290, YP + 5, 530, 175, C.calm, { dash: true, r: 16 }), ...card(1310, YP + 25, 230, 90, { title: "CPU", icon: "cpu", fill: C.orange }), ...card(1565, YP + 25, 230, 90, { title: "GPU", icon: "cpu", fill: C.orange }), T(1310, YP + 128, 490, 46, "one boundary for both methods", 26, { align: "c" })]);
    ["memory not covered", "processor reading is modeled", "no wall meter yet"].forEach((t, i) => s.add(t, 4, chip([110, 560, 1130][i], YP + 208, t, C.coral, { w: [400, 520, 380][i], h: 56 }), { d: 0.2 * i, f: [0.12, 0.35, 0.65][i] }));
  },
  "18"(s) {
    const px = (n) => 210 + n * 1.0, py = (j) => 810 - j * 0.088;
    s.add("Axes", 1, [L([[210, 160], [210, 810], [1270, 810]], { sw: 5 }), T(60, 130, 300, 34, "energy (J)", 26, { color: C.soft, va: "t" }), T(970, 850, 300, 44, "queries", 28, { color: C.soft, align: "r" }), ...[200, 400, 600, 800, 1000].map((n) => T(px(n) - 45, 814, 90, 38, n.toLocaleString("en-US"), 24, { color: C.soft, align: "c" })), ...[2000, 4000, 6000].map((j) => T(100, py(j) - 20, 100, 40, j.toLocaleString("en-US"), 24, { color: C.soft, align: "r" }))]);
    s.add("Made-up stamp", 1, stamp(1580, 200, "Made-up numbers", C.coral), { rot: -2, d: 0.4, f: 0.6 });
    s.add("Classical line", 2, [L([[px(0), py(0)], [px(1000), py(5000)]], { sw: 8, color: C.blue })], { fx: "draw", d: 0.3 });
    s.add("Classical costs", 2, card(1380, 280, 440, 120, { title: "Classical solver", note: "no setup, 5 J per query", fill: C.blue, icon: "grid-dots", size: 30 }));
    s.add("PINN line", 3, [L([[px(0), py(1200)], [px(1000), py(4200)]], { sw: 8, color: C.orange })], { fx: "draw", d: 0.3 });
    s.add("PINN costs", 3, card(1380, 420, 440, 120, { title: "PINN", note: "1,200 J setup, 3 J per query", fill: C.orange, icon: "brain", size: 30 }));
    s.add("Meeting point", 4, [L([[px(600), py(3000)], [px(600), 810]], { dash: true, sw: 3 }), O(px(600), py(3000), 18, C.yellow)], { d: 0.4, f: 0.55 });
    s.add("Worked answer", 4, [...panel(1380, 560, 440, 120, C.yellow), T(1395, 565, 410, 60, "1,200 ÷ 2 = 600", 36, { font: "b", align: "c" }), T(1395, 622, 410, 46, "queries to break even", 26, { align: "c" })], { f: 0.35 });
    s.add("Costlier PINN line", 5, [L([[px(0), py(1200)], [px(1000), py(6800)]], { sw: 6, color: C.coral, dash: true })], { fx: "draw", d: 0.2 });
    s.add("Never meet", 5, chip(800, 180, "never meets the blue line", C.coral, { mid: true }), { d: 0.9 });
    s.add("Earlier work", 6, card(1380, 700, 440, 85, { title: "Formula: earlier papers", icon: "book", size: 27 })); s.add("Our part", 6, card(1380, 800, 440, 85, { title: "Our part: measured energy", icon: "gauge", fill: C.yellow, size: 27 }), { d: 0.4, f: 0.45 });
  },
  "19"(s) {
    code(s);
    s.add("Formula", 1, [...panel(110, YP + 15, 410, 220, C.yellow), T(125, YP + 25, 380, 110, "extra setup ÷ saving per query", 30, { align: "c" }), T(125, YP + 140, 380, 80, "1,200 ÷ 2 = 600", 38, { font: "b", align: "c" })]);
    s.add("No crossing", 2, big(570, YP + 15, 250, 220, "None", "no saving, no crossing", C.coral));
    s.add("Tray", 3, [...panel(870, YP + 15, 400, 220), T(885, YP + 18, 370, 46, "setup of the PINN", 26, { font: "b", align: "c" }), ...chip(890, YP + 70, "tuning", C.orange, { w: 165 }), ...chip(1080, YP + 70, "failed", C.coral, { w: 165 }), ...chip(1080, YP + 130, "passed", C.blue, { w: 165 }), T(885, YP + 185, 370, 44, "half pass: 2 attempts each", 25, { align: "c" })]);
    s.add("Range", 4, [L([[1330, YP + 180], [1800, YP + 180]]), ...[.08, .2, .3, .36, .42, .47, .52, .57, .63, .7, .8, .93].map((v, i) => O(1330 + v * 470, YP + 158 - (i % 3) * 16, 9, C.blue, { sw: 2 })), L([[1385, YP + 205], [1385, YP + 215], [1745, YP + 215], [1745, YP + 205]], { sw: 4, color: C.kw }), T(1330, YP + 218, 470, 46, "95% range", 28, { font: "b", align: "c" })]);
    ["no crossing", "measured", "uncertain"].forEach((t, i) => s.add(`Label ${t}`, 5, chip(1310 + i * 174, YP + 18, t, [C.coral, C.blue, C.yellow][i], { w: 166, size: 24 }), { d: 0.2 * i, f: 0.3 + 0.2 * i }));
  },
  "20"(s) {
    s.add("Measured stamp", 1, stamp(250, 190, "Measured", C.blue), { rot: -2 });
    s.add("Passed 1%", 1, [...panel(480, 150, 620, 130), ...mark(550, 215, true), T(610, 160, 470, 110, "passed the 1% target", 34, { font: "b" })], { d: 0.3, f: 0.5 }); s.add("Passed 0.1%", 1, [...panel(1160, 150, 660, 130), ...mark(1230, 215, true), T(1290, 160, 510, 110, "passed the 0.1% target", 34, { font: "b" })], { d: 0.5, f: 0.65 });
    [["1% target", 0.156, "0.16%"], ["0.1% target", 0.368, "0.04%"]].forEach(([t, share, l], i) => s.add(`Error for the ${t}`, 2, [T(110, 360 + i * 110, 240, 70, t, 30), R(360, 365 + i * 110, 600, 60, C.calm), R(360, 365 + i * 110, 600 * share, 60, C.blue), T(980, 360 + i * 110, 160, 70, l, 34, { font: "b" })], { d: 0.3 * i, f: 0.2 + 0.25 * i }));
    s.add("Bar note", 2, [T(360, 575, 700, 44, "full bar = the target", 26, { color: C.soft })], { fx: "fade", d: 0.6 });
    s.add("Time", 3, big(1200, 350, 290, 220, "0.4 ms", "per query"), { f: 0.15 }); s.add("Energy", 3, big(1530, 350, 290, 220, "17 mJ", "per query"), { d: 0.25, f: 0.4 });
    s.add("Idle share", 4, [R(110, 710, 1500, 90, C.shade), T(130, 710, 1000, 90, "idle power of the machine", 32), R(1610, 710, 210, 90, C.orange), T(1610, 710, 210, 90, "solver", 30, { font: "b", align: "c" }), T(110, 806, 1000, 44, "Not to scale", 26, { color: C.soft })]);
  },
  "21"(s) {
    s.add("Fifteen runs", 1, [T(110, 140, 600, 50, "15 training runs", 32, { font: "b" }), ...Array.from({ length: 15 }, (_, k) => R(110 + (k % 8) * 74, 200 + ((k / 8) | 0) * 74, 62, 62, k < 13 ? C.orange : C.yellow)), T(110, 350, 620, 44, "13 recipes, then 2 more seeds", 26, { color: C.soft })]);
    s.add("Missed targets", 1, [...mark(780, 235, false), ...mark(780, 325, false), T(830, 200, 130, 70, "1%", 32, { font: "b" }), T(830, 290, 130, 70, "0.1%", 32, { font: "b" })], { d: 0.5 });
    s.add("Twenty settings", 2, [T(1040, 140, 500, 50, "20 test settings", 32, { font: "b" }), ...Array.from({ length: 20 }, (_, k) => O(1070 + (k % 10) * 54, 230 + ((k / 10) | 0) * 60, 21, k < 12 ? C.blue : C.coral)), T(1040, 340, 560, 50, "12 met the 1% target, 8 did not", 26, { color: C.soft })]);
    s.add("Worst error", 2, big(1620, 150, 210, 230, "4.8%", "worst", C.coral), { d: 0.5, f: 0.6 });
    s.add("Training energy", 3, big(110, 470, 380, 230, "84.8 kJ", "training energy, kept"));
    const bx = 580, st = [[bx + 30, 820], [bx + 180, 820], [bx + 180, 590], [bx + 400, 590], [bx + 400, 820], [bx + 570, 820]];
    s.add("Needed shape", 4, [...panel(bx, 470, 600, 400, C.calm), T(bx + 20, 480, 560, 60, "the bend the answer needs", 28, { font: "b", align: "c" }), L(st, { sw: 7 })]);
    s.add("Edges", 4, [O(bx + 180, 705, 16, C.yellow), O(bx + 400, 705, 16, C.yellow)], { d: 0.6, f: 0.6 });
    s.add("Smooth network", 5, [L(curve((t) => [bx + 30 + t * 540, 820 - 220 * Math.exp(-(((t - 0.48) / 0.21) ** 4))], 0, 1), { sw: 6, color: C.orange }), T(bx + 190, 625, 200, 80, "smooth net", 26, { color: C.kw, align: "c" })], { fx: "fade" });
    s.add("Loss falls", 6, card(1270, 490, 540, 150, { title: "Loss went down", note: "looks good", icon: "trending-down", fill: C.blue })); s.add("Error rises", 6, card(1270, 680, 540, 150, { title: "Real error went up", note: "is not good", icon: "trending-up", fill: C.coral }), { d: 0.4, f: 0.6 });
  },
  "22"(s) {
    s.add("One network", 1, card(110, 170, 360, 130, { title: "One network", icon: "brain", fill: C.orange }));
    s.add("Arrow split", 1, arrow(485, 235, 600, 235), { fx: "draw", d: 0.4 });
    ["Part 1", "Part 2", "Part 3"].forEach((t, i) => s.add(t, 1, card(620 + i * 400, 170, 330, 130, { title: t, icon: "brain", fill: C.orange }), { d: 0.6 + 0.15 * i, f: 0.55 + 0.05 * i }));
    [985, 1385].forEach((x, i) => s.add(`Join ${i + 1}`, 2, [L([[x, 160], [x, 330]], { sw: 6, dash: true, color: C.kw }), ...chip(x, 335, "temperature + heat flow", C.yellow, { mid: true, size: 24, w: 350 })], { d: 0.2 * i }));
    s.add("Error axis", 3, [L([[110, 820], [820, 820]], { sw: 5 }), T(110, 420, 700, 50, "Validation error, same settings and seed", 28, { font: "b" })], { fx: "fade" });
    bars(s, [["one network", 1.35, "1.35%", C.coral, 3, { f: 0.55 }], ["split network", 0.13, "0.13%", C.blue, 3, { d: 0.4, f: 0.85 }]], { x: 200, y: 540, w: 170, h: 280, gap: 170, max: 1.35 });
    s.add("Worst test error", 4, big(920, 440, 380, 230, "0.36%", "worst test error"));
    s.add("Passes 1%", 4, [...mark(1390, 495, true), T(1440, 460, 380, 70, "passes 1%", 34, { font: "b" })], { d: 0.4, f: 0.5 }); s.add("Misses 0.1%", 4, [...mark(1390, 605, false), T(1440, 570, 380, 70, "misses 0.1%", 34, { font: "b" })], { d: 0.6, f: 0.7 });
    s.add("Later check stamp", 5, stamp(1370, 790, "Later check, one seed"), { rot: -2 });
  },
  "23"(s) {
    s.add("Question card", 1, card(110, 150, 1710, 120, { title: "How many queries would repay this training at the very least?", icon: "question-mark", size: 36, fill: C.calm }));
    s.add("Training energy", 2, big(110, 330, 420, 220, "84.8 kJ", "all PINN training", C.orange)); s.add("Classical query", 2, big(660, 330, 420, 220, "16.6 mJ", "one classical query", C.blue), { d: 0.3 });
    s.add("Free queries", 2, chip(595, 580, "PINN queries: free, just to imagine", C.paper, { mid: true, size: 28, h: 56 }), { d: 0.6 });
    s.add("Divide", 3, [T(530, 400, 130, 90, "÷", 70, { font: "b", align: "c" }), T(1085, 400, 110, 90, "≈", 70, { font: "b", align: "c" })], { fx: "fade" });
    s.add("Lower limit", 3, big(1200, 320, 620, 240, "5.1 million", "queries", C.yellow), { d: 0.4, f: 0.55 });
    s.add("All runs bar", 4, [R(110, 680, 1200, 60, C.yellow), T(130, 680, 700, 60, "all 15 runs: 5.1 million", 28, { font: "b" })]);
    s.add("Last run bar", 4, [R(110, 765, 80, 60, C.coral), T(210, 765, 700, 60, "only the run sent to the gate: 0.33 million", 28, { font: "b" })], { d: 0.3, f: 0.3 });
    s.add("Lower limit stamp", 5, stamp(1590, 750, "Lower limit only", C.coral), { rot: -2 });
  },
  "24"(s) {
    s.add("Estimate stamp", 1, stamp(330, 190, "Estimates, not results", C.coral), { rot: -2 });
    s.add("Forty settings", 2, [T(700, 140, 520, 50, "40 classical settings", 30, { font: "b" }), ...Array.from({ length: 40 }, (_, k) => R(700 + (k % 20) * 40, 200 + ((k / 20) | 0) * 46, 32, 38, C.calm, { sw: 2 }))]);
    s.add("Chosen setting", 2, [R(980, 200, 32, 38, C.yellow), ...chip(1540, 215, "about 79 ms", C.yellow, { w: 280 })], { d: 0.5, f: 0.55 });
    const X = 330, k = 15.5;
    s.add("Classical time", 2, [T(110, 340, 210, 80, "Classical", 30, { font: "b" }), R(X, 340, 79.1 * k, 80, C.blue)], { d: 0.7, f: 0.65 });
    s.add("Repeated work", 3, [R(X, 340, 69.7 * k, 80, C.shade), T(X + 10, 340, 69.7 * k - 20, 80, "69.7 ms: the same output weights, again and again", 28, { align: "c" })]);
    s.add("After the fix", 4, [T(110, 440, 210, 80, "After the fix", 28, { font: "b" }), R(X, 440, 12 * k, 80, C.blue, { dash: true }), T(X + 12 * k + 20, 440, 500, 80, "about 12 ms, an estimate", 30)]);
    s.add("PINN time", 5, [T(110, 540, 210, 80, "PINN", 30, { font: "b" }), R(X, 540, 34 * k, 80, C.orange), T(X + 34 * k + 20, 540, 500, 80, "34 ms, quickest setup", 30)]);
    s.add("Energy heading", 6, [T(110, 670, 700, 50, "Energy per query", 30, { font: "b" })], { fx: "fade" });
    s.add("Classical energy", 6, [T(110, 730, 210, 64, "Classical", 28), R(X, 730, 6.3 * 160, 60, C.blue), T(X + 6.3 * 160 + 20, 730, 320, 60, "about 6.3 J", 30, { font: "b" })], { d: 0.2 }); s.add("PINN energy", 6, [T(110, 810, 210, 64, "PINN", 28), R(X, 810, 5.8 * 160, 60, C.orange), T(X + 5.8 * 160 + 20, 810, 320, 60, "about 5.8 J", 30, { font: "b" })], { d: 0.4 });
  },
  "25"(s) {
    s.add("Diverging lines", 1, [...panel(110, 160, 520, 400, C.calm), L([[150, 520], [590, 420]], { sw: 8, color: C.blue }), L([[150, 440], [590, 220]], { sw: 8, color: C.orange }), T(420, 440, 200, 100, "classical", 26, { align: "c", color: C.num }), T(170, 270, 220, 60, "PINN", 28, { align: "c", color: C.kw })]);
    s.add("Likely stamp", 1, stamp(370, 625, "Likely, not a result", C.yellow, 30), { rot: -2, d: 0.6, f: 0.7 });
    s.add("Power axis", 2, [L([[740, 560], [1290, 560]], { sw: 5 }), T(740, 150, 560, 50, "Power for similar work", 30, { font: "b", align: "c" })], { fx: "fade" });
    bars(s, [["9 December", 39, "36 to 39 W", C.blue, 2, { f: 0.4 }], ["12 December", 88, "88 W", C.coral, 2, { d: 0.4, f: 0.75 }]], { x: 810, y: 270, w: 150, h: 290, gap: 130, max: 88 });
    s.add("Same state", 3, card(740, 710, 550, 150, { title: "Same power state for both", note: "cause not found yet", icon: "plug", fill: C.yellow, size: 30 }));
    s.add("Study ledger", 4, [...big(1400, 180, 420, 240, "273.5 kJ", "used by the study so far"), ...chip(1610, 450, "about 0.08 kWh", C.calm, { mid: true, w: 330 })]);
  },
  "26"(s) {
    const item = (n, b, x, y, t, f, ic, o) => s.add(n, b, [O(x + 32, y + 32, 30, f), I(ic, x + 12, y + 12, 40), T(x + 80, y, 440, 64, t, 29)], o);
    [["Done", 110, C.blue], ["Next", 690, C.yellow], ["Still open", 1270, C.coral]].forEach(([t, x, f]) => s.add(`Column ${t}`, 0, [...panel(x, 140, 540, 500), R(x, 140, 540, 70, f, { r: 16 }), T(x, 140, 540, 70, t, 34, { font: "b", align: "c" })], { fx: "none" }));
    ["The code", "Energy counters", "W0 pilot"].forEach((t, i) => item(t, 1, 125, 230 + i * 80, t, C.blue, "check", { d: 0.2 * i, f: 0.3 + 0.2 * i }));
    ["W1 reference answers", "W1 first cost checks"].forEach((t, i) => item(t, 2, 125, 470 + i * 80, t, C.blue, "check", { d: 0.2 * i }));
    ["Fix the repeated work", "Run the sweep again", "Explain the power change"].forEach((t, i) => item(t, 3, 705, 240 + i * 100, t, C.yellow, "settings", { d: 0.2 * i, f: 0.1 + 0.25 * i }));
    ["Faculty approval of W1", "The energy budget"].forEach((t, i) => item(t, 4, 1285, 240 + i * 100, t, C.coral, "clock", { d: 0.2 * i, f: 0.35 + 0.3 * i }));
    ["Tune", "Predict", "Train", "Gate", "Meter"].forEach((t, i) => { const x = 330 + i * 305; s.add(`Planned ${t}`, 5, [R(x, 740, 240, 90, C.paper, { r: 16, dash: true }), T(x, 740, 240, 90, t, 32, { font: "b", align: "c" }), ...(i < 4 ? arrow(x + 246, 785, x + 299, 785) : [])], { d: 0.15 * i, f: 0.2 + 0.13 * i }); });
    s.add("Planned label", 5, stamp(200, 785, "Planned", C.shade, 30), { rot: -2 });
  },
  "27"(s) {
    [["Why not just compare speed?", "It leaves the training out."], ["Why energy and time apart?", "A faster method can draw more power."], ["Is it fair to the PINN?", "It gets a search, a budget and 3 seeds."], ["Will it hold everywhere?", "No. This chip, these targets, this machine."], ["What if there is no break-even point?", "We report it, with the energy it cost us."]].forEach(([q, a], i) => {
      const y = 140 + i * 152;
      s.wake(`Question ${i + 1}`, i + 1, [...panel(110, y, 760, 125), O(175, y + 62, 34, C.yellow), T(150, y + 32, 50, 60, String(i + 1), 34, { font: "b", align: "c" }), T(230, y, 625, 125, q, 33, { font: "b" })]);
      s.add(`Answer ${i + 1}`, i + 1, [...panel(960, y, 860, 125, C.blue), T(990, y, 800, 125, a, 32)], { d: 0.5, f: 0.4 });
    });
  },
  "28"(s) {
    s.add("Thanks card", 1, [...panel(460, 200, 1000, 260, C.yellow), T(490, 220, 940, 130, "Thank you", 84, { font: "b", align: "c" }), T(490, 350, 940, 80, "Questions are welcome", 38, { align: "c" })]);
    meta.names.forEach((n, i) => s.add(`Name ${n}`, 1, chip(100 + i * 440, 560, n, C.blue, { w: 400, h: 62, size: 28 }), { d: 0.4 + 0.1 * i }));
    s.add("Closing line", 1, [T(260, 680, 1400, 60, meta.title, 28, { color: C.soft, align: "c" })], { fx: "fade", d: 0.8 });
  },
};

export const scenes = content.stations.map((st) => {
  const s = new Scene(st);
  draw[st.id](s);
  st.beats.forEach((_, i) => { if (!s.els.some((e) => e.b === i + 1)) problems.push(`${st.id}.${i + 1}: nothing changes on screen`); });
  for (const e of s.els) if (e.out && e.out > st.beats.length) delete e.out;
  return s;
});
