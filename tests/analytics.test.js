import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const read = (file) => fs.readFileSync(path.join(root, file), 'utf8');

test('analytics provider has Vercel integrations and env-gated third-party scripts', () => {
  const provider = read('src/components/analytics/AnalyticsProvider.tsx');
  assert.match(provider, /@vercel\/analytics/);
  assert.match(provider, /@vercel\/speed-insights/);
  assert.match(provider, /NEXT_PUBLIC_GA_MEASUREMENT_ID/);
  assert.match(provider, /NEXT_PUBLIC_CLARITY_PROJECT_ID/);
  assert.match(provider, /ANALYTICS_CONSENT_KEY/);
});

test('analytics consent banner exposes explicit grant and deny actions', () => {
  const banner = read('src/components/analytics/ConsentBanner.tsx');
  assert.match(banner, /Từ chối/);
  assert.match(banner, /Đồng ý/);
  assert.match(banner, /tcn_analytics_consent/);
});

test('analytics packages are declared as runtime dependencies', () => {
  const packageJson = JSON.parse(read('package.json'));
  assert.ok(packageJson.dependencies['@vercel/analytics']);
  assert.ok(packageJson.dependencies['@vercel/speed-insights']);
});
