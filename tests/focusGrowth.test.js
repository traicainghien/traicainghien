import test from 'node:test';
import assert from 'node:assert/strict';
import { articles } from '../src/data/articles.ts';
import { focusReadingPath } from '../src/data/focusReadingPath.ts';
import { articleDateIso } from '../src/lib/seo.ts';

test('focus reading path links to distinct published articles', () => {
  const slugs = new Set(articles.map(article => article.slug));
  assert.equal(new Set(focusReadingPath.map(item => item.slug)).size, focusReadingPath.length);
  for (const item of focusReadingPath) {
    assert.ok(slugs.has(item.slug), `Missing article: ${item.slug}`);
    assert.ok(item.summary.length > 40 && item.action.length > 30);
  }
});

test('article publication date uses machine-readable ISO format', () => {
  assert.equal(articleDateIso('03/12/2026'), '2026-12-03T00:00:00+07:00');
  assert.equal(articleDateIso('2026-11-19'), '2026-11-19T00:00:00.000Z');
});
