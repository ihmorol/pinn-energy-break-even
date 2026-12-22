// Contact sheets with the still at the end of every beat. Usage: node stills.mjs out/prefix 01 02 ...
import fs from "node:fs";
import { createCanvas } from "@napi-rs/canvas";
import { frame, timeline } from "./paint.mjs";
import { problems } from "./lib.mjs";
import { content, scenes } from "./scenes.mjs";
const [out, ...ids] = process.argv.slice(2);
const tl = timeline(scenes.flatMap((s) => s.station.beats.map((b) => b.n.split(" ").length / 2.7)));
const c = createCanvas(1920, 1080), g = c.getContext("2d");
if (problems.length) console.log(problems.join("\n"));
for (const id of ids) {
  const i = content.stations.findIndex((s) => s.id === id), bs = tl.stations[i].beats, cols = 2, k = 0.5;
  const pick = process.env.LAST ? bs.slice(-1) : bs, sheet = createCanvas(960 * Math.min(cols, pick.length), 540 * Math.ceil(pick.length / cols)), h = sheet.getContext("2d");
  pick.forEach((b, j) => { frame(g, tl, b.end - 0.35); h.drawImage(c, (j % cols) * 960, ((j / cols) | 0) * 540, 960, 540); });
  fs.writeFileSync(`${out}${id}.png`, sheet.toBuffer("image/png"));
}
