import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const read = (path) => fs.readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

test('course access uses a signed HttpOnly session instead of localStorage auth', () => {
  const verifyRoute = read('src/app/api/courses/auth/otp-verify/route.ts');
  const coursePage = read('src/app/khoa-hoc/[slug]/page.tsx');
  const courseView = read('src/components/courses/CourseView.tsx');
  const gatekeeper = read('src/components/courses/CourseGatekeeperModal.tsx');

  assert.match(verifyRoute, /createSignedToken\(/);
  assert.match(verifyRoute, /httpOnly:\s*true/);
  assert.match(coursePage, /verifySignedToken(?:<[^>]+>)?\(/);
  assert.match(courseView, /const handleVerified[\s\S]*?router\.refresh\(\)/);
  assert.doesNotMatch(courseView, /localStorage\.getItem\(`tcn_course_auth_/);
  assert.doesNotMatch(gatekeeper, /localStorage\.setItem\(`tcn_course_auth_/);
});
