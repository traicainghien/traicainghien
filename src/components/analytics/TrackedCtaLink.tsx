"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { trackEvent } from "@/lib/analytics";

interface Props {
  href: string;
  name: string;
  placement: string;
  className?: string;
  children: ReactNode;
}

export default function TrackedCtaLink({ href, name, placement, className, children }: Props) {
  return (
    <Link href={href} className={className} onClick={() => trackEvent("cta_click", {
      cta_name: name,
      placement,
      destination_type: href.startsWith("/trac-nghiem") ? "quiz" : "internal",
    })}>
      {children}
    </Link>
  );
}
