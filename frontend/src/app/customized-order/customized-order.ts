import { Component } from '@angular/core';
import { KbLayout } from '../shared/kb-layout/kb-layout';

@Component({
  selector: 'app-customized-order',
  standalone: true,
  imports: [KbLayout],
  template: `<app-kb-layout slug="customized-order" title="Customized Order"></app-kb-layout>`
})
export class CustomizedOrder {}
