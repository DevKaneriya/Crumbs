import { Directive, OnInit, inject, signal } from '@angular/core';
import {
  KbItem, KbPage, KbSection, KbService, StoreInfo,
  kbItemIcon, kbItemText, kbItemTitle, kbParagraphs,
} from '../../services/kb.service';

/**
 * Base class for pages whose content lives in the knowledge base
 * (return & refund, track order, customized order, terms, privacy).
 * Sub-classes only set `slug`; templates read `page()`, `store()` and the helpers.
 */
@Directive()
export abstract class KbPageComponent implements OnInit {
  protected kb = inject(KbService);
  protected abstract readonly slug: string;

  page = signal<KbPage | null>(null);
  store = signal<StoreInfo>({});
  failed = signal(false);

  paragraphs = kbParagraphs;
  itemText = kbItemText;
  itemTitle = kbItemTitle;
  itemIcon = kbItemIcon;

  ngOnInit(): void {
    this.kb.getPage(this.slug).subscribe({
      next: page => this.page.set(page),
      error: () => this.failed.set(true),
    });
    this.kb.getStoreInfo().subscribe({
      next: info => this.store.set(info),
      error: () => undefined,
    });
  }

  sections(layout: KbSection['layout']): KbSection[] {
    return (this.page()?.sections ?? []).filter(s => s.layout === layout);
  }

  trackItem(index: number, _item: KbItem): number {
    return index;
  }
}
