import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { sanitizeAnalyticsEvent } from '../src/lib/analytics.ts';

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

test('analytics event sanitizer keeps only allowlisted, bounded article fields', () => {
  const result = sanitizeAnalyticsEvent('article_view', {
    content_type: 'article',
    pillar: 'XayDungThoiQuen',
    read_time_bucket: '10_plus',
    email: 'reader@example.com',
    raw_query: '?email=reader@example.com',
  });

  assert.deepEqual(result, {
    name: 'article_view',
    params: {
      content_type: 'article',
      pillar: 'XayDungThoiQuen',
      read_time_bucket: '10_plus',
    },
  });
});

test('analytics event sanitizer rejects unknown event names and unbounded values', () => {
  assert.equal(sanitizeAnalyticsEvent('unknown_event', { value: 'x' }), null);
  assert.equal(sanitizeAnalyticsEvent('cta_click', { cta_name: 'x'.repeat(200) }), null);
});

test('analytics source defines the required event contract and consent gate', () => {
  const source = read('src/lib/analytics.ts');
  for (const name of ['article_view', 'article_scroll_depth', 'article_related_click', 'cta_click', 'course_gate_open', 'course_otp_verified', 'quiz_start', 'quiz_complete']) {
    assert.match(source, new RegExp(name));
  }
  assert.match(source, /tcn_analytics_consent/);
  assert.match(source, /email|ip|confession/i);
});

test('article analytics instruments one view and bounded scroll depth events', () => {
  const component = read('src/components/analytics/ArticleAnalytics.tsx');
  assert.match(component, /article_view/);
  assert.match(component, /article_scroll_depth/);
  assert.match(component, /25|50|75|90/);
});

test('article detail page mounts the analytics boundary and related cards emit clicks', () => {
  const page = read('src/app/bai-viet/[slug]/page.tsx');
  const related = read('src/components/RelatedArticles.tsx');
  assert.match(page, /ArticleAnalytics/);
  assert.match(related, /article_related_click/);
});

test('analytics operations document defines public IDs, consent, and forbidden data', () => {
  const doc = read('docs/seo/analytics-dashboard.md');
  assert.match(doc, /NEXT_PUBLIC_GA_MEASUREMENT_ID/);
  assert.match(doc, /NEXT_PUBLIC_CLARITY_PROJECT_ID/);
  assert.match(doc, /tcn_analytics_consent/);
  assert.match(doc, /Không gửi email, IP/);
});
