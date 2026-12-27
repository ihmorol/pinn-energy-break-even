// Real numbers for the machines, from data.json (scripts/make_machine_data.py writes it from the tables of the pack).
import { readFileSync } from "node:fs";

const data = JSON.parse(readFileSync(new URL("./data.json", import.meta.url), "utf8"));
export const { chip, gates, ladder, steps } = data;
// The bench has one scale of 200 marks and 150 cost units, so every case is scaled to it. scale turns a mark back into queries and unit a cost back into J.
export const END = 200, RANGE = 200;
export const cases = data.bench.map((c) => {
  const queries = c.star ? 2 * c.star : (3 * c.sP) / c.eP, scale = queries / END;
  const unit = Math.max(c.sP + c.eP * queries, c.sC + c.eC * queries) / 150;
  return { short: c.short, star: c.star, scale, unit, sP: c.sP / unit, eP: (c.eP * scale) / unit, sC: c.sC / unit, eC: (c.eC * scale) / unit };
});
