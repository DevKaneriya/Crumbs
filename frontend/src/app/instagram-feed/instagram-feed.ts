import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-instagram-feed',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './instagram-feed.html',
  styleUrl: './instagram-feed.css'
})
export class InstagramFeed {

  images = [
    { src: 'assets/insta1.webp', alt: 'Mukhwas jar with chai' },
    { src: 'assets/insta2.webp', alt: 'Colorful fennel seeds in brass bowl' },
    { src: 'assets/insta3.webp', alt: 'Gift box of assorted mukhwas' },
    { src: 'assets/insta4.webp', alt: 'Silver spoons with mouth fresheners' },
    { src: 'assets/insta5.webp', alt: 'Traditional paan presentation' },
    { src: 'assets/insta6.webp', alt: 'Festive dining table with mukhwas' }
  ];
}
