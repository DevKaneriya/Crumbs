import { Component } from '@angular/core';
import { Header } from "../header/header";
import { Footer } from "../footer/footer";
import { KbPageComponent } from '../shared/kb-page';

@Component({
  selector: 'app-terms',
  standalone: true,
  imports: [Header, Footer],
  templateUrl: './terms.html',
  styleUrl: './terms.css'
})
export class Terms extends KbPageComponent {
  protected readonly slug = 'terms';
}
