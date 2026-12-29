export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hd = document.querySelector('.hd')!, bar = document.querySelector('.bar')!;
const hero = document.querySelector<HTMLElement>('.hero');
const head = () => {
  const y = scrollY, past = hero ? hero.offsetHeight * .8 : 240;
  hd.classList.toggle('on', y > past); bar.classList.toggle('on', y > past);
};
addEventListener('scroll', head, { passive: true }); head();

// Images that lay themselves: the picture is cut into tiles that drop into place, then the real image takes over.
if (!calm && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    io.unobserve(e.target); const box = e.target as HTMLElement, img = box.querySelector('img')!;
    const run = () => {
      const r = img.getBoundingClientRect(), n = r.width > 700 ? 6 : 4, m = Math.max(2, Math.round(n * r.height / r.width));
      const g = document.createElement('div'); g.className = 'tl'; g.setAttribute('aria-hidden', 'true');
      g.style.gridTemplate = `repeat(${m},1fr)/repeat(${n},1fr)`;
      const s = Math.max(r.width / img.naturalWidth, r.height / img.naturalHeight), w = img.naturalWidth * s, h = img.naturalHeight * s, ox = (r.width - w) / 2, oy = (r.height - h) / 2;
      for (let y = 0; y < m; y++) for (let x = 0; x < n; x++) {
        const t = document.createElement('i');
        t.style.cssText = `background-image:url("${img.currentSrc}");background-size:${w}px ${h}px;background-position:${ox - x * r.width / n}px ${oy - y * r.height / m}px;--d:${(y * n * .55 + x) * 42 + Math.random() * 70}ms;--t:${(Math.random() * 7 - 3.5).toFixed(1)}deg`;
        g.append(t);
      }
      box.append(g); requestAnimationFrame(() => requestAnimationFrame(() => box.classList.add('go')));
      setTimeout(() => { box.classList.remove('wait'); g.remove(); }, (m * n * .55 + n) * 42 + 950);
    };
    img.complete && img.naturalWidth ? run() : img.addEventListener('load', run, { once: true });
  }), { rootMargin: '0px 0px -18% 0px' });
  document.querySelectorAll<HTMLElement>('.set').forEach(b => {
    if (b.getBoundingClientRect().top > innerHeight * .8) { b.classList.add('wait'); io.observe(b); }
  });
}
// Before and after: when it comes into view the old tiles sweep away once, then the slider rests with most of the new room in view. A touch takes over at any time.
document.querySelectorAll<HTMLElement>('.ba').forEach(b => {
  const r = b.querySelector('input')!, set = (v: number) => b.style.setProperty('--x', v + '%'); let id = 0, busy = false;
  const stop = () => { cancelAnimationFrame(id); busy = false; };
  r.addEventListener('input', () => { stop(); io?.disconnect(); set(+r.value); });
  r.addEventListener('pointerdown', () => { stop(); io?.disconnect(); });
  const steps: [number, number, number][] = [[0, 700, 97], [700, 2700, 3], [2700, 3700, 3], [3700, 4800, 36]], ease = (t: number) => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
  const play = () => { if (busy) return; busy = true; let t0 = 0; const f = (t: number) => { t0 ||= t; const e = t - t0; let from = 97; for (const [a, z, to] of steps) { if (e < z) { set(from + (to - from) * ease(Math.max(0, e - a) / (z - a))); break; } from = to; } if (e < 4800) id = requestAnimationFrame(f); else { set(36); r.value = '36'; busy = false; } }; id = requestAnimationFrame(f); };
  const io = calm ? null : new IntersectionObserver(e => { if (e[0].isIntersecting) play(); else if (busy) { stop(); set(36); } }, { threshold: .6 });
  io?.observe(b);
});
// Films further down the page: loaded when near, played only while in view, always with a pause button.
document.querySelectorAll<HTMLVideoElement>('video.lazy').forEach(v => {
  const b = v.parentElement!.querySelector<HTMLButtonElement>('.pp')!, c = (navigator as any).connection, wait = calm || c?.saveData;
  const load = () => { if (!v.src) { v.muted = true; v.src = v.dataset.src!; v.addEventListener('playing', () => v.classList.add('on'), { once: true }); } };
  const label = (off: boolean) => { b.classList.toggle('off', off); b.setAttribute('aria-label', off ? 'Play the film' : 'Pause the film'); };
  b.hidden = false; label(wait);
  new IntersectionObserver(e => { if (b.classList.contains('off')) return; if (e[0].isIntersecting) { load(); v.play().catch(() => {}); } else v.pause(); }, { rootMargin: '25% 0px' }).observe(v);
  b.addEventListener('click', () => { const off = !b.classList.contains('off'); label(off); if (off) v.pause(); else { load(); v.play().catch(() => {}); } });
});
document.querySelectorAll<HTMLDetailsElement>('.menu').forEach(d => d.addEventListener('click', e => { if ((e.target as HTMLElement).closest('div a')) d.open = false; }));

// Enquiry form: builds a WhatsApp message, nothing is stored on the site.
document.querySelectorAll<HTMLFormElement>('form.ask').forEach(f => f.addEventListener('submit', e => {
  e.preventDefault(); const d = new FormData(f), v = (k: string) => String(d.get(k) || '').trim();
  const lines = ['Hello Saini Developers,', `My name is ${v('name')}.`, `Work: ${v('kind')}`, v('area') && `Area: ${v('area')} sq ft`, v('place') && `Location: ${v('place')}`, v('note') && v('note')].filter(Boolean).join('\n');
  const mail = (e as SubmitEvent).submitter?.getAttribute('value') === 'mail';
  const to = mail ? `mailto:${f.dataset.mail}?subject=${encodeURIComponent('Tile work enquiry: ' + v('kind'))}&body=${encodeURIComponent(lines)}` : `https://wa.me/${f.dataset.wa}?text=${encodeURIComponent(lines)}`;
  const a = document.createElement('a'); a.href = to; if (!mail) { a.target = '_blank'; a.rel = 'noopener'; } a.click();
}));
