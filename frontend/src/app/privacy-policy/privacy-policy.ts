import { Component } from '@angular/core';
import { Header } from "../header/header";
import { Footer } from "../footer/footer";
import { KbPageComponent } from '../shared/kb-page';

@Component({
  selector: 'app-privacy-policy',
  standalone: true,
  imports: [Header, Footer],
  templateUrl: './privacy-policy.html',
  styleUrl: './privacy-policy.css'
})
export class PrivacyPolicy extends KbPageComponent {
  protected readonly slug = 'privacy';
}
