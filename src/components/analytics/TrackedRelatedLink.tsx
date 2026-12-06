"use client";

import Link from "next/link";
import { trackEvent } from "@/lib/analytics";

interface TrackedRelatedLinkProps {
  href: string;
  sourcePillar: string;
  targetPillar: string;
  className?: string;
  children: React.ReactNode;
}

export default function TrackedRelatedLink({
  href,
  sourcePillar,
  targetPillar,
  className,
  children,
}: TrackedRelatedLinkProps) {
  return (
    <Link
      href={href}
      className={className}
      onClick={() => trackEvent("article_related_click", {
        source_pillar: sourcePillar,
        target_pillar: targetPillar,
      })}
    >
      {children}
    </Link>
  );
}
