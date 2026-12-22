// Builds index.html and charts/*.svg. Needs the anatomy skill (github.com/wheresryan22/anatomy, MIT).
//   node docs/figures/visual-guide/build.mjs            (ANATOMY=<folder> when it is not in ~/.claude/skills/anatomy)
import { mkdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { armsOf, bench, benchLive, costs, xOf, zOf } from "./bench.mjs";
import { charts } from "./charts.mjs";
import { cases } from "./data.mjs";
import { gateLive, gateRig, mastOf, runs } from "./gate.mjs";
import * as R from "./rig.mjs";

const HERE = dirname(fileURLToPath(import.meta.url)), SKILL = process.env.ANATOMY ?? join(homedir(), ".claude", "skills", "anatomy");
const load = (path) => import(pathToFileURL(join(SKILL, path)).href);
const k = await load("kit/iso-kit.mjs"), { kitScript } = await load("scripts/inline-kit.mjs");
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");

const picker = (list, name) => `<div class="pick" role="group" aria-label="${name}">${list.map((c, i) => `<button type="button" data-case aria-pressed="${i === 0}">${esc(c.short)}</button>`).join("")}</div>`;
const machine = (id, figure, list, name, slider, plate) => `<section id="${id}">${k.plateHtml({ ...plate, body: `<div class="iso-stage" tabindex="0" role="slider" ${slider}>${figure.svg}</div>` })}${picker(list, name)}<p class="note" data-note aria-live="polite">${esc(list[0].text)}</p></section>`;
const B = bench(k), G = gateRig(k);
const benchCard = machine("bench", B, cases, "Outcome", 'aria-label="Queries answered. Arrow keys move the carriage, 1 to 6 choose the outcome." aria-valuemin="22" aria-valuemax="160" aria-valuenow="100"', {
  fig: "Fig 1", title: "Break-even bench", hint: "Move across to add queries", readout: "100 queries",
  keys: [{ mark: "lit", label: "PINN arm" }, { mark: "raised", label: "Classical arm" }],
  caption: "Each arm is bolted to the left post at a setup cost and tilted by the cost of one query. The carriage counts queries, and its two riders read the total cost of each method. Where the riders stand level, the costs are equal: that is N*. The block on the rails is the last measured query. All numbers here are invented to show the shapes.",
});
const gateCard = machine("gate", G, runs, "Model", 'aria-label="Model at the gate. Arrow keys or 1 to 4 choose the model." aria-valuemin="1" aria-valuemax="4" aria-valuenow="1"', {
  fig: "Fig 6", title: "Accuracy gate", hint: "Choose a model below", readout: "worst error",
  keys: [{ mark: "lit", label: "Mast: worst error of 20 held-out pairs" }, { mark: "raised", label: "Collar: mean error" }],
  caption: "A loading gauge for errors. The mast is as tall as the worst error on a log scale, and the two bars hang at the targets 1e-2 and 1e-3. One bad pair is enough to stop the trolley. Only a method that gets under the bar for its target goes on to the query trials. Heights come from the W0 gate records.",
});
const tableOf = (t) => (t ? `<details><summary>Values</summary><div class="scroll"><table><thead><tr>${t.head.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${t.rows.map((r) => `<tr>${r.map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div></details>` : "");
const chart = (file) => { const c = charts.find((x) => x.file === file); return `<figure class="chart" id="${c.file}"><h3><span>Fig ${c.fig}</span>${esc(c.title)}</h3><div class="scroll">${c.svg}</div><figcaption>${esc(c.caption)}</figcaption>${tableOf(c.table)}</figure>`; };
const css = `<style>
.iso-page h1{font-size:30px;line-height:1.2;margin:0 0 12px;color:var(--anatomy-strong);letter-spacing:-.01em}
.iso-page h2{font-size:20px;margin:72px 0 6px;color:var(--anatomy-strong)}
.iso-page>p{max-width:66ch;margin:0 0 22px;font-size:15.5px}
.slot{fill:var(--anatomy-shade-0);stroke:var(--anatomy-lo);stroke-width:var(--anatomy-weight);vector-effect:non-scaling-stroke}
.pick{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
.pick button{font:inherit;font-size:13px;padding:7px 12px;border:1px solid var(--anatomy-lo);border-radius:6px;background:var(--anatomy-card);color:var(--anatomy-strong);cursor:pointer}
.pick button[aria-pressed=true]{background:var(--anatomy-strong);border-color:var(--anatomy-strong);color:var(--anatomy-card)}
.pick button:focus-visible,.iso-stage:focus-visible,summary:focus-visible{outline:2px solid #0072B2;outline-offset:3px}
.note{min-height:4.8em;max-width:66ch;margin:14px 0 0;color:var(--anatomy-strong)}
.chart{margin:34px 0 0;padding:22px 24px;background:#fff;box-shadow:0 0 0 1px #d4d4d6}
.chart h3{margin:0 0 14px;font-size:16px;color:var(--anatomy-strong)}.chart h3 span{font-weight:400;color:#6b6b70;margin-right:10px}
.chart svg{display:block;width:100%;height:auto;min-width:640px}.scroll{overflow-x:auto}
.chart figcaption{margin-top:14px;max-width:72ch}.chart details{margin-top:10px}.chart summary{cursor:pointer;color:var(--anatomy-strong)}
.chart table{border-collapse:collapse;margin-top:8px;font-size:13px}.chart th,.chart td{text-align:left;padding:4px 18px 4px 0;border-bottom:1px solid #e4e4e1;font-variant-numeric:tabular-nums}
@media print{.pick,.note,details{display:none}.chart,section{break-inside:avoid}}
</style>`;
const body = `${css}<h1>When does a trained network earn back its energy?</h1>
<p>A physics-informed neural network (PINN) costs a lot to train and may then answer each new cooling setting cheaply. A classical solver needs almost no preparation and pays for every setting. This page shows how the study compares them, what happened in training, and what has not been measured yet.</p>
<h2>The question</h2><p>How many queries must be answered before the two total costs are equal? The answer can also be never.</p>${benchCard}${chart("outcomes")}
<h2>Training the PINN</h2><p>An attempt passes through a few fixed states. Every one of them is charged, including the attempts that do not work.</p>${chart("training-states")}${chart("recipe-path")}${chart("training-energy")}
<h2>The accuracy gate</h2><p>Costs are compared only between methods that are accurate enough, and the worst case decides.</p>${gateCard}${chart("gate-errors")}
<h2>What is known so far</h2><p>The pilot tested the method on a small problem. The break-even on the full chip problem, W1, is still open.</p>${chart("query-signal")}${chart("study-energy")}${chart("progress")}`;

const shared = [armsOf, costs, xOf, zOf, mastOf].map(String).join("\n");
const script = `${kitScript()}
const k = { iso, pathOf, towardViewer, solidSvg, lineSvg, dotsSvg, cylinder };
const R = (() => { ${Object.values(R).map((f) => (String(f).startsWith("function") ? String(f) : `const ${f.name} = ${f};`)).join("\n")} return { ${Object.keys(R).join(", ")} }; })();
${shared}
${benchLive(B)}
${gateLive(G)}`;
writeFileSync(join(HERE, "index.html"), k.pageHtml({ title: "PINN and classical solver: visual guide", theme: "light", body, script, width: 860 }) + "\n");
mkdirSync(join(HERE, "charts"), { recursive: true });
for (const c of charts) writeFileSync(join(HERE, "charts", `${c.file}.svg`), c.svg + "\n");
console.log(`wrote index.html and ${charts.length} charts`);
