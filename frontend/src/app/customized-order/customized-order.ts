import { Component } from '@angular/core';
import { Header } from '../header/header';
import { Footer } from '../footer/footer';
import { KbPageComponent } from '../shared/kb-page';

@Component({
  selector: 'app-customized-order',
  standalone: true,
  imports: [Header, Footer],
  templateUrl: './customized-order.html',
  styleUrl: './customized-order.css'
})
export class CustomizedOrder extends KbPageComponent {
  protected readonly slug = 'customized-order';
}
