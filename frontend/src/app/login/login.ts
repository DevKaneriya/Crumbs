import { Component, OnInit } from '@angular/core';
import { Router, ActivatedRoute, RouterModule } from '@angular/router';
import { Auth } from '../../services/auth';
import { FormsModule } from '@angular/forms';
import { Header } from "../header/header";
import { Footer } from "../footer/footer";
import { parseApiError } from '../shared/api-errors';

type LoginField = 'email' | 'password';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, RouterModule, Header, Footer],
  templateUrl: './login.html',
  styleUrl: './login.css'
})
export class Login implements OnInit {

  email = '';
  password = '';
  isSubmitting = false;
  errorMessage = '';
  successMessage = '';
  fieldErrors: Partial<Record<LoginField, string>> = {};
  isLoggingOut = false;
  private returnUrl: string = '/';

  constructor(
    public auth: Auth,
    private router: Router,
    private route: ActivatedRoute,
  ) { }

  ngOnInit() {
    // Get return URL from query params or default to /account
    this.returnUrl = this.route.snapshot.queryParams['returnUrl'] || '/';
  }

  clearError(field: LoginField) {
    if (this.fieldErrors[field]) {
      this.fieldErrors = { ...this.fieldErrors, [field]: '' };
    }
    this.errorMessage = '';
  }

  login() {
    this.errorMessage = '';
    this.successMessage = '';

    const errors: Partial<Record<LoginField, string>> = {};
    if (!this.email.trim()) errors.email = 'Please enter your email address.';
    if (!this.password) errors.password = 'Please enter your password.';
    this.fieldErrors = errors;
    if (Object.keys(errors).length) return;

    this.isSubmitting = true;
    this.auth.login({ email: this.email.trim(), password: this.password }).subscribe({
      next: () => {
        this.isSubmitting = false;
        this.successMessage = 'Login successful. Redirecting...';
        this.router.navigateByUrl(this.returnUrl, { replaceUrl: true });
      },
      error: (err) => {
        this.isSubmitting = false;
        const parsed = parseApiError(err, "We couldn't log you in. Please try again.");
        this.fieldErrors = parsed.fields as Partial<Record<LoginField, string>>;
        this.errorMessage = parsed.message;
      }
    });
  }

  logout() {
    this.isLoggingOut = true;
    this.auth.logout().subscribe({
      next: () => {
        this.isLoggingOut = false;
        this.router.navigate(['/account/login'], { replaceUrl: true });
      },
      error: (err) => {
        this.isLoggingOut = false;
        this.errorMessage = parseApiError(err, 'Logout failed. Please try again.').message;
      }
    });
  }

  getUser() {
    this.auth.user().subscribe(res => console.log(res));
  }
}
