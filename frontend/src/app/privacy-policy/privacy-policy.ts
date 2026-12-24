import { Component } from '@angular/core';
import { KbLayout } from '../shared/kb-layout/kb-layout';

@Component({
  selector: 'app-privacy-policy',
  standalone: true,
  imports: [KbLayout],
  template: `<app-kb-layout slug="privacy" title="Privacy Policy"></app-kb-layout>`
})
export class PrivacyPolicy {}
