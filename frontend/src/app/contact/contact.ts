import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Footer } from "../footer/footer";
import { Header } from "../header/header";
import { HelpHero } from '../shared/help-hero/help-hero';
import { KbService, StoreInfo } from '../../services/kb.service';

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [Footer, Header, HelpHero, RouterLink],
  templateUrl: './contact.html',
  styleUrl: './contact.css'
})
export class Contact {
  private kb = inject(KbService);
  store = signal<StoreInfo>({});

  constructor() {
    this.kb.getStoreInfo().subscribe({
      next: info => this.store.set(info),
      error: () => undefined,
    });
  }

  whatsappLink(): string {
    return 'https://wa.me/' + (this.store()['whatsapp'] ?? '').replace(/\D/g, '');
  }
}
