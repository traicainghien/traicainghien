import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const read = (path) => fs.readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

test('privileged routes do not contain credential fallbacks', () => {
  const files = [
    'src/app/api/confessions/route.ts',
    'src/app/api/confessions/[id]/moderate/route.ts',
    'src/app/api/tasks/route.ts',
    'src/app/api/courses/leads/route.ts',
  ];

  for (const file of files) {
    const source = read(file);
    assert.doesNotMatch(source, /(?:TELEGRAM_BOT_TOKEN|MODERATION_SECRET)\s*=\s*["'][^"']+["']/, file);
  }
});

test('task log reads and course lead exports require server-side authorization', () => {
  const tasks = read('src/app/api/tasks/route.ts');
  const leads = read('src/app/api/courses/leads/route.ts');

  assert.match(tasks, /requireSecret\(/);
  assert.match(tasks, /if \(!isAuthorizedRequest\(/);
  assert.match(leads, /requireSecret\(/);
  assert.doesNotMatch(leads, /searchParams\.get\(['"]secret['"]\)/);
});

test('internal schedule route requires server-side authorization', () => {
  const schedule = read('src/app/api/tasks/schedule/route.ts');
  assert.match(schedule, /requireSecret\(['"]MODERATION_SECRET['"]\)/);
  assert.match(schedule, /isAuthorizedRequest\(/);
});
