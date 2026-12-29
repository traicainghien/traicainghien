import { createHash, randomBytes, randomUUID } from 'node:crypto';
import { NextResponse } from 'next/server';

const TIKTOK_AUTHORIZE_URL = 'https://www.tiktok.com/v2/auth/authorize/';
const STATE_COOKIE = 'tcn_tiktok_oauth_state';

function redirectUri(request: Request): string {
  return process.env.TIKTOK_REDIRECT_URI?.trim()
    || new URL('/api/tiktok/oauth/callback', request.url).toString();
}

export async function GET(request: Request) {
  const clientKey = process.env.TIKTOK_CLIENT_KEY?.trim();
  if (!clientKey) {
    return NextResponse.json({ error: 'TikTok OAuth chưa được cấu hình: thiếu TIKTOK_CLIENT_KEY' }, { status: 503 });
  }

  const state = randomUUID();
  const codeVerifier = randomBytes(32).toString('base64url');
  const codeChallenge = createHash('sha256').update(codeVerifier).digest('base64url');
  const params = new URLSearchParams({
    client_key: clientKey,
    response_type: 'code',
    scope: 'user.info.basic,video.publish,video.upload',
    redirect_uri: redirectUri(request),
    state,
    code_challenge: codeChallenge,
    code_challenge_method: 'S256',
  });

  const response = NextResponse.redirect(`${TIKTOK_AUTHORIZE_URL}?${params.toString()}`);
  response.cookies.set(STATE_COOKIE, `${state}.${codeVerifier}`, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'lax',
    maxAge: 600,
    path: '/api/tiktok/oauth',
  });
  return response;
}
