import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const sitemap = fs.readFileSync('src/app/sitemap.ts', 'utf8');

test('sitemap includes public learning hubs and stable article dates', () => {
  assert.match(sitemap, /\/sach/);
  assert.match(sitemap, /\/khoa-hoc/);
  assert.match(sitemap, /getAllCourses/);
  assert.match(sitemap, /parseArticleDate\(article\.date\)/);
  assert.doesNotMatch(sitemap, /lastModified:\s*new Date\(\)/);
});
