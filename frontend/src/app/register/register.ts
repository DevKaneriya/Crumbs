import { Component } from '@angular/core';
import { Auth } from '../../services/auth';
import { Footer } from "../footer/footer";
import { Header } from "../header/header";
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { EMAIL_PATTERN, parseApiError } from '../shared/api-errors';

type RegisterField = 'first_name' | 'last_name' | 'email' | 'password';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, Footer, Header, FormsModule, RouterModule],
  templateUrl: './register.html',
  styleUrl: './register.css'
})
export class Register {

  firstName = '';
  lastName = '';
  email = '';
  password = '';
  isSubmitting = false;
  errorMessage = '';
  successMessage = '';
  fieldErrors: Partial<Record<RegisterField, string>> = {};
  /** True when the server says the email is already registered — shows a "Log in instead" link. */
  emailExists = false;

  constructor(
    public auth: Auth,
    private router: Router,
  ) { }

  clearError(field: RegisterField) {
    if (this.fieldErrors[field]) {
      this.fieldErrors = { ...this.fieldErrors, [field]: '' };
    }
    if (field === 'email') this.emailExists = false;
    this.errorMessage = '';
  }

  private validate(): boolean {
    const errors: Partial<Record<RegisterField, string>> = {};
    if (!this.firstName.trim()) errors.first_name = 'Please enter your first name.';
    if (!this.lastName.trim()) errors.last_name = 'Please enter your last name.';
    if (!this.email.trim()) errors.email = 'Please enter your email address.';
    else if (!EMAIL_PATTERN.test(this.email.trim())) errors.email = 'Please enter a valid email address.';
    if (!this.password) errors.password = 'Please choose a password.';
    else if (this.password.length < 8) errors.password = 'Password must be at least 8 characters long.';
    this.fieldErrors = errors;
    return Object.keys(errors).length === 0;
  }

  register() {
    this.errorMessage = '';
    this.successMessage = '';
    this.emailExists = false;
    if (!this.validate()) return;

    this.isSubmitting = true;
    this.auth.register({
      first_name: this.firstName.trim(),
      last_name: this.lastName.trim(),
      email: this.email.trim(),
      password: this.password
    }).subscribe({
      next: () => {
        this.isSubmitting = false;
        this.successMessage = 'Account created successfully. Redirecting to your account...';
        this.router.navigate(['/account'], { replaceUrl: true });
      },
      error: (err) => {
        this.isSubmitting = false;
        const parsed = parseApiError(err, "We couldn't create your account. Please check your details and try again.");
        this.fieldErrors = parsed.fields as Partial<Record<RegisterField, string>>;
        this.emailExists = /already exists/i.test(parsed.fields['email'] ?? '');
        this.errorMessage = parsed.message;
      }
    });
  }

}
