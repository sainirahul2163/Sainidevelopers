export type P = [number, number][];
/** clip polygon to the rectangle 0,0,W,H (Sutherland–Hodgman) */
export function clip(p: P, W: number, H: number): P {
  const e: [(a: number[]) => boolean, (a: number[], b: number[]) => [number, number]][] = [
    [a => a[0] >= 0, (a, b) => [0, a[1] + (b[1] - a[1]) * (0 - a[0]) / (b[0] - a[0])]], [a => a[0] <= W, (a, b) => [W, a[1] + (b[1] - a[1]) * (W - a[0]) / (b[0] - a[0])]],
    [a => a[1] >= 0, (a, b) => [a[0] + (b[0] - a[0]) * (0 - a[1]) / (b[1] - a[1]), 0]], [a => a[1] <= H, (a, b) => [a[0] + (b[0] - a[0]) * (H - a[1]) / (b[1] - a[1]), H]]];
  let o = p; for (const [ins, x] of e) { const q: P = []; for (let i = 0; i < o.length; i++) { const a = o[i], b = o[(i + 1) % o.length], A = ins(a), B = ins(b); if (A) q.push(a); if (A !== B) q.push(x(a, b)); } o = q; if (!o.length) break; } return o;
}
export const area = (p: P) => Math.abs(p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
export type Tile = { poly: P; cx: number; cy: number; rot: number; f: number };
/** every tile that touches a W×H mm room; f = share of the tile that is used */
export function layout(W: number, H: number, w: number, h: number, pat: string, centre: boolean): Tile[] {
  const out: Tile[] = [], full = w * h;
  const add = (cx: number, cy: number, rot: number) => {
    const c = Math.cos(rot), s = Math.sin(rot), pts = ([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]] as P).map(([x, y]) => [cx + x * c - y * s, cy + x * s + y * c] as [number, number]);
    const q = clip(pts, W, H); if (q.length < 3) return; const f = area(q) / full; if (f > .0015) out.push({ poly: q, cx, cy, rot, f: Math.min(1, f) });
  };
  if (pat === 'diagonal' || pat === 'herring') {
    const R = Math.hypot(W, H), a45 = Math.PI / 4, X = W / 2, Y = H / 2, rot = (x: number, y: number, r: number) => { const c = Math.SQRT1_2; add(X + (x - y) * c, Y + (x + y) * c, r + a45); };
    if (pat === 'diagonal') { const n = Math.ceil(R / w) + 1, m = Math.ceil(R / h) + 1; for (let i = -n; i <= n; i++) for (let j = -m; j <= m; j++) rot(i * w, j * h, 0); }
    else { const L = Math.max(w, h), S = Math.min(w, h), k = w >= h ? 0 : Math.PI / 2, n = Math.ceil(R / L) + 2, m = Math.ceil(R / S) + 2;
      for (let i = -n; i <= n; i++) for (let j = -m; j <= m; j++) { const u = j * S + i * L, v = j * S - i * L; rot(u + L / 2, v + S / 2, k); rot(u + L + S / 2, v + S - L / 2, k + Math.PI / 2); } }
  } else {
    const start = (D: number, d: number) => { if (!centre) return 0; const n = Math.floor(D / d), r = D - n * d; return r < 1 ? 0 : (r / 2 < d / 3 && n > 0 ? (r + d) / 2 : r / 2) - d; };
    const x0 = start(W, w), y0 = start(H, h), st = pat === 'half' ? .5 : pat === 'third' ? 1 / 3 : 0;
    for (let r = 0, y = y0; y < H; r++, y += h) for (let x = x0 - (st ? w : 0) + (r * st % 1) * w; x < W; x += w) add(x + w / 2, y + h / 2, 0);
  }
  return out;
}
export function summary(t: Tile[], W: number, H: number, w: number, h: number) {
  const full = t.filter(x => x.f > .999).length, cut = t.length - full, big = t.filter(x => x.f <= .999 && x.f > .48).length, small = cut - big;
  const need = full + big + Math.ceil(small / 2), buy = Math.ceil(need * 1.04);
  let sl = Infinity; t.forEach(x => { if (x.f > .999 || x.rot % (Math.PI / 2)) return; const xs = x.poly.map(p => p[0]), ys = x.poly.map(p => p[1]); const a = Math.max(...xs) - Math.min(...xs), b = Math.max(...ys) - Math.min(...ys); if (a < w - 1) sl = Math.min(sl, a); if (b < h - 1) sl = Math.min(sl, b); });
  return { full, cut, need, buy, waste: buy * w * h / (W * H) - 1, sliver: sl };
}
