import { NextResponse } from 'next/server';

const STATE_COOKIE = 'tcn_tiktok_oauth_state';
const TOKEN_URL = 'https://open.tiktokapis.com/v2/oauth/token/';

function html(title: string, body: string, status = 200) {
  return new NextResponse(`<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>${title}</title></head><body style="font-family:system-ui;max-width:760px;margin:48px auto;padding:0 20px"><h1>${title}</h1>${body}</body></html>`, {
    status,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' },
  });
}

function escapeHtml(value: unknown): string {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[character] || character));
}

export async function GET(request: Request) {
  const url = new URL(request.url);
  const error = url.searchParams.get('error');
  if (error) return html('TikTok chưa cấp quyền', `<p>${error}: ${url.searchParams.get('error_description') || 'Người dùng đã từ chối hoặc hủy cấp quyền.'}</p>`, 400);

  const code = url.searchParams.get('code');
  const state = url.searchParams.get('state');
  const stored = request.headers.get('cookie')?.match(/(?:^|; )tcn_tiktok_oauth_state=([^;]+)/)?.[1];
  const decoded = stored ? decodeURIComponent(stored) : '';
  const [storedState, codeVerifier] = decoded.split('.');
  if (!code || !state || !storedState || state !== storedState || !codeVerifier) {
    return html('TikTok OAuth lỗi', '<p>State/PKCE không hợp lệ hoặc phiên cấp quyền đã hết hạn. Hãy bấm đăng nhập lại.</p>', 400);
  }

  const clientKey = process.env.TIKTOK_CLIENT_KEY?.trim();
  const clientSecret = process.env.TIKTOK_CLIENT_SECRET?.trim();
  if (!clientKey || !clientSecret) return html('TikTok OAuth chưa cấu hình', '<p>Thiếu TIKTOK_CLIENT_KEY hoặc TIKTOK_CLIENT_SECRET trên môi trường chạy web.</p>', 503);
  const redirectUri = process.env.TIKTOK_REDIRECT_URI?.trim() || new URL('/api/tiktok/oauth/callback', request.url).toString();
  const body = new URLSearchParams({ client_key: clientKey, client_secret: clientSecret, code, grant_type: 'authorization_code', redirect_uri: redirectUri, code_verifier: codeVerifier });
  const tokenResponse = await fetch(TOKEN_URL, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body, cache: 'no-store' });
  const payload = await tokenResponse.json().catch(() => ({}));
  if (!tokenResponse.ok || !payload.access_token || !payload.open_id) {
    return html('TikTok không trả token', `<p>HTTP ${tokenResponse.status}. Kiểm tra redirect URI, client secret và quyền đã duyệt trong TikTok Developer Portal.</p>`, 502);
  }

  const response = html('Đã kết nối TikTok', `<p>Authorization thành công. Bố hãy copy hai giá trị dưới đây vào VPS/Vercel Secret, không gửi trong chat:</p><p><b>TIKTOK_ACCESS_TOKEN</b></p><textarea readonly style="width:100%;height:80px">${escapeHtml(payload.access_token)}</textarea><p><b>TIKTOK_OPEN_ID</b></p><textarea readonly style="width:100%;height:40px">${escapeHtml(payload.open_id)}</textarea><p>Token refresh: <code>${payload.refresh_token ? 'đã nhận' : 'không có'}</code>. Có thể đóng tab này sau khi lưu.</p>`);
  response.cookies.set(STATE_COOKIE, '', { httpOnly: true, secure: process.env.NODE_ENV === 'production', sameSite: 'lax', maxAge: 0, path: '/api/tiktok/oauth' });
  return response;
}
