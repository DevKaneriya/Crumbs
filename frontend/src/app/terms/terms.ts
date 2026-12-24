import { Component } from '@angular/core';
import { KbLayout } from '../shared/kb-layout/kb-layout';

@Component({
  selector: 'app-terms',
  standalone: true,
  imports: [KbLayout],
  template: `<app-kb-layout slug="terms" title="Terms &amp; Conditions"></app-kb-layout>`
})
export class Terms {}
