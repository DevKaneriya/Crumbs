import { AfterViewInit, ChangeDetectorRef, Component, ElementRef, HostListener, OnDestroy, ViewChild, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import { Wishlistservice } from '../../services/wishlistservice';
import { Searchservice } from '../../services/searchservice';
import { SearchSmall } from '../search-small/search-small';
import { Cartservice } from '../../services/cartservice';
import { Auth } from '../../services/auth';
import { Cart } from "../cart/cart";
import { CardString, PAINTED_CARDS } from '../shared/card-string/card-string';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, SearchSmall, Cart, CardString],
  templateUrl: './header.html',
  styleUrls: ['./header.css']
})
export class Header implements AfterViewInit, OnDestroy {
  isMenuOpen = false;
  /** True once the full header has scrolled out of view and the floating bar is shown. */
  isStuck = false;
  /** Page scroll progress (0–1), drawn as the line along the floating bar. */
  progress = 0;

  /** Every painted category card hangs in the menu. */
  readonly menuCards = Object.keys(PAINTED_CARDS);

  @ViewChild('menu') menu?: ElementRef<HTMLElement>;
  @ViewChild('menuToggle') menuToggle?: ElementRef<HTMLElement>;
  @ViewChild('offerBar') offerBar?: ElementRef<HTMLElement>;

  constructor(
    private router: Router,
    public wishlistService: Wishlistservice,
    public search: Searchservice,
    public cartService: Cartservice,
    public auth: Auth,
    private cdr: ChangeDetectorRef
  ) {
    // The page behind an open drawer must not scroll.
    effect(() => this.lockScroll(this.cartService.isCartOpen() || this.search.isOpen()));
  }

  ngOnDestroy(): void {
    document.documentElement.classList.remove('panel-open');
  }

  private lockScroll(on: boolean): void {
    document.documentElement.classList.toggle('panel-open', on || this.isMenuOpen);
  }

  ngAfterViewInit(): void {
    // Pages can open mid-scroll (back navigation / refresh) — set the initial state.
    setTimeout(() => this.updateStuck());
  }

  openSearch() {
    this.closeMenu(false);
    this.search.openSmall();
  }

  toggleCart() {
    this.closeMenu(false);
    this.cartService.toggleCart();
  }

  closeCart() {
    this.cartService.closeCart();
  }

  openMenu() {
    this.isMenuOpen = true;
    this.lockScroll(true);
    this.cdr.detectChanges(); // the panel has to be visible before it can take focus
    this.menu?.nativeElement.querySelector<HTMLElement>('.menu-close')?.focus({ preventScroll: true });
  }

  closeMenu(returnFocus = true) {
    if (!this.isMenuOpen) return;
    this.isMenuOpen = false;
    this.lockScroll(false);
    if (returnFocus) this.menuToggle?.nativeElement.focus({ preventScroll: true });
  }

  /** Tab stays inside the open menu. */
  keepFocus(e: KeyboardEvent) {
    if (e.key !== 'Tab') return;
    const items = this.menu!.nativeElement.querySelectorAll<HTMLElement>('a, button');
    const edge = e.shiftKey ? items[0] : items[items.length - 1];
    if (document.activeElement !== edge) return;
    e.preventDefault();
    (e.shiftKey ? items[items.length - 1] : items[0]).focus();
  }

  @HostListener('document:keydown.escape')
  onEscape() {
    if (this.isMenuOpen) this.closeMenu();
    else if (this.cartService.isCartOpen()) this.closeCart();
  }

  /** The menu only exists on phones and tablets: a rotated or widened screen must not stay locked behind it. */
  @HostListener('window:resize')
  onResize() {
    if (window.innerWidth > 768) this.closeMenu(false);
  }

  @HostListener('window:scroll', [])
  onWindowScroll() {
    const scrollTop = window.scrollY || document.documentElement.scrollTop;
    document.documentElement.style.setProperty('--scroll', scrollTop + "px");
    this.updateStuck();
  }

  private updateStuck(): void {
    const y = window.scrollY || document.documentElement.scrollTop;
    // Float in only after the whole header (offer bar + navbar) has scrolled away, so it can drop in cleanly.
    const offerHeight = this.offerBar?.nativeElement.offsetHeight ?? 0;
    const shellHeight = this.offerBar?.nativeElement.nextElementSibling?.clientHeight ?? 80;
    const threshold = offerHeight + shellHeight + 40;
    const stuck = y > threshold;
    if (stuck !== this.isStuck) this.isStuck = stuck;

    const max = document.documentElement.scrollHeight - window.innerHeight;
    this.progress = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
  }

  navigate(path: string) {
    this.router.navigate([path]);
  }
}
