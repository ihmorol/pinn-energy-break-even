// Renders the picture in parts that start at station changes. Usage: node render.mjs <worker> <workers> [station ids...]
import fs from "node:fs";
import { spawn } from "node:child_process";
import { createCanvas } from "@napi-rs/canvas";
import { frame, timeline, W, H } from "./paint.mjs";
import { content } from "./scenes.mjs";
const FPS = 30, [k, n] = process.argv.slice(2, 4).map(Number), only = process.argv.slice(4);
const tl = timeline(JSON.parse(fs.readFileSync("build/lengths.json"))), c = createCanvas(W, H), g = c.getContext("2d");
fs.mkdirSync("build/parts", { recursive: true });
const f = (t) => Math.round(t * FPS);
for (const [i, st] of tl.stations.entries()) {
  const id = content.stations[i].id, out = `build/parts/${id}.mp4`, claim = `build/parts/${id}.claim`;
  if (only.length ? !only.includes(id) || i % n !== k : fs.existsSync(out)) continue;
  try { fs.closeSync(fs.openSync(claim, "wx")); } catch { continue; } // another worker has it
  const ff = spawn("node_modules/ffmpeg-static/ffmpeg.exe", ["-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", String(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out + ".tmp.mp4"], { stdio: ["pipe", "inherit", "inherit"] });
  for (let j = f(st.from); j < f(st.to); j++) { frame(g, tl, j / FPS); if (!ff.stdin.write(Buffer.from(c.data()))) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); const code = await new Promise((r) => ff.on("close", r)); if (code) throw new Error(`ffmpeg ${code}`);
  fs.renameSync(out + ".tmp.mp4", out); fs.rmSync(claim); console.log(id, f(st.to) - f(st.from), "frames");
}
