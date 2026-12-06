import { track as vercelTrack } from "@vercel/analytics";

export const ANALYTICS_CONSENT_KEY = "tcn_analytics_consent";

export const ANALYTICS_EVENT_NAMES = [
  "article_view",
  "article_scroll_depth",
  "article_related_click",
  "cta_click",
  "course_gate_open",
  "course_otp_verified",
  "quiz_start",
  "quiz_complete",
] as const;

export type AnalyticsEventName = (typeof ANALYTICS_EVENT_NAMES)[number];
export type SafeAnalyticsProperties = Record<string, string | number | boolean>;

export interface AnalyticsConfigInput {
  gaId?: string;
  clarityId?: string;
}

export function getAnalyticsConfig(input: AnalyticsConfigInput = {
  gaId: process.env.NEXT_PUBLIC_GA_MEASUREMENT_ID,
  clarityId: process.env.NEXT_PUBLIC_CLARITY_PROJECT_ID,
}): AnalyticsConfigInput {
  const gaId = input.gaId?.trim();
  const clarityId = input.clarityId?.trim();

  return {
    gaId: gaId && /^G-[A-Z0-9]+$/i.test(gaId) ? gaId : undefined,
    clarityId: clarityId && /^[A-Za-z0-9_-]+$/.test(clarityId) ? clarityId : undefined,
  };
}

const EVENT_FIELDS: Record<AnalyticsEventName, readonly string[]> = {
  article_view: ["content_type", "pillar", "read_time_bucket"],
  article_scroll_depth: ["content_type", "depth_bucket"],
  article_related_click: ["source_pillar", "target_pillar"],
  cta_click: ["cta_name", "placement", "destination_type"],
  course_gate_open: ["course_slug"],
  course_otp_verified: ["course_slug", "outcome"],
  quiz_start: ["outcome"],
  quiz_complete: ["outcome", "score_bucket"],
};

const FORBIDDEN_KEYS = /^(content|email|ip|token|password|secret|confession|query|user.?id)$/i;

export function sanitizeAnalyticsEvent(
  name: string,
  properties: SafeAnalyticsProperties = {},
): { name: AnalyticsEventName; params: SafeAnalyticsProperties } | null {
  if (!ANALYTICS_EVENT_NAMES.includes(name as AnalyticsEventName)) return null;

  const eventName = name as AnalyticsEventName;
  const params: SafeAnalyticsProperties = {};
  for (const [key, value] of Object.entries(properties)) {
    if (FORBIDDEN_KEYS.test(key) || !EVENT_FIELDS[eventName].includes(key)) continue;
    if (typeof value === "string" && (value.length === 0 || value.length > 120)) return null;
    if (typeof value !== "string" && typeof value !== "number" && typeof value !== "boolean") return null;
    params[key] = value;
  }

  return { name: eventName, params };
}

function hasGrantedConsent(): boolean {
  return typeof window !== "undefined" && window.localStorage.getItem(ANALYTICS_CONSENT_KEY) === "granted";
}

export function trackEvent(name: string, properties: SafeAnalyticsProperties = {}): void {
  const event = sanitizeAnalyticsEvent(name, properties);
  if (!event || !hasGrantedConsent()) return;

  vercelTrack(event.name, event.params);
  window.gtag?.("event", event.name, event.params);
  window.clarity?.("event", event.name);
}

declare global {
  interface Window {
    gtag?: (command: string, name: string, parameters?: SafeAnalyticsProperties) => void;
    clarity?: (command: string, name: string) => void;
  }
}
