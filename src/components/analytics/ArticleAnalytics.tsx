"use client";

import { useEffect, useRef } from "react";
import { trackEvent } from "@/lib/analytics";

interface ArticleAnalyticsProps {
  pillar: string;
  readTime: string;
}

function readTimeBucket(readTime: string): string {
  const minutes = Number(readTime.match(/\d+/)?.[0] || 0);
  if (minutes <= 5) return "0_5";
  if (minutes <= 10) return "6_10";
  return "10_plus";
}

export default function ArticleAnalytics({ pillar, readTime }: ArticleAnalyticsProps) {
  const sentDepths = useRef(new Set<number>());

  useEffect(() => {
    trackEvent("article_view", { content_type: "article", pillar, read_time_bucket: readTimeBucket(readTime) });

    const onScroll = () => {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      if (scrollable <= 0) return;
      const depth = Math.min(100, Math.floor((window.scrollY / scrollable) * 100));
      for (const threshold of [25, 50, 75, 90]) {
        if (depth >= threshold && !sentDepths.current.has(threshold)) {
          sentDepths.current.add(threshold);
          trackEvent("article_scroll_depth", { content_type: "article", depth_bucket: threshold });
        }
      }
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [pillar, readTime]);

  return null;
}
