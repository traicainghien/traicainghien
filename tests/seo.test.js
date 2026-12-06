import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { absoluteUrl, createBreadcrumbJsonLd, createSiteJsonLd, SITE_URL } from '../src/lib/seo.ts';

const sitemap = fs.readFileSync('src/app/sitemap.ts', 'utf8');

test('sitemap includes public learning hubs and stable article dates', () => {
  assert.match(sitemap, /\/sach/);
  assert.match(sitemap, /\/khoa-hoc/);
  assert.match(sitemap, /getAllCourses/);
  assert.match(sitemap, /parseArticleDate\(article\.date\)/);
  assert.doesNotMatch(sitemap, /lastModified:\s*new Date\(\)/);
});

test('SEO helper creates stable absolute URLs and BreadcrumbList schema', () => {
  assert.equal(SITE_URL, 'https://www.traicainghien.com');
  assert.equal(absoluteUrl('/bai-viet/demo'), 'https://www.traicainghien.com/bai-viet/demo');
  assert.deepEqual(createBreadcrumbJsonLd([
    { name: 'Trang chủ', path: '/' },
    { name: 'Bài viết', path: '/bai-viet' },
    { name: 'Demo', path: '/bai-viet/demo' },
  ]), {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Trang chủ', item: 'https://www.traicainghien.com/' },
      { '@type': 'ListItem', position: 2, name: 'Bài viết', item: 'https://www.traicainghien.com/bai-viet' },
      { '@type': 'ListItem', position: 3, name: 'Demo', item: 'https://www.traicainghien.com/bai-viet/demo' },
    ],
  });
});

test('SEO helper creates Organization and WebSite structured data', () => {
  const schema = createSiteJsonLd();
  assert.equal(schema.organization['@type'], 'Organization');
  assert.equal(schema.organization.url, SITE_URL);
  assert.equal(schema.website['@type'], 'WebSite');
  assert.equal(schema.website.url, SITE_URL);
});

test('SEO metadata and page schemas declare the shared base and breadcrumbs', () => {
  const layout = fs.readFileSync('src/app/layout.tsx', 'utf8');
  const article = fs.readFileSync('src/app/bai-viet/[slug]/page.tsx', 'utf8');
  const course = fs.readFileSync('src/app/khoa-hoc/[slug]/page.tsx', 'utf8');
  assert.match(layout, /metadataBase/);
  assert.match(layout, /openGraph/);
  assert.match(article, /createBreadcrumbJsonLd/);
  assert.match(course, /createBreadcrumbJsonLd/);
});

test('SEO audit command exists and passes the current article graph', () => {
  const packageJson = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  assert.equal(packageJson.scripts['seo:audit'], 'node scripts/audit_seo.js');
  const output = execFileSync(process.execPath, ['scripts/audit_seo.js'], { encoding: 'utf8' });
  assert.match(output, /SEO_AUDIT_OK/);
  assert.match(output, /warnings=0/);
});
