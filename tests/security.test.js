import test from 'node:test';
import assert from 'node:assert/strict';
import { createSignedToken, requireSecret, verifySignedToken } from '../src/lib/security.ts';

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
