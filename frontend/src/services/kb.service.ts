import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, shareReplay } from 'rxjs';
import { environment } from '../environments/environment';

/** Item of a section list: a plain (inline-HTML) string, or a step / card object. */
export type KbItem = string | { title?: string; text?: string; icon?: string };

export interface KbSection {
  id: number;
  order: number;
  anchor: string;
  layout: 'section' | 'steps' | 'cards' | 'contact';
  heading: string;
  icon: string;
  body: string;
  list_style: '' | 'bullet' | 'numbered';
  items: KbItem[];
  footer: string;
  show_contact_details: boolean;
  cta_label: string;
  cta_link: string;
}

export interface KbPage {
  slug: string;
  title: string;
  intro: string;
  notice: string;
  updated_at: string;
  sections: KbSection[];
}

export type StoreInfo = Record<string, string>;

/**
 * Knowledge base (policies, store info, FAQs) — the same data the chatbot uses.
 * Edit content in Django admin → Knowledge Base.
 */
@Injectable({ providedIn: 'root' })
export class KbService {
  private http = inject(HttpClient);
  private base = `${environment.apiUrl}/kb`;
  private pageCache = new Map<string, Observable<KbPage>>();
  private storeInfo$?: Observable<StoreInfo>;

  getPage(slug: string): Observable<KbPage> {
    if (!this.pageCache.has(slug)) {
      const req$ = this.http.get<KbPage>(`${this.base}/pages/${slug}/`).pipe(shareReplay(1));
      this.pageCache.set(slug, req$);
    }
    return this.pageCache.get(slug)!;
  }

  getStoreInfo(): Observable<StoreInfo> {
    if (!this.storeInfo$) {
      this.storeInfo$ = this.http.get<StoreInfo>(`${this.base}/store-info/`).pipe(shareReplay(1));
    }
    return this.storeInfo$;
  }
}

/** Split a rich-text body into paragraphs (separated by a blank line). */
export function kbParagraphs(text: string | null | undefined): string[] {
  if (!text) return [];
  return text.split(/\n\s*\n/).map(p => p.trim()).filter(Boolean);
}

export function kbItemText(item: KbItem): string {
  return typeof item === 'string' ? item : (item.text ?? '');
}

export function kbItemTitle(item: KbItem): string {
  return typeof item === 'string' ? '' : (item.title ?? '');
}

export function kbItemIcon(item: KbItem): string {
  return typeof item === 'string' ? '' : (item.icon ?? '');
}
