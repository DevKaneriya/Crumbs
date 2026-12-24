import { Component } from '@angular/core';
import { KbLayout } from '../shared/kb-layout/kb-layout';

@Component({
  selector: 'app-return-refund',
  standalone: true,
  imports: [KbLayout],
  template: `<app-kb-layout slug="return-refund" title="Return &amp; Refund Policy"></app-kb-layout>`
})
export class ReturnRefund {}
