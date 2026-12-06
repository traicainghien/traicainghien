import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { createSignedToken, getClientIp, readJsonBody, requireSecret, verifySignedToken } from '../src/lib/security.ts';

test('requireSecret rejects missing or blank environment secrets', () => {
  const previous = process.env.TEST_REQUIRED_SECRET;
  delete process.env.TEST_REQUIRED_SECRET;

  assert.throws(
    () => requireSecret('TEST_REQUIRED_SECRET'),
    /Missing required environment secret: TEST_REQUIRED_SECRET/
  );

  process.env.TEST_REQUIRED_SECRET = '   ';
  assert.throws(
    () => requireSecret('TEST_REQUIRED_SECRET'),
    /Missing required environment secret: TEST_REQUIRED_SECRET/
  );

  if (previous === undefined) delete process.env.TEST_REQUIRED_SECRET;
  else process.env.TEST_REQUIRED_SECRET = previous;
});

test('signed tokens round-trip and reject tampering or expiry', () => {
  const secret = 'unit-test-secret';
  const issuedAt = 1_700_000_000_000;
  const token = createSignedToken(
    { id: 'confession-1', action: 'approve' },
    secret,
    60,
    issuedAt
  );

  assert.deepEqual(verifySignedToken(token, secret, issuedAt + 30_000), {
    id: 'confession-1',
    action: 'approve',
  });

  const [payload, signature] = token.split('.');
  const tampered = `${payload}.${signature.slice(0, -1)}${signature.endsWith('a') ? 'b' : 'a'}`;
  assert.equal(verifySignedToken(tampered, secret, issuedAt + 30_000), null);
  assert.equal(verifySignedToken(token, secret, issuedAt + 61_000), null);
});

test('tracked automation sources do not contain literal provider credentials', () => {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const gitCommand = process.platform === 'win32' ? 'C:\\Program Files\\Git\\cmd\\git.exe' : 'git';
  const trackedFiles = execFileSync(gitCommand, ['ls-files', '--', '*.py', '*.js', '*.ts', '*.tsx', '*.json'], {
    cwd: root,
    encoding: 'utf8',
  }).trim().split(/\r?\n/).filter(Boolean);
  const credentialLiteral = /(?:https?:\/\/api\.telegram\.org\/bot\d{9,}:[A-Za-z0-9_-]{20,}|\b\d{9,}:[A-Za-z0-9_-]{20,}\b|\bEA[A-Za-z0-9]{20,}\b|\bPghp\.[A-Za-z0-9_-]{20,}\b|tcn-(?:mod|secret)-secret-[A-Za-z0-9_-]+)/;

  const offenders = trackedFiles
    .filter((file) => file !== 'package-lock.json')
    .filter((file) => credentialLiteral.test(fs.readFileSync(path.join(root, file), 'utf8')));
  assert.deepEqual(offenders, [], `credential literals found in: ${offenders.join(', ')}`);
});

test('public request helpers bound body size and normalize proxy IPs', async () => {
  const request = new Request('https://example.test', {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'x-real-ip': '203.0.113.8' },
    body: JSON.stringify({ ok: true }),
  });

  assert.deepEqual(await readJsonBody(request), { ok: true });
  assert.equal(getClientIp(request), '203.0.113.8');

  const oversized = new Request('https://example.test', {
    method: 'POST',
    headers: { 'content-length': '100' },
    body: '{}',
  });
  await assert.rejects(() => readJsonBody(oversized, 10), /Request body too large/);
});

test('CSP uses request-scoped script nonces instead of unsafe inline scripts', () => {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const nextConfig = fs.readFileSync(path.join(root, 'next.config.mjs'), 'utf8');
  const proxy = fs.readFileSync(path.join(root, 'src', 'proxy.ts'), 'utf8');
  const layout = fs.readFileSync(path.join(root, 'src', 'app', 'layout.tsx'), 'utf8');
  assert.doesNotMatch(nextConfig, /script-src[^;]*'unsafe-inline'/);
  assert.match(proxy, /nonce-/);
  assert.match(proxy, /www\.traicainghien\.com/);
  assert.match(proxy, /NextResponse\.redirect/);
  assert.match(layout, /nonce=/);
});
