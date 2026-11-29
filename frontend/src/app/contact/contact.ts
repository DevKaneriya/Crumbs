import { Component, inject, signal } from '@angular/core';
import { Footer } from "../footer/footer";
import { Header } from "../header/header";
import { KbService, StoreInfo } from '../../services/kb.service';

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [Footer, Header],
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
}
