import { AfterViewInit, Component, ElementRef, HostListener, OnInit, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { Wishlistservice } from '../../services/wishlistservice';
import { Searchservice } from '../../services/searchservice';
import { SearchSmall } from '../search-small/search-small';
import { Cartservice } from '../../services/cartservice';
import { Cart } from "../cart/cart";

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule, RouterLink, SearchSmall, Cart],
  templateUrl: './header.html',
  styleUrls: ['./header.css']
})
export class Header implements OnInit, AfterViewInit {
  isMenuOpen = false;
  /** True once the full header has scrolled out of view and the floating bar is shown. */
  isStuck = false;
  /** Page scroll progress (0–1), drawn as the line along the floating bar. */
  progress = 0;

  @ViewChild('offerBar') offerBar?: ElementRef<HTMLElement>;

  constructor(
    private router: Router,
    public wishlistService: Wishlistservice,
    public search: Searchservice,
    public cartService: Cartservice
  ) { }

  ngOnInit(): void {
    // Wishlist loads from local storage inside the Wishlistservice constructor
  }

  ngAfterViewInit(): void {
    // Pages can open mid-scroll (back navigation / refresh) — set the initial state.
    setTimeout(() => this.updateStuck());
  }

  openSearch() {
    this.isMenuOpen = false;
    this.search.openSmall();
  }

  toggleCart() {
    this.cartService.toggleCart();
    this.isMenuOpen = false;
  }

  closeCart() {
    this.cartService.closeCart();
  }

  toggleMenu() {
    this.isMenuOpen = !this.isMenuOpen;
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
    if (this.isMenuOpen && window.innerWidth <= 1024) {
      this.toggleMenu();
    }
  }
}
