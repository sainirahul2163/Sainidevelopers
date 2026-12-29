import { calm } from './site';
import N from '../data/seq.json';
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const base = (document.querySelector('meta[name=base]') as HTMLMetaElement)?.content || '/';
type Seq = { draw(p: number): void; snap(p: number): number; load(): void; ready(): boolean };
function sequence(cv: HTMLCanvasElement, dir: string, list: number[], cover: boolean): Seq {
  const n = list.length;
  const cx = cv.getContext('2d')!, im: (HTMLImageElement | null)[] = Array(n).fill(null); let last = -1, want = 0, started = false, W = 0, H = 0;
  const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 1.75); W = cv.width = Math.round(r.width * d); H = cv.height = Math.round(r.height * d); last = -1; paint(); };
  const put = (i: HTMLImageElement) => {
    const s = cover ? Math.max(W / i.naturalWidth, H / i.naturalHeight) : Math.min(W / i.naturalWidth, H / i.naturalHeight) * 1.16, w = i.naturalWidth * s, h = i.naturalHeight * s;
    cx.drawImage(i, (W - w) / 2, cover ? H - h : (H - h) / 2, w, h);
  };
  const paint = () => {
    const lo = Math.floor(want), hi = Math.min(n - 1, lo + 1), f = want - lo, both = cover && im[lo] && im[hi];
    if (both) { const key = lo + Math.round(f * 20) / 20; if (key === last) return; last = key; put(im[lo]!); if (f > .02) { cx.globalAlpha = f; put(im[hi]!); cx.globalAlpha = 1; } cv.classList.add('on'); return; }
    let k = -1; const w0 = Math.round(want); for (let o = 0; o < n && k < 0; o++) { if (im[w0 - o]) k = w0 - o; else if (im[w0 + o]) k = w0 + o; }
    if (k < 0 || k === last) return; last = k; if (!cover) cx.clearRect(0, 0, W, H); put(im[k]!); cv.classList.add('on');
  };
  // coarse frames first, so scrubbing works long before every frame is in
  const order: number[] = []; for (const st of [4, 2, 1]) for (let i = 0; i < n; i += st) if (!order.includes(i)) order.push(i);
  const next = () => { const i = order.shift(); if (i == null) return; const x = new Image(); x.decoding = 'async'; x.src = `${base}seq/${dir}/${String(list[i]).padStart(2, '0')}.webp`; x.decode().then(() => { im[i] = x; last = -1; paint(); }, () => {}).finally(next); };
  new ResizeObserver(size).observe(cv);
  return { snap: p => Math.round(p * (n - 1)) / (n - 1), draw(p) { want = clamp(p) * (n - 1); paint(); }, load() {
    if (started) return; started = true;
    // review copy only: all frames travel in one file
    if (base !== '/') { fetch(`${base}seq/${dir}.json`).then(r => r.json()).then(async (a: string[]) => { for (const i of order.splice(0)) { const x = new Image(); x.src = URL.createObjectURL(new Blob([Uint8Array.from(atob(a[i]), c => c.charCodeAt(0))], { type: 'image/webp' })); await x.decode().catch(() => {}); im[i] = x; last = -1; paint(); } }); return; }
    for (let i = 0; i < 6; i++) next();
  }, ready: () => im[0] != null && im[4] != null && im[8] != null };
}
const prog = (el: HTMLElement) => { const r = el.getBoundingClientRect(); return clamp(-r.top / (r.height - innerHeight)); };
const lay = document.querySelector<HTMLElement>('.lay')!, ground = document.querySelector<HTMLElement>('.ground')!;

// Hero film: the still shows first, the video fades in once it plays.
{
  const v = document.querySelector<HTMLVideoElement>('.film video')!, b = document.querySelector<HTMLButtonElement>('.pp')!, c = (navigator as any).connection;
  const go = () => {
    v.src = matchMedia('(max-width:760px)').matches ? v.dataset.small! : v.dataset.src!; v.muted = true;
    v.addEventListener('playing', () => { v.classList.add('on'); b.hidden = false; }, { once: true });
    v.play().catch(() => {});
    new IntersectionObserver(e => { if (b.classList.contains('off')) return; e[0].isIntersecting ? v.play().catch(() => {}) : v.pause(); }).observe(v);
  };
  if (!calm && !c?.saveData && !/2g/.test(c?.effectiveType || '')) document.readyState === 'complete' ? go() : addEventListener('load', go);
  b.addEventListener('click', () => { const off = b.classList.toggle('off'); off ? v.pause() : v.play(); b.setAttribute('aria-label', off ? 'Play the video' : 'Pause the video'); });
}

if (!calm) {
  const ls = sequence(lay.querySelector('canvas')!, 'l', N.l, false);
  const li = [...lay.querySelectorAll('li')];
  const tiles = [...ground.children] as HTMLElement[], cols = +getComputedStyle(ground).getPropertyValue('--c'), rows = +getComputedStyle(ground).getPropertyValue('--r');
  const seed = tiles.map((_, i) => (Math.sin(i * 91.7) * 43758.5) % 1);
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { ls.load(); o.disconnect(); } }, { rootMargin: '150% 0px' }).observe(lay);
  const tick = () => {
    const lr = lay.getBoundingClientRect();
    if (lr.top < innerHeight && lr.bottom > 0) { const p = prog(lay); ls.draw(clamp((p - .06) / .8)); const k = Math.min(li.length - 1, Math.floor(clamp((p - .02) / .88) * li.length)); li.forEach((x, i) => x.classList.toggle('on', i === li.length - 1 - k)); }
    const gr = ground.getBoundingClientRect();
    if (gr.top < innerHeight && gr.bottom > -200) {
      const p = clamp((innerHeight - gr.top) / (gr.height + innerHeight * .2));
      tiles.forEach((el, i) => { const y = Math.floor(i / cols), x = i % cols, at = 1 - (y + .6 * (x / cols) + .7 * Math.abs(seed[i])) / (rows + 1.3), u = clamp((p - at * .78) / .22), e = 1 - (1 - u) ** 3;
        el.style.opacity = u > 0 ? '1' : '0'; el.style.transform = u >= 1 ? 'none' : `translateY(${-(1 - e) * 150}px) rotate(${(1 - e) * seed[i] * 14}deg) scale(${.55 + e * .45})`; });
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// Services panel: four by four tiles are re-laid with the picture of the service you are on.
const svc = document.querySelector<HTMLElement>('.svc')!;
if (matchMedia('(min-width:981px)').matches) {
  const panel = svc.querySelector<HTMLElement>('.panel')!, items = [...svc.querySelectorAll<HTMLElement>('li')]; let cur = -1, over = -1;
  svc.classList.add('live');
  const go = (k: number) => {
    if (k === cur) return; cur = k; items.forEach((x, i) => x.classList.toggle('on', i === k));
    const g = document.createElement('div'); g.className = 'swap'; const src = items[k].dataset.img;
    for (let i = 0; i < 16; i++) { const x = i % 4, y = i >> 2, t = document.createElement('i'); t.style.backgroundImage = `url("${src}")`; t.style.backgroundPosition = `${x * 100 / 3}% ${y * 100 / 3}%`; g.append(t);
      if (!calm && panel.childElementCount) t.animate([{ opacity: 0, transform: `translateY(-46px) rotate(${(Math.random() * 12 - 6).toFixed(1)}deg) scale(1.12)` }, { opacity: 1, offset: .35 }, { opacity: 1, transform: 'none' }], { duration: 620, delay: ((3 - y) * 1.3 + x) * 62, easing: 'cubic-bezier(.3,1.15,.4,1)', fill: 'backwards' }); }
    panel.append(g); const old = [...panel.children].slice(0, -1); setTimeout(() => old.forEach(o => o.remove()), calm ? 0 : 1150);
  };
  const pick = () => { if (over >= 0) return go(over); const mid = innerHeight * .5; let b = 0, bd = 1e9; items.forEach((x, i) => { const r = x.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - mid); if (d < bd) { bd = d; b = i; } }); go(b); };
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { items.forEach(i => { new Image().src = i.dataset.img!; }); pick(); o.disconnect(); } }, { rootMargin: '60% 0px' }).observe(svc);
  addEventListener('scroll', () => { if (cur >= 0) pick(); }, { passive: true });
  items.forEach((x, i) => { x.addEventListener('pointerenter', () => { over = i; pick(); }); x.addEventListener('pointerleave', () => { over = -1; }); });
}
