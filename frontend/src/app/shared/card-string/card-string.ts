import { Component, EventEmitter, Input, Output } from '@angular/core';
import { RouterLink } from '@angular/router';

/** Categories with a painted card in assets/category/labels/<route>.webp. */
export const PAINTED_CARDS: Record<string, string> = {
  'all-products': 'Shop All',
  'best-sellers': 'Best Sellers',
  'sugar-free': 'Sugar Free',
  'mukhwas': 'Mukhwas',
  'churan': 'Churan',
  'supari': 'Supari',
  'pan': 'Pan',
  'tiny-miny': 'Tiny Miny',
  'gifts-combos': "Combo's",
};

/** A short jute string with a few category cards pegged to it: a small echo of the category navigation. */
@Component({
  selector: 'app-card-string',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './card-string.html',
  styleUrl: './card-string.css'
})
export class CardString {
  /** Category routes, left to right. Each must be in PAINTED_CARDS. */
  @Input({ required: true }) routes: string[] = [];
  @Output() picked = new EventEmitter<void>();

  readonly names = PAINTED_CARDS;

  /** Same parabola as the string: 0 at the ends, 1 in the middle. */
  drop(i: number): number {
    const t = (i + 0.5) / this.routes.length;
    return 4 * t * (1 - t);
  }
}
