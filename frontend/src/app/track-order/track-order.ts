import { Component } from '@angular/core';
import { KbLayout } from '../shared/kb-layout/kb-layout';

@Component({
  selector: 'app-track-order',
  standalone: true,
  imports: [KbLayout],
  template: `<app-kb-layout slug="track-order" title="Track Your Order"></app-kb-layout>`
})
export class TrackOrder {}
