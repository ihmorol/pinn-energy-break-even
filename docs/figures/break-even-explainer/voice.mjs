// Record one voice clip per beat with Kokoro (runs offline after the first model download).
// Usage: node voice.mjs <part> <parts>   Clips are cached by their text, so a rerun only records what changed.
import crypto from "node:crypto";
import fs from "node:fs";
import { KokoroTTS } from "kokoro-js";
import { env } from "@huggingface/transformers";

const VOICE = "af_heart", SPEED = 0.9, OUT = "build/voice"; // speed keeps the pace at 150 to 170 words a minute
const SAY = [
  ["Md. Motaharul Islam", "Mohammad Mota-harool Islaam"], ["Ikramul Hasan Moral", "Ikramool Hasan Morol"],
  ["Samiur Rahman Omlan", "Sami-oor Rahmaan Omlaan"], ["Nahid Hassan", "Naaheed Hassan"],
  ["L-BFGS", "L B F G S"], ["PINN", "pin"], ["W0", "W zero"], ["W1", "W one"], ["called LU", "called L U"],
  ["and h says", "and the letter H says"], ["Sobol", "Sobble"],
];
export const spoken = (n) => SAY.reduce((t, [a, b]) => t.replaceAll(a, b), n);
export const clip = (n) => `${OUT}/${crypto.createHash("sha1").update(VOICE + SPEED + spoken(n)).digest("hex").slice(0, 16)}.wav`;

if (process.argv[1].endsWith("voice.mjs")) {
  const [part, parts] = process.argv.slice(2).map(Number);
  fs.mkdirSync(OUT, { recursive: true });
  env.cacheDir = "./.cache/";
  const beats = JSON.parse(fs.readFileSync("content.json", "utf8")).stations.flatMap((s) => s.beats.map((b) => b.n));
  const todo = beats.filter((n, i) => i % parts === part && !fs.existsSync(clip(n)));
  if (todo.length) {
    const tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "q8", device: "cpu" });
    for (const [i, n] of todo.entries()) {
      const a = await tts.generate(spoken(n), { voice: VOICE, speed: SPEED });
      await a.save(clip(n) + ".tmp");
      fs.renameSync(clip(n) + ".tmp", clip(n));
      console.log(`${i + 1}/${todo.length} ${(a.audio.length / a.sampling_rate).toFixed(1)} s`);
    }
  }
  console.log("voice done", part);
}
