// Builds index.html with four moving machines. Needs the anatomy skill (github.com/wheresryan22/anatomy, MIT).
//   node experiments/results-pack/machines/build.mjs      (ANATOMY=<folder> when it is not in ~/.claude/skills/anatomy)
import { writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import * as R from "../../../docs/figures/visual-guide/rig.mjs";
import { armsOf, bench, benchLive, costs, xOf, zOf } from "./bench.mjs";
import { chipLive, chipRig } from "./chip.mjs";
import { cases } from "./data.mjs";
import { gateLive, gateRig, mastOf, runs } from "./gate.mjs";
import { columnOf, heightOf, label, ladderLive, ladderRig } from "./ladder.mjs";

const SKILL = process.env.ANATOMY ?? join(homedir(), ".claude", "skills", "anatomy");
const load = (path) => import(pathToFileURL(join(SKILL, path)).href);
const k = await load("kit/iso-kit.mjs"), { kitScript } = await load("scripts/inline-kit.mjs");
const C = chipRig(k), L = ladderRig(k), G = gateRig(k), B = bench(k);
const picker = (names) => (names.length ? `<div class="pick" role="group">${names.map((n, i) => `<button type="button" data-case aria-pressed="${i === 0}">${n}</button>`).join("")}</div>` : "");
const keys = [{ mark: "lit", label: "PINN" }, { mark: "raised", label: "Solver" }];
const machine = (id, fig, title, svg, names, aria, readout, withKeys = true) => `<section id="${id}">${k.plateHtml({ fig, title, readout, keys: withKeys ? keys : [], body: `<div class="iso-stage" tabindex="0" role="slider" aria-label="${aria}" aria-valuemin="0" aria-valuemax="200" aria-valuenow="1">${svg}</div>` })}${picker(names)}</section>`;
const css = `<style>
.iso[data-theme="light"]{--anatomy-lit:#0f4a96;--anatomy-lit-top:#b6d5f8;--anatomy-lit-shade:#519ced}
.solver>.iso-top{fill:#fad3b3}.solver>.iso-shade{fill:#f08a4b}.solver>.iso-edge{stroke:#7a3208}
.iso-solid[data-lit]>.iso-shade[data-shade="3"]{fill:#6aabf1}.solver>.iso-shade[data-shade="3"]{fill:#f5a570}
.iso-page h1{font-size:28px;margin:0 0 8px;color:var(--anatomy-strong);letter-spacing:-.01em}
.slot{fill:var(--anatomy-shade-0);stroke:var(--anatomy-lo);stroke-width:var(--anatomy-weight);vector-effect:non-scaling-stroke}
.iso-stage{cursor:pointer}.iso-key:first-child .iso-swatch path{fill:#b6d5f8;stroke:#0f4a96}.iso-key:last-child .iso-swatch path{fill:#fad3b3;stroke:#7a3208}
.pick{display:flex;flex-wrap:wrap;gap:8px;margin:-18px 0 56px}
.pick button{font:inherit;font-size:13px;padding:7px 12px;border:1px solid var(--anatomy-lo);border-radius:6px;background:var(--anatomy-card);color:var(--anatomy-strong);cursor:pointer}
.pick button[aria-pressed=true]{background:var(--anatomy-strong);border-color:var(--anatomy-strong);color:var(--anatomy-card)}
.pick button:focus-visible,.iso-stage:focus-visible{outline:2px solid #0072B2;outline-offset:3px}
@media print{.pick{display:none}section{break-inside:avoid}}
</style>`;
const body = `${css}<h1>PINN and classical solver</h1>
${machine("chip", "1", "Test chip", C.svg, [], "Click or use the arrow keys to open and close the chip", "h_top 333 · h_bottom 333", false)}
${machine("gate", "2", "Accuracy gate", G.svg, runs.map((r) => r.short), "Model at the gate", "")}
${machine("ladder", "3", "Energy of one query", L.svg, ["1% target", "0.1% target"], "Error target", "")}
${machine("bench", "4", "Break-even, 0.1% target", B.svg, cases.map((c) => c.short), "Queries answered", "")}`;
const script = `${kitScript()}
const k = { iso, pathOf, towardViewer, solidSvg, lineSvg, dotsSvg, cylinder, sideArc };
const R = (() => { ${Object.values(R).map((f) => (String(f).startsWith("function") ? String(f) : `const ${f.name} = ${f};`)).join("\n")} return { ${Object.keys(R).join(", ")} }; })();
${[armsOf, costs, xOf, zOf, mastOf, columnOf].map(String).join("\n")}
const heightOf = ${heightOf}, label = ${label};
${chipLive(C)}
${gateLive(G)}
${ladderLive(L)}
${benchLive(B)}`;
writeFileSync(new URL("./index.html", import.meta.url), k.pageHtml({ title: "PINN and classical solver", theme: "light", body, script, width: 860 }) + "\n");
console.log("wrote index.html");
