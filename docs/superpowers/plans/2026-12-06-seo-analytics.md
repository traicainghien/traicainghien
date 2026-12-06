# SEO & Analytics Upgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add privacy-aware Vercel Analytics, Speed Insights, GA4, Clarity consent gating, safe event tracking, and stronger SEO audits without exposing personal data or slowing the site.

**Architecture:** A single client-side analytics provider loads the Vercel integrations and conditionally loads GA4/Clarity. A typed event adapter owns the allowlist and redaction rules. SEO helpers and tests validate metadata, structured data, sitemap URLs, and internal links.

**Tech Stack:** Next.js 16 App Router, React 19, TypeScript, `@vercel/analytics`, `@vercel/speed-insights`, GA4 gtag, Microsoft Clarity, Node test runner.

**Spec:** `docs/superpowers/specs/2026-12-06-seo-analytics-design.md`

## Global Constraints

- Do not send email, IP, confession content, tokens, raw query strings, or user IDs to analytics.
- GA4 and Clarity must not load before explicit analytics consent.
- Missing public analytics IDs must disable only that integration and never fail build or requests.
- Do not modify n8n, VPS, publisher service, or unrelated dirty-worktree files.
- Preserve existing CSP nonce behavior and Core Web Vitals-sensitive loading.

## Review Focus

- Missing analytics IDs: provider renders safely and production build succeeds.
- Consent denied or withdrawn: GA4/Clarity are absent and no events are emitted to them.
- Event payload containing forbidden fields: adapter rejects or strips them before dispatch.
- Article slug/tag containing unexpected characters: SEO audit reports invalid links without executing arbitrary markup.
- Duplicate client navigation: page view/scroll events do not multiply due to repeated renders.

### Task 1: Analytics dependencies and provider boundary

**Files:**
- Modify: `package.json`
- Create: `src/components/analytics/AnalyticsProvider.tsx`
- Create: `src/components/analytics/ConsentBanner.tsx`
- Modify: `src/app/layout.tsx`
- Test: `tests/analytics.test.js`

**Interfaces:**
- `AnalyticsProvider({ children }: { children: React.ReactNode }): JSX.Element`
- Provider reads `NEXT_PUBLIC_GA_MEASUREMENT_ID` and `NEXT_PUBLIC_CLARITY_PROJECT_ID`.
- Consent storage key is `tcn_analytics_consent` with values `granted` or `denied`.

- [ ] Write tests for missing IDs, consent state, and provider configuration.
- [ ] Install `@vercel/analytics` and `@vercel/speed-insights`.
- [ ] Add provider once in the root layout with non-blocking client loading.
- [ ] Add a compact consent banner with accept/reject controls and a privacy-safe default.
- [ ] Run focused analytics tests and TypeScript.

### Task 2: Safe event adapter and core behavior events

**Files:**
- Create: `src/lib/analytics.ts`
- Modify: `src/components/analytics/AnalyticsProvider.tsx`
- Modify: article and course/quiz interaction components as needed
- Test: `tests/analytics.test.js`

**Interfaces:**
- `trackEvent(name: AnalyticsEventName, properties?: SafeAnalyticsProperties): void`
- `setAnalyticsConsent(value: 'granted' | 'denied'): void`
- Event names: `article_view`, `article_scroll_depth`, `article_related_click`, `cta_click`, `course_gate_open`, `course_otp_verified`, `quiz_start`, `quiz_complete`.

- [ ] Write failing tests asserting allowlisted keys and forbidden data rejection.
- [ ] Implement typed event definitions, bounded buckets, and consent-aware dispatch.
- [ ] Add article view/scroll/related-click and CTA events without sending raw content.
- [ ] Add course/quiz events with only slug allowlists, outcomes, and score buckets.
- [ ] Verify no event payload contains email, IP, confession content, token, raw query, or user ID.

### Task 3: SEO metadata and structured data hardening

**Files:**
- Modify: `src/app/layout.tsx`
- Modify: `src/app/bai-viet/[slug]/page.tsx`
- Modify: `src/app/khoa-hoc/[slug]/page.tsx`
- Modify: `src/app/sitemap.ts`
- Modify: `src/app/robots.ts`
- Create or modify: `src/lib/seo.ts`
- Test: `tests/seo.test.js`

- [ ] Add `metadataBase`, default Open Graph/Twitter metadata, and stable robots metadata.
- [ ] Add reusable absolute URL and breadcrumb helpers.
- [ ] Add BreadcrumbList JSON-LD to article and course pages while preserving Article JSON-LD.
- [ ] Ensure sitemap dates and URLs are deterministic and every generated slug is represented.
- [ ] Add tests for metadata base, canonical URLs, breadcrumb schema, and robots/sitemap output.

### Task 4: SEO and internal-link audit

**Files:**
- Create: `scripts/audit_seo.js`
- Modify: `package.json`
- Modify: `tests/seo.test.js`
- Optional docs: `docs/seo/analytics-dashboard.md`

- [ ] Write tests for invalid internal slugs, self-links, missing contextual links, and duplicate canonical URLs.
- [ ] Implement a read-only audit over `src/data/articles.ts` and route metadata.
- [ ] Require each article to have at least two valid contextual internal links or report a warning suitable for content review.
- [ ] Fail on broken internal article links, self-links, malformed absolute URLs, and duplicate slugs.
- [ ] Add `npm run seo:audit` and keep it separate from content/image audit until verified.

### Task 5: Verification and production configuration

**Files:**
- Modify: `.env.example` or project environment documentation only if present
- Create: `docs/seo/analytics-dashboard.md`

- [ ] Document required public IDs and consent behavior; never document secret values.
- [ ] Run `npm test`, `npx tsc --noEmit`, `npm run seo:audit`, `npm run lint`, and `npx next build --webpack`.
- [ ] Verify production response headers, sitemap, robots, canonical, and JSON-LD.
- [ ] Verify GA4/Clarity are absent before consent and present only after opt-in using a deployment preview.
- [ ] Commit only the feature files and docs; leave unrelated dirty-worktree files untouched.

