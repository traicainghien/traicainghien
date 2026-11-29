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
    assert.doesNotMatch(source, /tcn-mod-secret-2026|tcn-secret-key-2026|traicainghien2026|9249970693:/, file);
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
