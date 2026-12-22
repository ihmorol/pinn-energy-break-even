// Builds the deck: one slide per station, native shapes, one click per beat. animate.py adds the clicks afterwards.
import fs from "node:fs";
import { createRequire } from "node:module";
import { createCanvas } from "@napi-rs/canvas";
import { C, T, problems } from "./lib.mjs";
import { scenes, content } from "./scenes.mjs";
import { backdrop, box, captionBox, plaqueW } from "./paint.mjs";
import { loadImage } from "@napi-rs/canvas";
const pptxgen = createRequire(import.meta.url)("pptxgenjs");
const { meta } = content, S = 144, OUT = process.argv[2] ?? "build/deck-static.pptx";
const THEME = { name: "Break-even", headFontFace: "Poppins", bodyFontFace: "Poppins", colors: { dk1: "281101", lt1: "FFFCEF", dk2: "6B5A4E", lt2: "FFF7DC", accent1: "F9D656", accent2: "68CDE9", accent3: "FE7443", accent4: "F0787A", accent5: "ECDDB4", accent6: "EDF6F7", hlink: "1F6E86", folHlink: "8A5A00" } };
fs.writeFileSync("build/theme.json", JSON.stringify(THEME));
const pres = new pptxgen(), SC = pres.SchemeColor;
pres.layout = "LAYOUT_WIDE"; pres.title = meta.title; pres.author = meta.names.join(", "); pres.theme = { headFontFace: "Poppins", bodyFontFace: "Poppins" };
const scheme = { [C.ink]: SC.text1, [C.paper]: SC.background1, [C.soft]: SC.text2, [C.bg]: SC.background2, [C.yellow]: SC.accent1, [C.blue]: SC.accent2, [C.orange]: SC.accent3, [C.coral]: SC.accent4, [C.shade]: SC.accent5, [C.calm]: SC.accent6 };
const col = (h) => scheme[h] ?? h.slice(1);

// Textures for the layout: the dot grid and the hatching of the rail.
{ const c = createCanvas(1920, 1080); backdrop(c.getContext("2d"), 1920, 1080); fs.writeFileSync("build/dots.png", c.toBuffer("image/png")); }
{ const c = createCanvas(1920, 20), g = c.getContext("2d"); g.strokeStyle = C.shade; g.lineWidth = 3; for (let x = -24; x < 1930; x += 24) { g.beginPath(); g.moveTo(x, 20); g.lineTo(x + 20, 0); g.stroke(); } fs.writeFileSync("build/hatch.png", c.toBuffer("image/png")); }
const PW = Math.max(...content.stations.map((s) => plaqueW(s.title))) + 20, px0 = 960 - PW / 2;
const box4 = (x, y, w, h) => ({ x: x / S, y: y / S, w: w / S, h: h / S });
const ln = (color, sw, dash) => ({ color: col(color), width: sw / 2, ...(dash ? { dashType: "dash" } : {}) });
pres.defineSlideMaster({
  title: "Station", background: { color: "FFF7DC" },
  objects: [
    { image: { path: "build/dots.png", ...box4(0, 0, 1920, 1080), altText: "Dot grid" } }, { image: { path: "build/hatch.png", ...box4(0, 52, 1920, 20), altText: "Rail hatching" } },
    ...[52, 72].map((y) => ({ line: { ...box4(0, y, 1920, 0), line: ln(C.ink, 3) } })),
    // The library draws no rounded rectangle on a layout, but it does draw an empty text box with that shape.
    { text: { text: "", options: { shape: "roundRect", ...box4(px0 + 6, 41, PW, 54), rectRadius: 27 / S, fill: { color: SC.accent5 } } } },
    { text: { text: "", options: { shape: "roundRect", ...box4(px0, 35, PW, 54), rectRadius: 27 / S, fill: { color: SC.accent1 }, line: ln(C.ink, 3) } } },
    { placeholder: { options: { name: "title", type: "title", ...box4(px0 + 56, 35, PW - 76, 54), fontSize: 14, bold: true, color: SC.text1, align: "center", valign: "middle", margin: 0 }, text: "Station title" } },
  ],
});

const FONT = { b: { bold: true }, m: { fontFace: "Poppins Medium" }, c: { fontFace: "JetBrains Mono" } };
const textOpt = (p) => ({ fontSize: p.size / 2, color: col(p.color), align: { l: "left", c: "center", r: "right" }[p.align], valign: p.va === "t" ? "top" : "middle", margin: 0, ...FONT[p.font] });
const icon = async (p) => {
  const f = `build/icons/${p.name}-${p.color.slice(1)}.png`;
  if (!fs.existsSync(f)) { fs.mkdirSync("build/icons", { recursive: true }); const im = await loadImage(Buffer.from(fs.readFileSync(`node_modules/@tabler/icons/icons/outline/${p.name}.svg`, "utf8").replace("currentColor", p.color).replace('width="24"', 'width="256"').replace('height="24"', 'height="256"'))); const c = createCanvas(256, 256); c.getContext("2d").drawImage(im, 0, 0, 256, 256); fs.writeFileSync(f, c.toBuffer("image/png")); }
  return f;
};
async function put(slide, e, id) {
  let k = 0; const name = () => `${id}§${e.name}§${k++}`;
  for (let i = 0; i < e.prims.length; i++) {
    const p = e.prims[i], q = e.prims[i + 1];
    if (p.t === "r" || p.t === "o") {
      const o = { ...box4(p.x, p.y, p.w, p.h), fill: { color: col(p.fill) }, objectName: name() };
      if (p.stroke) o.line = ln(p.stroke, p.sw, p.dash);
      if (p.r) o.rectRadius = Math.min(p.r, p.h / 2) / S;
      const kind = p.t === "o" ? "ellipse" : p.r ? "roundRect" : "rect";
      // A label centred on its shape goes inside the shape, so it is one object to edit.
      if (q?.t === "t" && q.align === "c" && q.va === "m" && Math.abs(q.x + q.w / 2 - p.x - p.w / 2) < 2 && Math.abs(q.y + q.h / 2 - p.y - p.h / 2) < 2) { slide.addText(q.s, { shape: kind, ...o, ...textOpt(q) }); i++; } else slide.addShape(kind, o);
    } else if (p.t === "t") slide.addText(p.s, { isTextBox: true, ...box4(p.x, p.y, p.w, p.h), ...textOpt(p), objectName: name() });
    else if (p.t === "i") slide.addImage({ path: await icon(p), ...box4(p.x, p.y, p.size, p.size), altText: `${p.name} icon`, objectName: name() });
    else if (p.t === "c") slide.addText([{ text: `${p.no.padStart(3)}  `, options: { color: SC.text2 } }, ...p.runs.map((r) => ({ text: r.s, options: { color: col(r.color) } }))], { isTextBox: true, ...box4(p.x, p.y, p.w, p.h), fontSize: p.size / 2, fontFace: "JetBrains Mono", margin: 0, valign: "middle", wrap: false, objectName: name() });
    else {
      const xs = p.pts.map((a) => a[0]), ys = p.pts.map((a) => a[1]), x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y, line = p.t === "l" ? { ...ln(p.color, p.sw, p.dash), ...(p.arrow ? { endArrowType: "triangle" } : {}) } : p.stroke ? ln(p.stroke, p.sw) : undefined;
      if (p.t === "l" && p.pts.length === 2) { const [[x1, y1], [x2, y2]] = p.pts; slide.addShape("line", { ...box4(x, y, w, h), flipH: x2 < x1, flipV: y2 < y1, line, objectName: name() }); }
      else slide.addShape("custGeom", { ...box4(x, y, w, h), ...(p.t === "p" ? { fill: { color: col(p.fill) } } : {}), ...(line ? { line } : {}), objectName: name(), points: [...p.pts.map(([a, b], j) => ({ x: (a - x) / S, y: (b - y) / S, ...(j ? {} : { moveTo: true }) })), ...(p.t === "p" ? [{ close: true }] : [])] });
    }
  }
}
const parts = [["The idea", "01"], ["The method and the code", "07"], ["Measuring and break-even", "16"], ["What we found so far", "20"]];
const timing = []; let section;
for (const s of scenes) {
  const st = s.station, part = parts.find((p) => p[1] === st.id); if (part) { section = part[0]; pres.addSection({ title: section }); }
  const slide = pres.addSlide({ masterName: "Station", sectionTitle: section }), rows = [];
  slide.addText(st.title, { placeholder: "title" });
  slide.addText(String(+st.id), { shape: "ellipse", ...box4(px0 + 7, 42, 40, 40), fill: { color: SC.background1 }, line: ln(C.ink, 3), fontSize: 10, bold: true, color: SC.text1, align: "center", valign: "middle", margin: 0, objectName: "Station number" });
  for (const [i, e] of s.els.entries()) {
    if (!e.prims.length) continue;
    await put(slide, e, i);
    const d = e.d || (e.f ? Math.min(2, e.f * 3) : 0);
    rows.push({ id: String(i), name: e.name, b: e.b, d: Math.round(d * 1000), fx: e.fx, out: e.out, rot: e.rot, dur: e.dur && Math.round(e.dur * 1000), path: e.path?.map(([x, y]) => [(x - e.path[0][0]) / 1920, (y - e.path[0][1]) / 1080]) });
  }
  // Captions share one box size on a slide, so a printed copy shows only the last one.
  const cb = st.beats.map((b) => captionBox(b.c)), w = Math.max(...cb.map((c) => c.w)) * 1.06, h = Math.max(...cb.map((c) => c.h));
  st.beats.forEach((b, j) => {
    slide.addText(b.c, { shape: "roundRect", rectRadius: 18 / S, ...box4(960 - w / 2, 1058 - h, w, h), fill: { color: SC.background1 }, line: ln(C.ink, 3), fontSize: 16.5, fontFace: "Poppins Medium", color: SC.text1, align: "center", valign: "middle", margin: 0, objectName: `c${j}§Caption ${j + 1}§0` });
    rows.push({ id: `c${j}`, name: `Caption ${j + 1}`, b: j + 1, d: 0, fx: "fade" });
  });
  slide.addNotes(st.beats.map((b, j) => `[Click ${j + 1}] ${b.n}`).join("\n\n"));
  timing.push(rows);
}
fs.writeFileSync("build/timing.json", JSON.stringify(timing));
if (problems.length) console.log(problems.join("\n"));
await pres.writeFile({ fileName: OUT });
console.log(`${scenes.length} slides, ${scenes.reduce((a, s) => a + s.station.beats.length, 0)} clicks`);
