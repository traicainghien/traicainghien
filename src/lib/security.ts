import { createHmac, timingSafeEqual } from 'node:crypto';

type SignedEnvelope<T> = {
  exp: number;
  data: T;
};

export class RequestBodyTooLargeError extends Error {
  readonly status = 413;

  constructor() {
    super('Request body too large');
    this.name = 'RequestBodyTooLargeError';
  }
}

function encode(value: unknown): string {
  return Buffer.from(JSON.stringify(value), 'utf8').toString('base64url');
}

function decode<T>(value: string): T {
  return JSON.parse(Buffer.from(value, 'base64url').toString('utf8')) as T;
}

function sign(payload: string, secret: string): string {
  return createHmac('sha256', secret).update(payload).digest('base64url');
}

export function requireSecret(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) {
    throw new Error(`Missing required environment secret: ${name}`);
  }
  return value;
}

export function getClientIp(request: Request): string {
  const realIp = request.headers.get('x-real-ip')?.trim();
  if (realIp && /^[A-Fa-f0-9:.]+$/.test(realIp)) return realIp;

  const forwarded = request.headers.get('x-forwarded-for');
  const nearestProxyIp = forwarded?.split(',').map((value) => value.trim()).filter(Boolean).at(-1);
  if (nearestProxyIp && /^[A-Fa-f0-9:.]+$/.test(nearestProxyIp)) return nearestProxyIp;

  return 'unknown';
}

export async function readJsonBody<T>(request: Request, maxBytes = 32 * 1024): Promise<T> {
  const declaredLength = Number(request.headers.get('content-length') || 0);
  if (declaredLength > maxBytes) throw new RequestBodyTooLargeError();

  const raw = await request.text();
  if (Buffer.byteLength(raw, 'utf8') > maxBytes) throw new RequestBodyTooLargeError();
  return JSON.parse(raw) as T;
}

export function isAuthorizedRequest(
  request: Request,
  secret: string,
  headerNames = ['authorization', 'x-admin-token']
): boolean {
  for (const headerName of headerNames) {
    const raw = request.headers.get(headerName)?.trim();
    if (!raw) continue;
    const provided = headerName === 'authorization' && raw.startsWith('Bearer ')
      ? raw.slice('Bearer '.length).trim()
      : raw;
    if (provided.length === secret.length && timingSafeEqual(Buffer.from(provided), Buffer.from(secret))) {
      return true;
    }
  }
  return false;
}

export function createSignedToken<T>(
  data: T,
  secret: string,
  ttlSeconds: number,
  now = Date.now()
): string {
  if (!secret.trim()) throw new Error('Signing secret must not be blank');
  if (!Number.isFinite(ttlSeconds) || ttlSeconds <= 0) {
    throw new Error('Token TTL must be a positive number');
  }

  const envelope: SignedEnvelope<T> = {
    exp: now + ttlSeconds * 1000,
    data,
  };
  const payload = encode(envelope);
  return `${payload}.${sign(payload, secret)}`;
}

export function verifySignedToken<T>(
  token: string,
  secret: string,
  now = Date.now()
): T | null {
  if (!secret.trim()) return null;

  const parts = token.split('.');
  if (parts.length !== 2) return null;

  const [payload, providedSignature] = parts;
  const expectedSignature = sign(payload, secret);
  const provided = Buffer.from(providedSignature);
  const expected = Buffer.from(expectedSignature);
  if (provided.length !== expected.length || !timingSafeEqual(provided, expected)) {
    return null;
  }

  try {
    const envelope = decode<SignedEnvelope<T>>(payload);
    if (!envelope || !Number.isFinite(envelope.exp) || envelope.exp <= now) return null;
    return envelope.data;
  } catch {
    return null;
  }
}
