// Record docs/figures/equation-guide/supervisor/index.html to MP4, frame by frame, with headless Chrome.
// Needs Node 22+ (built-in WebSocket), google-chrome and ffmpeg. No npm packages.
// Run from the repository root:  node writings/scripts/record_supervisor.mjs

import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const FPS = 30, PORT = 9333;
const page = resolve("docs/figures/equation-guide/supervisor/index.html");
const out = resolve("docs/figures/equation-guide/4-supervisor-overview-3d.mp4");
const profile = mkdtempSync(join(tmpdir(), "record-chrome-"));
const chrome = spawn("google-chrome", ["--headless=new", `--remote-debugging-port=${PORT}`, "--window-size=1280,720",
  "--hide-scrollbars", "--mute-audio", `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });

try {
  let target;
  for (let tries = 0; !target; tries++) {
    if (tries > 50) throw new Error("Chrome did not open its debugging port");
    await new Promise(r => setTimeout(r, 200));
    target = await fetch(`http://127.0.0.1:${PORT}/json/list`).then(r => r.json()).then(l => l.find(x => x.type === "page")).catch(() => null);
  }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = fail; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = ({ data }) => {
    const msg = JSON.parse(data);
    if (pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  };
  const send = (method, params = {}) => new Promise((ok, fail) => {
    pending.set(++id, msg => (msg.error ? fail(new Error(`${method}: ${msg.error.message}`)) : ok(msg.result)));
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async expression => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(`page error: ${r.exceptionDetails.exception?.description}`);
    return r.result.value;
  };

  await send("Emulation.setDeviceMetricsOverride", { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `${pathToFileURL(page)}?record` });
  for (let tries = 0; !(await evaluate("typeof window.seek === 'function'")); tries++) {
    if (tries > 100) throw new Error("the page did not load its timeline");
    await new Promise(r => setTimeout(r, 200));
  }
  await evaluate("window.ready");
  const frames = Math.round((await evaluate("window.DURATION")) * FPS);

  const ffmpeg = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", `${FPS}`, "-i", "-",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = 0; f < frames; f++) {
    await evaluate(`window.seek(${f / FPS})`);
    const { data } = await send("Page.captureScreenshot", { format: "png" });
    if (!ffmpeg.stdin.write(Buffer.from(data, "base64"))) await new Promise(r => ffmpeg.stdin.once("drain", r));
  }
  ffmpeg.stdin.end();
  await new Promise((ok, fail) => ffmpeg.on("close", code => (code ? fail(new Error(`ffmpeg exited ${code}`)) : ok())));
  console.log(`wrote ${out}, ${frames} frames`);
  ws.close();
} finally {
  // Chrome writes to its profile until it exits, so wait before removing it.
  const exited = new Promise(r => chrome.once("exit", r));
  chrome.kill();
  await exited;
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
