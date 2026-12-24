import { AfterViewInit, Component, ElementRef, Input, inject } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

/** Banner shared by the help & policy pages: breadcrumb, title, intro and links to the sibling pages. */
@Component({
  selector: 'app-help-hero',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './help-hero.html',
  styleUrl: './help-hero.css'
})
export class HelpHero implements AfterViewInit {
  private host: ElementRef<HTMLElement> = inject(ElementRef);

  @Input({ required: true }) title = '';
  @Input() intro = '';

  readonly links = [
    { path: '/track-order', label: 'Track order', icon: 'bi-truck' },
    { path: '/return-refund', label: 'Returns & refunds', icon: 'bi-arrow-counterclockwise' },
    { path: '/customized-order', label: 'Custom orders', icon: 'bi-gift' },
    { path: '/privacy', label: 'Privacy', icon: 'bi-shield-check' },
    { path: '/terms', label: 'Terms', icon: 'bi-file-text' },
    { path: '/contact', label: 'Contact', icon: 'bi-chat-dots' },
  ];

  /** On phones the row scrolls sideways: start with the current page's tab in view. */
  ngAfterViewInit(): void {
    setTimeout(() => {
      const track = this.host.nativeElement.querySelector<HTMLElement>('.track');
      const on = track?.querySelector<HTMLElement>('.on');
      if (track && on) track.scrollLeft = on.offsetLeft - track.offsetLeft - (track.clientWidth - on.offsetWidth) / 2;
    });
  }
}
