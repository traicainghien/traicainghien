export const SITE_URL = "https://www.traicainghien.com";

export function absoluteUrl(path: string): string {
  if (/^https?:\/\//i.test(path)) return path;
  return `${SITE_URL}${path.startsWith("/") ? path : `/${path}`}`;
}

export function createSiteJsonLd() {
  return {
    organization: {
      "@context": "https://schema.org",
      "@type": "Organization",
      name: "Trại Cai Nghiện",
      url: SITE_URL,
      logo: absoluteUrl("/images/logo-totem.webp"),
      slogan: "Làm chủ sự tập trung, sống có chủ đích.",
    },
    website: {
      "@context": "https://schema.org",
      "@type": "WebSite",
      name: "Trại Cai Nghiện",
      url: SITE_URL,
    },
  };
}

export function createBreadcrumbJsonLd(items: Array<{ name: string; path: string }>) {
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: items.map((item, index) => ({
      "@type": "ListItem",
      position: index + 1,
      name: item.name,
      item: absoluteUrl(item.path),
    })),
  };
}
