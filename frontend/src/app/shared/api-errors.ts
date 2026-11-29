import { HttpErrorResponse } from '@angular/common/http';

export interface ApiErrors {
  /** Message for the banner above the submit button ('' when only field errors apply). */
  message: string;
  /** Per-field messages keyed by the API field name, e.g. { email: '...', password: '...' }. */
  fields: Record<string, string>;
}

const NETWORK = "We couldn't reach the server. Please check your internet connection and try again.";
const RATE_LIMIT = 'Too many attempts. Please wait a minute and try again.';
const SERVER = 'Something went wrong on our side. Please try again in a moment.';

function asText(value: unknown): string {
  if (Array.isArray(value)) return value.map(asText).filter(Boolean).join(' ');
  if (typeof value === 'string') return value;
  if (value && typeof value === 'object') return asText(Object.values(value));
  return '';
}

/**
 * Turn any HttpClient error into user-facing text.
 * Understands DRF shapes: {detail}, {error}, {message}, {non_field_errors: [...]}, {field: [...]}.
 */
export function parseApiError(err: unknown, fallback: string): ApiErrors {
  const result: ApiErrors = { message: '', fields: {} };

  if (!(err instanceof HttpErrorResponse)) {
    result.message = fallback;
    return result;
  }
  if (err.status === 0) {
    result.message = NETWORK;
    return result;
  }
  if (err.status === 429) {
    result.message = asText(err.error?.detail) || asText(err.error?.error) || RATE_LIMIT;
    return result;
  }
  if (err.status >= 500) {
    result.message = SERVER;
    return result;
  }

  const body = err.error;
  if (body && typeof body === 'object') {
    for (const [key, value] of Object.entries(body)) {
      const text = asText(value);
      if (!text) continue;
      if (['detail', 'error', 'message', 'non_field_errors'].includes(key)) {
        result.message = result.message ? `${result.message} ${text}` : text;
      } else {
        result.fields[key] = text;
      }
    }
  }

  if (!result.message && !Object.keys(result.fields).length) {
    result.message = fallback;
  }
  return result;
}

export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
