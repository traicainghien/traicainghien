"use client";

import Script from "next/script";
import { Analytics } from "@vercel/analytics/react";
import { SpeedInsights } from "@vercel/speed-insights/next";
import { useState } from "react";
import ConsentBanner, { type AnalyticsConsent, ANALYTICS_CONSENT_KEY } from "./ConsentBanner";

interface AnalyticsProviderProps {
  children: React.ReactNode;
  nonce?: string;
}

function currentConsent(): AnalyticsConsent | null {
  if (typeof window === "undefined") return null;
  const value = window.localStorage.getItem(ANALYTICS_CONSENT_KEY);
  return value === "granted" || value === "denied" ? value : null;
}

export default function AnalyticsProvider({ children, nonce }: AnalyticsProviderProps) {
  const [consent, setConsent] = useState<AnalyticsConsent | null>(currentConsent);
  const gaId = process.env.NEXT_PUBLIC_GA_MEASUREMENT_ID;
  const clarityId = process.env.NEXT_PUBLIC_CLARITY_PROJECT_ID;
  const granted = consent === "granted";

  return (
    <>
      <Analytics />
      <SpeedInsights />
      {granted && gaId ? (
        <>
          <Script nonce={nonce} src={`https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(gaId)}`} strategy="afterInteractive" />
          <Script nonce={nonce} id="tcn-ga-init" strategy="afterInteractive">
            {`window.dataLayer = window.dataLayer || []; function gtag(){window.dataLayer.push(arguments);} gtag('js', new Date()); gtag('config', '${gaId}', { anonymize_ip: true });`}
          </Script>
        </>
      ) : null}
      {granted && clarityId ? (
        <Script nonce={nonce} id="tcn-clarity-init" strategy="afterInteractive">
          {`(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script","${clarityId}");`}
        </Script>
      ) : null}
      <ConsentBanner onChange={setConsent} />
      {children}
    </>
  );
}
