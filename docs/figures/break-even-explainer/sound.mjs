// Mixes the voice, a quiet bed made in code, and a few soft effects into build/mix.wav. Same input, same output.
import fs from "node:fs";
import { content, scenes } from "./scenes.mjs";
import { clip } from "./voice.mjs";
import { timeline } from "./paint.mjs";

const SR = 48000;
function readWav(f) { // Kokoro writes mono float at 24 kHz
  const b = fs.readFileSync(f); let o = 12, fmt, rate;
  while (o < b.length) {
    const id = b.toString("latin1", o, o + 4), n = b.readUInt32LE(o + 4);
    if (id === "fmt ") { fmt = [b.readUInt16LE(o + 8), b.readUInt16LE(o + 10), b.readUInt16LE(o + 22)]; rate = b.readUInt32LE(o + 12); }
    if (id === "data") { if (fmt.join() !== "3,1,32" || rate !== 24000) throw new Error(`${f}: ${fmt} ${rate}`); return new Float32Array(b.buffer.slice(b.byteOffset + o + 8, b.byteOffset + o + 8 + n)); }
    o += 8 + n + (n & 1);
  }
}
const K = [0.6219, -0.1772, 0.0750, -0.0278]; // halfway values, windowed sinc
const up = (x) => { const y = new Float32Array(x.length * 2); for (let i = 0; i < x.length; i++) { y[2 * i] = x[i]; let s = 0; for (let k = 0; k < 4; k++) s += K[k] * ((x[i - k] ?? 0) + (x[i + 1 + k] ?? 0)); y[2 * i + 1] = s; } return y; };
export function voices() { // speech without the silence around it
  return content.stations.flatMap((s) => s.beats.map((b) => {
    const x = readWav(clip(b.n)); let i = 0, j = x.length - 1;
    while (Math.abs(x[i]) < 0.008) i++; while (Math.abs(x[j]) < 0.004) j--;
    return up(x.subarray(Math.max(0, i - 1200), Math.min(x.length, j + 2400)));
  }));
}
export const lengths = (v) => v.map((x) => x.length / SR);

if (process.argv[1].endsWith("sound.mjs")) {
  const v = voices(), tl = timeline(lengths(v)), N = Math.ceil(tl.total * SR), L = new Float32Array(N), R = new Float32Array(N);
  let e = 0, m = 0; for (const x of v) for (const s of x) { e += s * s; m++; }
  const rms = Math.sqrt(e / m);
  fs.writeFileSync("build/lengths.json", JSON.stringify(lengths(v)));
  // Bed: slow chords and sparse plucks.
  const chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0], [174.61, 261.63, 349.23, 440.0], [196.0, 246.94, 293.66, 440.0]], bar = 8;
  const bed = [new Float32Array(N), new Float32Array(N)];
  for (let k = 0; k * bar < tl.total; k++) {
    const c = chords[k % 4], from = Math.round(k * bar * SR), n = Math.round((bar + 2.5) * SR);
    for (const [j, f] of c.entries()) for (let i = 0; i < n && from + i < N; i++) {
      const t = i / SR, env = Math.min(1, t / 2.5) * Math.min(1, (bar + 2.5 - t) / 2.5), a = env * 0.22 * (Math.sin(2 * Math.PI * f / 2 * t) + 0.35 * Math.sin(2 * Math.PI * f * t + 0.6 * Math.sin(1.3 * t + j)));
      bed[0][from + i] += a * (j % 2 ? 0.8 : 1); bed[1][from + i] += a * (j % 2 ? 1 : 0.8);
    }
    for (const [j, at] of [1, 3, 5.5].entries()) { const f = c[(k + j * 2) % 4] * 2, s0 = from + Math.round(at * SR); for (let i = 0; i < 1.6 * SR && s0 + i < N; i++) { const t = i / SR, a = 0.2 * Math.min(1, t / 0.008) * Math.exp(-3.2 * t) * Math.sin(2 * Math.PI * f * t); bed[0][s0 + i] += a * (j === 1 ? 0.5 : 1); bed[1][s0 + i] += a * (j === 1 ? 1 : 0.5); } }
  }
  let be = 0; for (const s of bed[0]) be += s * s;
  const quiet = (rms * 10 ** (-17 / 20)) / Math.sqrt(be / N), end = tl.stations.at(-1).beats.at(-1).start + tl.stations.at(-1).beats.at(-1).audio;
  for (let i = 0; i < N; i++) { const t = i / SR, rise = 1 + 1.3 * Math.max(0, Math.min(1, (t - end) / 1.2)), g = quiet * rise * Math.min(1, t / 1.5) * Math.min(1, (tl.total - t) / 1); L[i] = bed[0][i] * g; R[i] = bed[1][i] * g; }
  let n = 0; for (const st of tl.stations) for (const b of st.beats) { const x = v[n++], at = Math.round(b.start * SR); for (let i = 0; i < x.length; i++) { L[at + i] += x[i]; R[at + i] += x[i]; } }
  let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x40000000) - 1;
  tl.stations.forEach((st, k) => {
    if (k) { let lp = 0, lp2 = 0; const at = Math.round(st.from * SR), len = 1.1 * SR; for (let i = 0; i < len; i++) { const q = i / len, c = 0.02 + 0.09 * Math.sin(Math.PI * q); lp += c * (rnd() - lp); lp2 += c * (lp - lp2); const a = lp2 * Math.sin(Math.PI * q) ** 2 * rms * 2.2; L[at + i] += a * (1.2 - q * 0.4); R[at + i] += a * (0.8 + q * 0.4); } }
    for (const el of scenes[k].els) if (el.rot) { const b = st.beats[el.b - 1], at = Math.round((b.start + (el.f !== undefined ? el.f * b.audio : el.d)) * SR); for (let i = 0; i < 0.12 * SR; i++) { const t = i / SR, a = rms * 0.7 * Math.exp(-38 * t) * Math.sin(2 * Math.PI * (300 * t + 900 * t * t)); L[at + i] += a; R[at + i] += a; } }
  });
  const out = Buffer.alloc(44 + N * 4); out.write("RIFF"); out.writeUInt32LE(36 + N * 4, 4); out.write("WAVEfmt ", 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write("data", 36); out.writeUInt32LE(N * 4, 40);
  let peak = 0; for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
  const g = 0.9 / peak; for (let i = 0; i < N; i++) { out.writeInt16LE(Math.round(L[i] * g * 32767), 44 + i * 4); out.writeInt16LE(Math.round(R[i] * g * 32767), 46 + i * 4); }
  fs.writeFileSync("build/mix.wav", out);
  const words = content.stations.flatMap((s) => s.beats).reduce((a, b) => a + b.n.split(" ").length, 0), speech = lengths(v).reduce((a, b) => a + b, 0);
  console.log(`film ${(tl.total / 60).toFixed(2)} min, speech ${(speech / 60).toFixed(2)} min, ${(words / speech * 60).toFixed(0)} words a minute`);
}
