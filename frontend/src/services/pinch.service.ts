import { Injectable, NgZone, inject } from '@angular/core';

interface Seed {
  x: number; y: number; vx: number; vy: number;
  size: number; long: number; turn: number; spin: number;
  color: string; age: number; life: number;
  /** Seeds flying to the cart: start, bend and end of the arc. The others just fall. */
  arc?: { x0: number; y0: number; x1: number; y1: number; x2: number; y2: number };
}

/** Saunf green, sugar pink, orange, gold, mint, sugar white: the colours of the starting animation. */
const COLORS = ['#9dbb45', '#9dbb45', '#f0458c', '#f7861c', '#ffc62e', '#32b57d', '#fff1dc'];
const MAX_SEEDS = 110;
/** Trail: only a quick mouse (px per ms) spills seeds, one every so many px. */
const SPILL_SPEED = .9;
const SPILL_EVERY = 45;
/** Focused or private pages, and places that react by themselves, stay still. */
const QUIET_PAGES = /^\/(checkout|account|admin)/;
const QUIET_PLACES = 'input, textarea, select, app-chat-widget';

/**
 * "A pinch of mukhwas": a quick mouse spills a few seeds, a click sprinkles some,
 * and adding to the cart throws a pinch into the cart icon.
 * Draws on one canvas that never takes clicks, and only runs while seeds are in the air.
 */
@Injectable({ providedIn: 'root' })
export class PinchService {
  private zone = inject(NgZone);
  private canvas?: HTMLCanvasElement;
  private ctx?: CanvasRenderingContext2D | null;
  private seeds: Seed[] = [];
  private running = false;
  private last = 0;
  private click?: { x: number; y: number; at: number; el: Element };
  private from?: { x: number; y: number; at: number };
  private travelled = 0;

  /** Called once by the root component. */
  start(): void {
    if (this.canvas || typeof document === 'undefined') return;
    this.canvas = document.createElement('canvas');
    this.canvas.setAttribute('aria-hidden', 'true');
    this.canvas.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:19000;display:none';
    document.body.appendChild(this.canvas);
    this.ctx = this.canvas.getContext('2d');

    // Capture phase: the click is known before any button handler runs.
    this.zone.runOutsideAngular(() => {
      document.addEventListener('click', e => this.onClick(e), true);
      document.addEventListener('pointermove', e => this.onMove(e), { passive: true });
    });
  }

  /** Throws a pinch from the button just clicked into the cart icon, then calls `landed`; at once if there is nothing to show. */
  toCart(landed: () => void): void {
    const c = this.click;
    const fresh = c && performance.now() - c.at < 300 && !c.el.closest('.cart-sidebar, app-chat-widget');
    const icon = [...document.querySelectorAll<HTMLElement>('[data-tooltip="Cart"] .ic-btn')].find(e => e.offsetParent !== null);
    if (!fresh || !icon || !this.ctx || this.calm()) { landed(); return; }

    const r = icon.getBoundingClientRect();
    const x2 = r.left + r.width / 2;
    const y2 = Math.max(-10, r.top + r.height / 2); // header scrolled away: leave over the top edge
    for (let i = 0; i < 18; i++) {
      this.add({
        ...this.seed(c.x, c.y, 1.25), life: .42 + i * .011,
        arc: {
          x0: c.x + this.rand(-14, 14), y0: c.y + this.rand(-8, 8),
          x1: c.x + (x2 - c.x) * .35 + this.rand(-50, 50), y1: Math.min(c.y, y2) - this.rand(20, 110),
          x2, y2
        }
      });
    }
    setTimeout(() => {
      icon.animate(
        [{ transform: 'none' }, { transform: 'scale(1.35) rotate(-9deg)' }, { transform: 'scale(.92) rotate(5deg)' }, { transform: 'none' }],
        { duration: 420, easing: 'ease-out' });
    }, 430);
    setTimeout(() => this.zone.run(landed), 640);
  }

  private onClick(e: MouseEvent): void {
    const el = e.target as Element;
    let { clientX: x, clientY: y } = e;
    if (e.detail === 0) { // from the keyboard: no pointer position
      const r = el.getBoundingClientRect();
      x = r.left + r.width / 2; y = r.top + r.height / 2;
    }
    this.click = { x, y, at: performance.now(), el };

    if ((e as PointerEvent).pointerType !== 'mouse' || e.detail === 0 || this.quiet(el)) return;
    for (let i = 0; i < 10; i++) {
      const a = this.rand(-Math.PI, 0), v = this.rand(90, 260);
      this.add({ ...this.seed(x, y), vx: Math.cos(a) * v, vy: Math.sin(a) * v - 40 });
    }
  }

  private onMove(e: PointerEvent): void {
    if (e.pointerType !== 'mouse') return;
    const now = performance.now(), p = this.from;
    this.from = { x: e.clientX, y: e.clientY, at: now };
    if (!p || now - p.at > 80 || e.buttons) { this.travelled = 0; return; }
    const d = Math.hypot(e.clientX - p.x, e.clientY - p.y);
    if (d / Math.max(1, now - p.at) < SPILL_SPEED) { this.travelled = 0; return; }
    this.travelled += d;
    if (this.travelled < SPILL_EVERY || this.quiet(e.target as Element)) return;
    this.travelled = 0;
    this.add({ ...this.seed(e.clientX + 7, e.clientY + 10, .85), vx: (e.clientX - p.x) * 2 + this.rand(-25, 25), vy: this.rand(-40, 20) });
  }

  private quiet(el: Element): boolean {
    return this.calm() || QUIET_PAGES.test(location.pathname) || !!el.closest?.(QUIET_PLACES)
      || document.documentElement.classList.contains('intro-on');
  }

  private seed(x: number, y: number, scale = 1): Seed {
    const color = COLORS[Math.floor(Math.random() * COLORS.length)];
    return {
      x, y, vx: 0, vy: 0, color, age: 0, life: this.rand(.55, .85),
      size: this.rand(1.9, 2.9) * scale, long: color === COLORS[0] ? 2.3 : this.rand(1, 1.5), // saunf is long, sugar is round
      turn: this.rand(0, 6.3), spin: this.rand(-7, 7)
    };
  }

  private calm(): boolean {
    return matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  private add(s: Seed): void {
    if (this.seeds.length >= MAX_SEEDS) this.seeds.shift();
    this.seeds.push(s);
    if (this.running) return;
    this.running = true;
    const c = this.canvas!, k = Math.min(devicePixelRatio || 1, 2);
    c.width = innerWidth * k; c.height = innerHeight * k; c.style.display = 'block';
    this.ctx!.setTransform(k, 0, 0, k, 0, 0);
    this.last = performance.now();
    this.zone.runOutsideAngular(() => requestAnimationFrame(t => this.frame(t)));
  }

  private frame(now: number): void {
    const dt = Math.min(.04, Math.max(0, (now - this.last) / 1000)), g = this.ctx!;
    this.last = now;
    g.clearRect(0, 0, innerWidth, innerHeight);
    this.seeds = this.seeds.filter(s => (s.age += dt) < s.life);
    for (const s of this.seeds) {
      const t = s.age / s.life;
      s.turn += s.spin * dt;
      if (s.arc) {
        const a = s.arc, q = t * t * (3 - 2 * t), u = 1 - q; // eases out of the button and into the cart
        s.x = u * u * a.x0 + 2 * u * q * a.x1 + q * q * a.x2;
        s.y = u * u * a.y0 + 2 * u * q * a.y1 + q * q * a.y2;
        g.globalAlpha = 1;
      } else {
        s.vy += 760 * dt; s.vx *= 1 - 1.6 * dt;
        s.x += s.vx * dt; s.y += s.vy * dt;
        g.globalAlpha = t < .55 ? 1 : (1 - t) / .45;
      }
      g.save();
      g.translate(s.x, s.y); g.rotate(s.turn);
      g.fillStyle = s.color; g.strokeStyle = 'rgba(70, 30, 15, .32)'; g.lineWidth = .7;
      g.beginPath(); g.ellipse(0, 0, s.size * s.long, s.size, 0, 0, 6.3); g.fill(); g.stroke();
      g.fillStyle = 'rgba(255, 255, 255, .55)';
      g.beginPath(); g.ellipse(-s.size * .3 * s.long, -s.size * .35, s.size * .45, s.size * .25, 0, 0, 6.3); g.fill();
      g.restore();
    }
    if (this.seeds.length) requestAnimationFrame(t => this.frame(t));
    else { this.running = false; this.canvas!.style.display = 'none'; }
  }

  private rand(a: number, b: number): number { return a + Math.random() * (b - a); }
}
