import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-hero-page',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './hero-page.html',
  styleUrl: './hero-page.css'
})
export class HeroPage {

}
