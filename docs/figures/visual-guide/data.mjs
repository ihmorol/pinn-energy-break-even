// Numbers for the visual guide. Costs and gate errors are read from experiments/records/ and the study ledger.
// The values typed here are ones the records do not hold; each names the document that states it.
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const REPO = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
const DIR = join(REPO, "experiments", "records");
const records = readdirSync(DIR).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(join(DIR, f), "utf8")));
const need = (ok, what) => {
  if (!ok) throw new Error(what);
};
const byId = (id) => {
  const r = records.find((x) => x.run_id === id);
  need(r && r.status === "completed", `no completed record ${id}`);
  return r;
};
// The study boundary: CPU package plus GPU board. "core" sits inside the package and is never added.
const boundary = (w) => w.energy_j["package-0"] + w.energy_j["gpu-0"];

// Best validation error, docs/research-plan.md Sec. 8. Recipes without a value there have null and are not plotted.
const TRAIN = [
  ["20261209T172203Z-train-pinn-seed-0", "Adam only", 1, null],
  ["20261209T172101Z-train-pinn-seed-0", "Base recipe", 1, 0.129],
  ["20261209T172409Z-train-pinn-seed-0", "4000 points", 1, 0.099],
  ["20261209T172520Z-train-pinn-seed-0", "8000 L-BFGS points", 1, null],
  ["20261209T172233Z-train-pinn-seed-0", "Width 64", 1, null],
  ["20261209T174529Z-train-pinn-seed-0", "Adam 10k, L-BFGS 10k", 1, 0.152],
  ["20261209T175004Z-train-pinn-seed-0", "Adam 30k, L-BFGS 10k", 1, 0.132],
  ["20261209T180508Z-train-pinn-seed-0", "Weight 100", 100, 0.043],
  ["20261209T180611Z-train-pinn-seed-0", "Weight 1000", 1000, 0.02],
  ["20261209T180712Z-train-pinn-seed-0", "Weight 10000", 10000, 0.021],
  ["20261209T182141Z-train-pinn-seed-0", "Weight 1000, 4000 points", 1000, null],
  ["20261209T182252Z-train-pinn-seed-0", "Weight 1000, width 64", 1000, null],
  ["20261209T182427Z-train-pinn-seed-0", "Picked recipe, seed 0", 1000, 0.0135],
  ["20261209T183659Z-train-pinn-seed-1", "Picked recipe, seed 1", 1000, 0.0233],
  ["20261209T183854Z-train-pinn-seed-2", "Picked recipe, seed 2", 1000, 0.0192],
  ["20261212T142236Z-train-pinn-seed-0", "Split network, width 32", 1000, 0.00207],
  ["20261212T142025Z-train-pinn-seed-0", "Split network, width 64", 1000, 0.00134],
];
export const training = TRAIN.map(([id, name, weight, error]) => {
  const r = byId(id);
  return {
    name, weight, error, split: name.startsWith("Split"), kJ: boundary(r.measurement.training) / 1e3,
    adam: boundary(r.phases.adam) / 1e3, lbfgs: boundary(r.phases.lbfgs) / 1e3, s: r.measurement.training.elapsed_s,
  };
});

export const stops = {};
for (const r of records.filter((x) => x.training?.stop_reason)) stops[r.training.stop_reason] = (stops[r.training.stop_reason] ?? 0) + 1;

const gate = (id, name, method, target) => {
  const r = byId(id);
  const [, worst, mean] = r.notes.match(/worst error (\S+), mean (\S+) over 20/);
  need(r.accuracy.target_relative_l2 === target && r.method === method, `gate ${id} is not ${method} at ${target}`);
  return { name, method, target, worst: +worst, mean: +mean, passes: r.accuracy.passes };
};
export const gates = [
  gate("20261209T184632Z-gate-pinn", "PINN, W0 pilot", "pinn", 1e-2),
  gate("20261209T184638Z-gate-pinn", "PINN, W0 pilot", "pinn", 1e-3),
  gate("20261212T142737Z-gate-pinn", "PINN, split network", "pinn", 1e-2),
  gate("20261212T142741Z-gate-pinn", "PINN, split network", "pinn", 1e-3),
  gate("20261209T184622Z-gate-classical", "Classical, 22 cells", "classical", 1e-2),
  gate("20261209T184625Z-gate-classical", "Classical, 44 cells", "classical", 1e-3),
];

// Study energy: the run windows of the ledger, grouped by what the run was for.
const ledger = readFileSync(join(REPO, "experiments", "study-energy.csv"), "utf8").trim().split(/\r?\n/).slice(1).map((line) => line.split(","));
const pilot = new Set(TRAIN.slice(0, 15).map(([id]) => id));
const group = (id) => {
  if (pilot.has(id)) return "W0 pilot training (15 attempts)";
  if (id === TRAIN[15][0] || id === TRAIN[16][0]) return "W0 split-network check (2 attempts)";
  if (/^20261212T1536|^20261212T1537/.test(id)) return "W1 step-cost checks (4 runs)";
  if (id === "20261212T151312Z-sweep-classical") return "W1 classical sweep (40 settings)";
  if (id === "20261212T145428Z-make-reference") return "W1 reference solves";
  if (id.includes("trial-classical")) return "W0 classical query trials";
  return "Other W0 checks and gates";
};
const energy = {};
for (const row of ledger) {
  const [, id, , , , joule, , zone] = row;
  if (!joule || !["package-0", "gpu-0"].includes(zone)) continue;
  const g = (energy[group(id)] ??= { name: group(id), "package-0": 0, "gpu-0": 0 });
  g[zone] += +joule / 1e3;
}
export const studyEnergy = Object.values(energy).sort((a, b) => b["package-0"] + b["gpu-0"] - a["package-0"] - a["gpu-0"]);

// W1 per-query figures, docs/research-plan.md Sec. 8, "W1 estimate runs". Not trial results.
export const w1Query = [
  { name: "PINN, CPU, width 64", method: "pinn", J: 26.6 },
  { name: "PINN, GPU, width 64", method: "pinn", J: 13.7 },
  { name: "PINN, CPU, width 32", method: "pinn", J: 12.0 },
  { name: "PINN, GPU, width 32", method: "pinn", J: 5.8 },
  { name: "Classical, target 1e-3", method: "classical", J: 6.3 },
  { name: "Classical, target 1e-2", method: "classical", J: 5.8 },
];

// Invented costs that only show the shapes. No W1 break-even has been measured.
export const RANGE = 160; // last query of the measured range
export const END = 200; // end of the drawn lines
export const cases = [
  { id: "crossing_measured", short: "Crossing, measured", sP: 50, eP: 0.3, sC: 4, eC: 0.76, text: "The PINN starts higher because training is paid first, then rises more slowly. The arms cross inside the range the trials cover, so this break-even is measured." },
  { id: "crossing_extrapolated", short: "Crossing, extrapolated", sP: 80, eP: 0.25, sC: 4, eC: 0.692, text: "The arms cross only after the last measured query. The stop block holds the carriage before it gets there, so the value is an extrapolation and is reported as one." },
  { id: "cheaper_from_start", short: "PINN cheaper from the start", sP: 10, eP: 0.3, sC: 34, eC: 0.6, text: "The PINN has the lower setup cost and the lower cost per query. There is nothing to win back." },
  { id: "no_crossing", short: "No crossing", sP: 60, eP: 0.5, sC: 4, eC: 0.35, text: "The PINN costs more to set up and more for every query. The gap only grows, so no number of queries helps." },
  { id: "reverse", short: "Reverse crossing", sP: 8, eP: 0.65, sC: 48, eC: 0.25, text: "The PINN is cheaper at first and the classical solver is cheaper later. The code records this today as no_crossing with a reverse_crossing value." },
  { id: "indistinguishable", short: "Cannot tell", sP: 46, eP: 0.38, sC: 32, eC: 0.47, sway: 0.12, text: "The costs are so close that resampling the measurements moves the crossing a long way, or removes it. The arm sways through such resamples, and no single number is quoted." },
];
need(gates.length === 6 && training.length === 17, "a figure would miss a run");
