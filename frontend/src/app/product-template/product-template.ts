import { CommonModule } from '@angular/common';
import { Component, ElementRef, NgZone, OnDestroy, OnInit } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { CatalogService } from '../../services/catalog.service';
import { Category } from '../../models/catalog.models';
import { PAINTED_CARDS } from '../shared/card-string/card-string';

/** Empty space at each end of the string, in card columns. Matches grid-template-columns in the css. */
const EDGE = 0.45;

@Component({
  selector: 'app-product-template',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './product-template.html',
  styleUrls: ['./product-template.css']
})
export class ProductTemplate implements OnInit, OnDestroy {

  categories: Category[] = [];
  isLoading = true;

  /** Categories with a painted card; a new one shows its icon and name instead. */
  readonly painted = PAINTED_CARDS;

  // Each card is a damped pendulum: angle and speed in degrees and degrees per second.
  private cards: { el: HTMLElement; angle: number; speed: number; pull: number }[] = [];
  private frame = 0;
  private last = 0;
  private breeze?: ReturnType<typeof setInterval>;
  private readonly unlisten = new AbortController();

  constructor(
    private catalogService: CatalogService,
    private host: ElementRef<HTMLElement>,
    private zone: NgZone
  ) { }

  ngOnInit() {
    this.isLoading = true;
    this.catalogService.getCategories().subscribe({
      next: (categories) => {
        this.categories = categories;
        this.isLoading = false;
        setTimeout(() => { this.showCurrent(); this.zone.runOutsideAngular(() => this.hangCards()); });
      },
      error: (err) => {
        console.error('Error loading categories:', err);
        this.isLoading = false;
      }
    });
  }

  ngOnDestroy(): void {
    this.unlisten.abort();
    clearInterval(this.breeze);
    cancelAnimationFrame(this.frame);
  }

  /** How far down the string is at card i, from 0 (ends) to 1 (middle). */
  drop(i: number, n: number): number {
    const t = (EDGE + i + 0.5) / (n + 2 * EDGE);
    return 4 * t * (1 - t);
  }

  /** On phones the row scrolls sideways: start with the current category in view. */
  private showCurrent(): void {
    const scroller = this.host.nativeElement.querySelector<HTMLElement>('.scroller');
    const on = scroller?.querySelector<HTMLElement>('.on');
    if (scroller && on) scroller.scrollLeft = on.offsetLeft - (scroller.clientWidth - on.offsetWidth) / 2;
  }

  /** Brushing the pointer past a card, scrolling the row, or the odd breeze sets the cards swinging. */
  private hangCards(): void {
    if (this.unlisten.signal.aborted || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const scroller = this.host.nativeElement.querySelector<HTMLElement>('.scroller')!;
    const options = { passive: true, signal: this.unlisten.signal };

    this.cards = Array.from(scroller.querySelectorAll<HTMLElement>('a.slot'), (slot, i) => {
      // slightly different stiffness, so the cards never swing in lockstep
      const card = { el: slot.querySelector<HTMLElement>('.hang')!, angle: 0, speed: 0, pull: 26 + (i * 7) % 11 };
      slot.addEventListener('pointermove', e => {
        if (e.pointerType === 'mouse') this.push(card, -e.movementX * 1.6);
      }, options);
      return card;
    });

    let x = scroller.scrollLeft;
    scroller.addEventListener('scroll', () => {
      const moved = scroller.scrollLeft - x;
      x = scroller.scrollLeft;
      this.cards.forEach(card => this.push(card, moved * 0.9));
    }, options);

    this.blow(34);
    this.breeze = setInterval(() => {
      if (!document.hidden && scroller.getBoundingClientRect().bottom > 0) this.blow(9);
    }, 7000);
  }

  /** A gust that travels along the string from left to right. */
  private blow(strength: number): void {
    this.cards.forEach((card, i) => setTimeout(() => this.push(card, -strength), i * 80));
  }

  private push(card: { speed: number }, amount: number): void {
    card.speed = Math.max(-46, Math.min(46, card.speed + amount));
    if (this.frame || this.unlisten.signal.aborted) return;
    this.last = performance.now();
    this.frame = requestAnimationFrame(now => this.swing(now));
  }

  private swing(now: number): void {
    const dt = Math.min((now - this.last) / 1000, 0.032);
    this.last = now;
    let moving = false;
    for (const card of this.cards) {
      card.speed += (-card.pull * card.angle - 1.5 * card.speed) * dt;
      card.angle += card.speed * dt;
      if (Math.abs(card.angle) < 0.03 && Math.abs(card.speed) < 0.2) card.angle = card.speed = 0;
      else moving = true;
      card.el.style.setProperty('--swing', `${card.angle.toFixed(2)}deg`);
    }
    this.frame = moving ? requestAnimationFrame(t => this.swing(t)) : 0;
  }
}
