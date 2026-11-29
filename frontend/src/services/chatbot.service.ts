import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface ChatCardVariant {
  weight: string;
  price: number;
  in_stock: boolean;
}

export interface ChatCard {
  id: number;
  name: string;
  short: string;
  url: string;
  image: string;
  price_from: number | null;
  original_from: number | null;
  default_variant: string | null;
  in_stock: boolean;
  variants: ChatCardVariant[];
}

export interface ChatAction {
  type: 'add_to_cart' | 'add_to_wishlist' | 'login_prompt' | 'handoff' | string;
  productId?: number;
  productName?: string;
  variant?: string;
  quantity?: number;
  url?: string;
  reference?: string;
  whatsappUrl?: string | null;
  email?: string;
  phone?: string;
}

export interface ChatMessage {
  id?: number;
  role: 'user' | 'assistant';
  content: string;
  cards?: ChatCard[];
  actions?: ChatAction[];
  rating?: number | null;
  isError?: boolean;
  createdAt?: string;
}

export interface ChatContact {
  email?: string;
  phone?: string;
  whatsapp?: string;
  whatsappUrl?: string | null;
  hours?: string;
}

export interface ChatConfig {
  enabled: boolean;
  assistantName: string;
  greeting: string;
  quickReplies: string[];
  contact: ChatContact;
}

export interface ChatReply {
  sessionId: string;
  message: ChatMessage;
}

@Injectable({ providedIn: 'root' })
export class ChatbotService {
  private http = inject(HttpClient);
  private base = `${environment.apiUrl}/chatbot`;

  config(): Observable<ChatConfig> {
    return this.http.get<ChatConfig>(`${this.base}/config/`, { withCredentials: true });
  }

  send(body: { message: string; sessionId: string | null; page: string; cart: unknown[] }): Observable<ChatReply> {
    return this.http.post<ChatReply>(`${this.base}/message/`, body, { withCredentials: true });
  }

  history(sessionId: string): Observable<{ sessionId: string | null; messages: ChatMessage[] }> {
    return this.http.get<{ sessionId: string | null; messages: ChatMessage[] }>(
      `${this.base}/history/`, { params: { sessionId }, withCredentials: true });
  }

  feedback(sessionId: string, messageId: number, rating: 1 | -1): Observable<unknown> {
    return this.http.post(`${this.base}/feedback/`, { sessionId, messageId, rating }, { withCredentials: true });
  }
}

/** Minimal, safe Markdown → HTML for assistant replies (escapes everything first). */
export function renderChatMarkdown(text: string): string {
  const escape = (s: string) => s
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  const inline = (s: string) => escape(s)
    // [label](url) — only site-relative, https, mailto and tel links
    .replace(/\[([^\]]+)\]\(((?:\/|https:\/\/|mailto:|tel:)[^)\s]*)\)/g,
      (_m, label, url) => `<a href="${url}">${label}</a>`)
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*([^*\s][^*]*)\*(?=[\s).,!?]|$)/g, '$1<em>$2</em>');

  const blocks: string[] = [];
  let list: { tag: 'ul' | 'ol'; items: string[] } | null = null;
  let para: string[] = [];

  const flushPara = () => {
    if (para.length) blocks.push(`<p>${para.map(inline).join('<br>')}</p>`);
    para = [];
  };
  const flushList = () => {
    if (list) blocks.push(`<${list.tag}>${list.items.map(i => `<li>${inline(i)}</li>`).join('')}</${list.tag}>`);
    list = null;
  };

  for (const raw of (text || '').split('\n')) {
    const line = raw.trimEnd();
    const bullet = line.match(/^\s*[-*•]\s+(.*)$/);
    const numbered = line.match(/^\s*\d+[.)]\s+(.*)$/);
    if (bullet || numbered) {
      flushPara();
      const tag = bullet ? 'ul' : 'ol';
      if (!list || list.tag !== tag) { flushList(); list = { tag, items: [] }; }
      list.items.push((bullet ?? numbered)![1]);
    } else if (!line.trim()) {
      flushPara();
      flushList();
    } else {
      flushList();
      para.push(line.replace(/^#{1,6}\s+/, ''));
    }
  }
  flushPara();
  flushList();
  return blocks.join('');
}
