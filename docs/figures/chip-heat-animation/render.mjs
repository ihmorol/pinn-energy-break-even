// Render the chip film frame by frame with headless Chrome, then encode with ffmpeg.
//   node render.mjs test 3,12,22,34,50,70,88      -> _work/test/t_<sec>.png
//   node render.mjs full                          -> frames/f_00000.png ... then chip-heat.mp4 (resumes; length from the page)
//   node render.mjs encode                        -> only the ffmpeg step
// Options: --w=1920 --h=1080 --gpu=vulkan|swiftshader
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = Object.fromEntries(args.filter((a) => a.startsWith('--')).map((a) => a.slice(2).split('=')));
const [mode = 'full', list = ''] = args.filter((a) => !a.startsWith('--'));
const W = Number(opt.w || 1920), H = Number(opt.h || 1080), FPS = 30;
const FRAMES = path.join(HERE, 'frames');
let DURATION = Number(opt.duration || 134);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.bin': 'application/octet-stream', '.png': 'image/png' };
function serve() {
  const server = http.createServer((req, res) => {
    const p = path.normalize(path.join(HERE, decodeURIComponent(req.url.split('?')[0])));
    if (!p.startsWith(HERE) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
    fs.createReadStream(p).pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function openPage(port) {
  const gpu = opt.gpu || 'vulkan';
  const flags = gpu === 'vulkan'
    ? ['--use-angle=vulkan', '--enable-features=Vulkan', '--enable-gpu', '--ignore-gpu-blocklist']
    : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: [...flags, '--hide-scrollbars', '--mute-audio'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.type(), m.text()); });
  page.on('pageerror', (e) => console.log('[page error]', e.message));
  await page.goto(`http://127.0.0.1:${port}/index.html?render=1&w=${W}&h=${H}`);
  await page.waitForFunction(() => window.chipReady === true, null, { timeout: 180000 });
  console.log('renderer:', await page.evaluate(() => window.chipInfo.renderer));
  DURATION = await page.evaluate(() => window.chipInfo.duration);
  const cdp = await page.context().newCDPSession(page);
  const shot = async (file) => {
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
    fs.writeFileSync(file, Buffer.from(data, 'base64'));
  };
  return { browser, page, shot };
}

function encode() {
  const out = path.join(HERE, 'chip-heat.mp4');
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FRAMES, 'f_%05d.png'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r.status !== 0) throw new Error('ffmpeg failed');
  console.log('wrote', out);
}

if (mode === 'encode') { encode(); process.exit(0); }

const server = await serve();
const { browser, page, shot } = await openPage(server.address().port);
const t0 = Date.now();
if (mode === 'test') {
  const dir = path.join(HERE, '_work', 'test');
  fs.mkdirSync(dir, { recursive: true });
  for (const s of list.split(',').filter(Boolean).map(Number)) {
    const a = Date.now();
    await page.evaluate((t) => window.renderAt(t), s);
    await shot(path.join(dir, `t_${String(s).replace('.', '_')}.png`));
    console.log(`t=${s}s  ${(Date.now() - a)} ms`);
  }
} else {
  fs.mkdirSync(FRAMES, { recursive: true });
  const n = Math.round(DURATION * FPS);
  const from = Number(opt.from || 0), to = Number(opt.to || n);
  let done = 0;
  for (let i = from; i < to; i++) {
    const file = path.join(FRAMES, `f_${String(i).padStart(5, '0')}.png`);
    if (fs.existsSync(file) && fs.statSync(file).size > 0) continue;
    await page.evaluate((t) => window.renderAt(t), i / FPS);
    await shot(file);
    done++;
    if (done % 60 === 0) {
      const el = (Date.now() - t0) / 1000;
      console.log(`frame ${i + 1}/${to}  ${(el / done).toFixed(2)} s/frame  elapsed ${el.toFixed(0)} s`);
    }
  }
  console.log(`rendered ${done} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
await browser.close();
server.close();
if (mode === 'full' && !opt.noencode) {
  const n = Math.round(DURATION * FPS);
  const have = fs.readdirSync(FRAMES).filter((f) => f.endsWith('.png')).length;
  if (have >= n) { const a = Date.now(); encode(); console.log(`encode ${((Date.now() - a) / 1000).toFixed(1)} s`); }
  else console.log(`only ${have}/${n} frames, not encoding`);
}
