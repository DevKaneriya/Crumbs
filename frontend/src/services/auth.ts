import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, catchError, firstValueFrom, map, of, tap } from 'rxjs';
import { Wishlistservice } from './wishlistservice';
import { Cartservice } from './cartservice';
import { environment } from '../environments/environment';

interface AuthUser {
  id: number;
  first_name: string;
  last_name: string;
  name: string;
  email: string;
  username: string;
  is_staff: boolean;
}

interface AuthResponse {
  message: string;
  user: AuthUser;
}

interface SessionResponse {
  authenticated: boolean;
  user: AuthUser | null;
}

@Injectable({
  providedIn: 'root'
})
export class Auth {

  private storageKey = 'auth_user';
  private currentUserSubject = new BehaviorSubject<AuthUser | null>(null);
  currentUser$ = this.currentUserSubject.asObservable();
  private initPromise: Promise<void> | null = null;

  constructor(
    private http: HttpClient,
    private wishlistService: Wishlistservice,
    private cartService: Cartservice
  ) {}

  initialize(): Promise<void> {
    if (this.initPromise) {
      return this.initPromise;
    }

    this.initPromise = (async () => {
      if (!this.isBrowser()) {
        return;
      }

      this.initializeCsrfCookie();

      // A still-valid access cookie restores the session straight away.
      let session = await this.getSession();

      // Access token expired (it lasts 1 hour): use the 7-day refresh cookie, then check again.
      if (!session.authenticated && await this.refreshAccessToken()) {
        session = await this.getSession();
      }

      if (session.authenticated && session.user) {
        // Session restore (page refresh): load from DB, do NOT re-sync local
        this.setCurrentUser(session.user, false);
        return;
      }

      if (this.loadSavedUser()) {
        // Was logged in but the session has ended: drop the account's cart/wishlist from this device.
        this.clearCurrentUser();
      } else {
        // Guest: keep their locally saved cart and wishlist.
        this.currentUserSubject.next(null);
      }
    })();

    return this.initPromise;
  }

  register(data: { first_name: string; last_name: string; email: string; password: string }) {
    return this.http.post<AuthResponse>(
      `${environment.apiUrl}/accounts/register/`,
      data,
      { withCredentials: true }
    ).pipe(
      tap(res => this.setCurrentUser(res.user, true)),
    );
  }

  login(data: { email: string; password: string }) {
    return this.http.post<AuthResponse>(
      `${environment.apiUrl}/accounts/login/`,
      data,
      { withCredentials: true }
    ).pipe(
      tap(res => this.setCurrentUser(res.user, true)),
    );
  }

  logout() {
    return this.http.post<{ message: string }>(
      `${environment.apiUrl}/accounts/logout/`,
      {},
      { withCredentials: true }
    ).pipe(
      tap(() => this.clearCurrentUser()),
    );
  }

  requestPasswordReset(email: string) {
    return this.http.post<{ message: string }>(
      `${environment.apiUrl}/accounts/password-reset/`,
      { email },
      { withCredentials: true }
    );
  }

  confirmPasswordReset(uid: string, token: string, new_password: string) {
    return this.http.post<{ message: string }>(
      `${environment.apiUrl}/accounts/password-reset-confirm/`,
      { uid, token, new_password },
      { withCredentials: true }
    );
  }

  user() {
    const currentUser = this.currentUserSubject.value;
    if (currentUser) {
      return of(currentUser);
    }

    // If no current user, try to get fresh session from backend
    return this.http.get<SessionResponse>(
      `${environment.apiUrl}/accounts/session/`,
      { withCredentials: true }
    ).pipe(
      map(res => {
        if (res.authenticated && res.user) {
          this.setCurrentUser(res.user, false);
          return res.user;
        }
        // Return null if not authenticated
        return null as any;
      }),
      catchError(() => {
        this.clearCurrentUser();
        return of(null as any);
      })
    );
  }

  getToken() {
    return null;
  }

  /** Called by the auth interceptor when the session can't be renewed any more. */
  handleSessionExpired() {
    if (this.currentUserSubject.value || this.loadSavedUser()) {
      this.clearCurrentUser();
    }
  }

  isLoggedIn() {
    return !!this.currentUserSubject.value;
  }

  isStaff(): boolean {
    return this.currentUserSubject.value?.is_staff === true;
  }

  isBrowser(): boolean {
    return typeof window !== 'undefined' && !!window.localStorage;
  }

  private loadSavedUser(): AuthUser | null {
    if (!this.isBrowser()) {
      return null;
    }
    const savedUser = localStorage.getItem(this.storageKey);
    if (!savedUser) {
      return null;
    }

    try {
      return JSON.parse(savedUser) as AuthUser;
    } catch {
      localStorage.removeItem(this.storageKey);
      return null;
    }
  }

  private async getSession(): Promise<SessionResponse> {
    try {
      return await firstValueFrom(
        this.http.get<SessionResponse>(
          `${environment.apiUrl}/accounts/session/`,
          { withCredentials: true }
        ).pipe(
          catchError(() => of({ authenticated: false, user: null }))
        )
      );
    } catch {
      return { authenticated: false, user: null };
    }
  }

  private async refreshAccessToken(): Promise<boolean> {
    try {
      await firstValueFrom(
        this.http.post<{ message: string }>(
          `${environment.apiUrl}/accounts/refresh/`,
          {},
          { withCredentials: true }
        )
      );
      return true;
    } catch {
      return false;
    }
  }

  private initializeCsrfCookie() {
    this.http.get(`${environment.apiUrl}/accounts/csrf/`, { withCredentials: true }).subscribe({
      next: () => undefined,
      error: () => undefined,
    });
  }

  private setCurrentUser(user: AuthUser, isNewLogin: boolean = false) {
    this.currentUserSubject.next(user);
    if (this.isBrowser()) {
      localStorage.setItem(this.storageKey, JSON.stringify(user));
    }
    if (isNewLogin) {
      // Fresh login: merge guest local items into DB
      this.cartService.syncCart();
      this.wishlistService.syncWishlist();
    } else {
      // Session restore (page refresh): DB is source of truth, load from it
      this.cartService.loadFromDB();
      this.wishlistService.loadFromDBRemote();
    }
  }

  private clearCurrentUser() {
    this.currentUserSubject.next(null);
    if (this.isBrowser()) {
      localStorage.removeItem(this.storageKey);
    }
    this.cartService.clearCart(true);
    this.wishlistService.clearWishlist(true);
  }
}
