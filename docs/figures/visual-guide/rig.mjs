// Parts shared by both machines. Every function takes the kit as k, so the build and the page run the same code.
export function hullOf(points) {
  const s = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const half = (list) => {
    const out = [];
    for (const p of list) {
      while (out.length > 1) {
        const [a, b] = out.slice(-2);
        if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0) break;
        out.pop();
      }
      out.push(p);
    }
    return out.slice(0, -1);
  };
  return [...half(s), ...half(s.reverse())];
}
// A convex (x, z) outline pushed along y from y0 to y1. The camera always sees its y1 face.
export function plateXZ(k, polygon, y0, y1, P) {
  const area = polygon.reduce((sum, [x, z], i) => { const [u, w] = polygon[(i + 1) % polygon.length]; return sum + x * w - u * z; }, 0);
  const ring = area > 0 ? polygon : [...polygon].reverse();
  const at = (y) => ring.map(([x, z]) => k.iso([x, y, z], P));
  const back = at(y0), front = at(y1);
  const [vx, vy] = k.towardViewer(P), e = (P.elevation ?? 30) * Math.PI / 180;
  const shades = ["", "", "", ""];
  let top = "", crease = "";
  ring.forEach(([x, z], i) => {
    const j = (i + 1) % ring.length, [u, w] = ring[j], len = Math.hypot(u - x, w - z) || 1;
    const nx = (w - z) / len, nz = -(u - x) / len;
    if (nx * vx * Math.cos(e) + nz * Math.sin(e) <= 1e-6) return;
    const face = k.pathOf([front[i], front[j], back[j], back[i]], true);
    if (nz > 0.6) top += face; else shades[nz > 0.1 ? 1 : 0] += face;
    crease += k.pathOf([front[i], front[j]]);
  });
  const face = k.pathOf(front, true);
  shades[3] = face;
  const outline = k.pathOf(hullOf([...back, ...front]), true);
  return { fill: outline, outline, crease, top, shades };
}
export function discXZ(k, x, z, r, y0, y1, P, steps = 24) {
  return plateXZ(k, Array.from({ length: steps }, (_, i) => [x + r * Math.cos((i / steps) * 2 * Math.PI), z + r * Math.sin((i / steps) * 2 * Math.PI)]), y0, y1, P);
}
export const circleXZ = (k, x, z, r, y, P, steps = 24) =>
  k.pathOf(Array.from({ length: steps }, (_, i) => k.iso([x + r * Math.cos((i / steps) * 2 * Math.PI), y, z + r * Math.sin((i / steps) * 2 * Math.PI)], P)), true);
