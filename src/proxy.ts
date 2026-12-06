import { NextRequest, NextResponse } from 'next/server';

export function proxy(request: NextRequest) {
  if (request.nextUrl.hostname === 'www.traicainghien.com') {
    const canonicalUrl = new URL(request.nextUrl.pathname + request.nextUrl.search, 'https://traicainghien.com');
    return NextResponse.redirect(canonicalUrl, 308);
  }

  const nonce = btoa(crypto.randomUUID());
  const requestHeaders = new Headers(request.headers);
  requestHeaders.set('x-nonce', nonce);
  const response = NextResponse.next({ request: { headers: requestHeaders } });
  response.headers.set('Content-Security-Policy', [
    "default-src 'self'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'none'", "object-src 'none'",
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'`, "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob: https://images.unsplash.com https://c.clarity.ms", "font-src 'self' data:",
         "connect-src 'self' https://api.telegram.org https://graph.facebook.com https://api.resend.com https://www.google-analytics.com https://region1.google-analytics.com https://*.clarity.ms",
  ].join('; '));
  return response;
}

export const config = { matcher: ['/((?!_next/static|_next/image|favicon.ico).*)'] };
