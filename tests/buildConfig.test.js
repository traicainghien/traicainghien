import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const read = (path) => fs.readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

test('article audit has an explicit optional visual-audit fallback', () => {
  const source = read('scripts/audit_all_articles.js');
  assert.match(source, /REQUIRE_VISUAL_AUDIT/);
  assert.match(source, /Visual similarity audit skipped/);
});

test('lint is non-interactive and uses the ESLint CLI', () => {
  const pkg = JSON.parse(read('package.json'));
  assert.equal(pkg.scripts.lint, 'eslint .');
  assert.match(pkg.scripts.build, /seo:audit/);
  assert.match(pkg.scripts.build, /next build --webpack/);
});

test('GitHub Actions validates the production quality gates', () => {
  const workflow = fs.readFileSync('.github/workflows/quality.yml', 'utf8');
  assert.match(workflow, /npm ci/);
  assert.match(workflow, /npm test/);
  assert.match(workflow, /npm run lint/);
  assert.match(workflow, /npx tsc --noEmit/);
  assert.match(workflow, /npm run build/);
});

test('security hardening is declared in Next and CI configuration', () => {
  const nextConfig = read('next.config.mjs');
  const proxy = read('src/proxy.ts');
  const workflow = fs.readFileSync('.github/workflows/quality.yml', 'utf8');

  assert.match(nextConfig, /async headers\(\)/);
  assert.match(nextConfig, /Strict-Transport-Security/);
  assert.match(proxy, /Content-Security-Policy/);
  assert.match(proxy, /nonce-/);
  assert.match(workflow, /REQUIRE_VISUAL_AUDIT:\s*['"]?1/);
  assert.match(workflow, /pillow/i);
});
