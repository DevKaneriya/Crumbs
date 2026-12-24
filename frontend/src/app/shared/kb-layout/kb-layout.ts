import { Component, Input } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { Header } from '../../header/header';
import { Footer } from '../../footer/footer';
import { HelpHero } from '../help-hero/help-hero';
import { KbPageComponent } from '../kb-page';
import { KbSection } from '../../../services/kb.service';

/**
 * One layout for every knowledge-base page (returns, terms, privacy, track order, customized order).
 * Content is edited in Django admin → Knowledge Base → Policy pages.
 */
@Component({
  selector: 'app-kb-layout',
  standalone: true,
  imports: [Header, Footer, HelpHero, RouterLink],
  templateUrl: './kb-layout.html',
  styleUrl: './kb-layout.css'
})
export class KbLayout extends KbPageComponent {
  @Input({ required: true }) slug = '';
  /** Shown until the page content has loaded. */
  @Input({ required: true }) title = '';

  constructor(private router: Router) { super(); }

  main(): KbSection[] {
    return (this.page()?.sections ?? []).filter(s => s.layout !== 'contact');
  }

  /** Sections listed in the "On this page" menu (only worth showing when there are several). */
  toc(): KbSection[] {
    const headed = this.main().filter(s => s.heading);
    return headed.length > 2 ? headed : [];
  }

  id(s: KbSection): string {
    return s.anchor || `section-${s.id}`;
  }

  jump(event: Event, s: KbSection): void {
    event.preventDefault();
    document.getElementById(this.id(s))?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /** Links inside the admin-written text are plain anchors: route internal ones without reloading the app. */
  onClick(event: MouseEvent): void {
    const link = (event.target as HTMLElement).closest('.kb-rich a');
    const href = link?.getAttribute('href') ?? '';
    if (!/^\/(?!\/)/.test(href) || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    this.router.navigateByUrl(href);
  }
}
