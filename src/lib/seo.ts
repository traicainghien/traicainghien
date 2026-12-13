export const SITE_URL = "https://traicainghien.com";

export function articleDateIso(value: string): string {
  const local = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(value);
  if (local) {
    const [, day, month, year] = local;
    const date = new Date(Date.UTC(Number(year), Number(month) - 1, Number(day)));
    if (date.getUTCFullYear() === Number(year) && date.getUTCMonth() + 1 === Number(month) && date.getUTCDate() === Number(day)) {
      return `${year}-${month}-${day}T00:00:00+07:00`;
    }
  }
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toISOString();
}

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
