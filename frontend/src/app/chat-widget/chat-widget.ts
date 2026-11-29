import { Component, ElementRef, HostListener, OnDestroy, OnInit, ViewChild, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { Subscription } from 'rxjs';
import {
  ChatAction, ChatCard, ChatConfig, ChatContact, ChatMessage, ChatbotService, renderChatMarkdown,
} from '../../services/chatbot.service';
import { Cartservice } from '../../services/cartservice';
import { Wishlistservice } from '../../services/wishlistservice';
import { Auth } from '../../services/auth';

const SESSION_KEY = 'crumbs_chat_session';
const MAX_CHARS = 1000;

@Component({
  selector: 'app-chat-widget',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './chat-widget.html',
  styleUrl: './chat-widget.css',
})
export class ChatWidget implements OnInit, OnDestroy {
  private chat = inject(ChatbotService);
  private cart = inject(Cartservice);
  private wishlist = inject(Wishlistservice);
  private auth = inject(Auth);
  private router = inject(Router);
  private sanitizer = inject(DomSanitizer);
  private host = inject<ElementRef<HTMLElement>>(ElementRef);

  @ViewChild('scroller') scroller?: ElementRef<HTMLDivElement>;
  @ViewChild('input') input?: ElementRef<HTMLTextAreaElement>;

  readonly maxChars = MAX_CHARS;
  config = signal<ChatConfig | null>(null);
  open = signal(false);
  sending = signal(false);
  messages = signal<ChatMessage[]>([]);
  draft = signal('');
  notice = signal<string | null>(null);
  offlineContact = signal<ChatContact | null>(null);

  showQuickReplies = computed(() => !this.sending() && !this.messages().some(m => m.role === 'user'));

  private sessionId: string | null = null;
  private historyLoaded = false;
  private htmlCache = new Map<string, SafeHtml>();
  private subs = new Subscription();

  ngOnInit(): void {
    if (typeof window === 'undefined') return;
    this.sessionId = this.readSession();
    this.loadConfig();
    // Reload config when the user logs in/out (staff get admin quick replies).
    this.subs.add(this.auth.currentUser$.subscribe(() => this.loadConfig()));
  }

  ngOnDestroy(): void {
    this.subs.unsubscribe();
  }

  // ---------------------------------------------------------------- UI events

  toggle(): void {
    this.open.update(v => !v);
    if (this.open()) {
      this.loadHistory();
      setTimeout(() => { this.scrollToBottom(); this.input?.nativeElement.focus(); }, 50);
    }
  }

  close(): void {
    this.open.set(false);
  }

  /** Close the panel when the user clicks anywhere outside the widget. */
  @HostListener('document:click', ['$event'])
  onDocumentClick(event: MouseEvent): void {
    if (!this.open()) return;
    // composedPath() is captured at dispatch time, so clicks on elements that get
    // removed by the click itself (e.g. quick-reply chips) still count as inside.
    if (!event.composedPath().includes(this.host.nativeElement)) {
      this.close();
    }
  }

  newChat(): void {
    this.sessionId = null;
    this.writeSession(null);
    this.messages.set([]);
    this.notice.set(null);
    this.offlineContact.set(null);
  }

  onInput(event: Event): void {
    const el = event.target as HTMLTextAreaElement;
    this.draft.set(el.value);
    el.style.height = 'auto';
    // +2 for the top/bottom border (global box-sizing: border-box); scroll only past the max height.
    const height = Math.min(el.scrollHeight + 2, 120);
    el.style.height = height + 'px';
    el.style.overflowY = el.scrollHeight + 2 > 120 ? 'auto' : 'hidden';
  }

  onKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.send();
    }
  }

  quickReply(text: string): void {
    this.send(text);
  }

  send(text?: string): void {
    const message = (text ?? this.draft()).trim();
    if (!message || this.sending()) return;
    if (message.length > MAX_CHARS) {
      this.notice.set(`Please keep messages under ${MAX_CHARS} characters.`);
      return;
    }
    this.notice.set(null);
    this.draft.set('');
    if (this.input) {
      this.input.nativeElement.value = '';
      this.input.nativeElement.style.height = 'auto';
    }
    this.messages.update(list => [...list, { role: 'user', content: message }]);
    this.sending.set(true);
    this.scrollToBottom();

    this.chat.send({
      message,
      sessionId: this.sessionId,
      page: this.router.url,
      cart: this.cart.cart(),
    }).subscribe({
      next: reply => {
        this.sessionId = reply.sessionId;
        this.writeSession(reply.sessionId);
        this.messages.update(list => [...list, reply.message]);
        this.runActions(reply.message.actions ?? []);
        this.sending.set(false);
        this.scrollToBottom();
      },
      error: (err: HttpErrorResponse) => {
        this.sending.set(false);
        if (err.status === 503) {
          this.offlineContact.set(err.error?.contact ?? this.config()?.contact ?? null);
          this.notice.set('Our assistant is offline right now — please reach our team directly.');
        } else if (err.status === 429 || err.status === 400) {
          this.notice.set(err.error?.error ?? 'Please try again in a moment.');
        } else {
          this.notice.set('Could not reach the assistant. Check your connection and try again.');
        }
        this.scrollToBottom();
      },
    });
  }

  rate(msg: ChatMessage, rating: 1 | -1): void {
    if (!msg.id || !this.sessionId || msg.rating === rating) return;
    msg.rating = rating;
    this.messages.update(list => [...list]);
    this.chat.feedback(this.sessionId, msg.id, rating).subscribe({ error: () => undefined });
  }

  addCard(card: ChatCard): void {
    const variant = card.default_variant;
    if (!variant || !card.in_stock) return;
    this.cart.addToCart(card.id, variant, 1);
    this.cart.closeCart();
    this.notice.set(`Added ${card.name} (${variant}) to your cart.`);
  }

  openCart(): void {
    this.cart.openCart();
  }

  /** Route clicks on links inside assistant messages through the Angular router. */
  onMessageClick(event: MouseEvent): void {
    const anchor = (event.target as HTMLElement).closest('a');
    const href = anchor?.getAttribute('href');
    if (!href) return;
    event.preventDefault();
    if (href.startsWith('/')) {
      this.router.navigateByUrl(href);
      if (window.innerWidth < 576) this.close();
    } else {
      window.open(href, href.startsWith('http') ? '_blank' : '_self', 'noopener');
    }
  }

  html(content: string): SafeHtml {
    let cached = this.htmlCache.get(content);
    if (!cached) {
      // renderChatMarkdown escapes all input; only <p>, <ul>, <ol>, <li>, <strong>, <em>, <br>, <a> are produced.
      cached = this.sanitizer.bypassSecurityTrustHtml(renderChatMarkdown(content));
      this.htmlCache.set(content, cached);
    }
    return cached;
  }

  actionsOf(msg: ChatMessage, type: string): ChatAction[] {
    return (msg.actions ?? []).filter(a => a.type === type);
  }

  telLink(phone?: string | null): string {
    return 'tel:' + (phone ?? '').replace(/[^\d+]/g, '');
  }

  // ---------------------------------------------------------------- internals

  private loadConfig(): void {
    this.chat.config().subscribe({
      next: cfg => this.config.set(cfg),
      error: () => this.config.set(null),
    });
  }

  private loadHistory(): void {
    if (this.historyLoaded || !this.sessionId) return;
    this.historyLoaded = true;
    this.chat.history(this.sessionId).subscribe({
      next: res => {
        if (!res.sessionId) {
          this.newChat();
          return;
        }
        // Past actions are shown but never re-executed.
        this.messages.set(res.messages);
        this.scrollToBottom();
      },
      error: () => undefined,
    });
  }

  private runActions(actions: ChatAction[]): void {
    for (const action of actions) {
      if (action.type === 'add_to_cart' && action.productId && action.variant) {
        this.cart.addToCart(action.productId, action.variant, action.quantity ?? 1);
        this.cart.closeCart(); // keep the chat visible; the message offers "View cart"
      } else if (action.type === 'add_to_wishlist' && action.productId) {
        if (!this.wishlist.isInWishlist(action.productId)) {
          this.wishlist.toggleWishlist(action.productId);
        }
      }
    }
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      const el = this.scroller?.nativeElement;
      if (el) el.scrollTop = el.scrollHeight;
    }, 30);
  }

  private readSession(): string | null {
    try { return localStorage.getItem(SESSION_KEY); } catch { return null; }
  }

  private writeSession(id: string | null): void {
    try {
      if (id) localStorage.setItem(SESSION_KEY, id); else localStorage.removeItem(SESSION_KEY);
    } catch { /* storage unavailable (private mode) — session lives in memory only */ }
  }
}
