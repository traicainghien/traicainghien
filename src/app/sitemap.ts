import { MetadataRoute } from "next";
import { articles } from "@/data/articles";
import { getAllCourses } from "@/data/courses";
import { SITE_URL } from "@/lib/seo";

const SITE_LAST_MODIFIED = new Date("2026-11-29T00:00:00+07:00");

function parseArticleDate(value: string): Date {
  const slashDate = value.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
  if (slashDate) {
    const [, day, month, year] = slashDate;
    return new Date(`${year}-${month}-${day}T00:00:00+07:00`);
  }

  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? SITE_LAST_MODIFIED : parsed;
}

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = SITE_URL;

  // Core static pages
  const staticRoutes: MetadataRoute.Sitemap = [
    {
      url: baseUrl,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "daily",
      priority: 1.0,
    },
    {
      url: `${baseUrl}/bai-viet`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "daily",
      priority: 0.9,
    },
    {
      url: `${baseUrl}/sach`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "weekly",
      priority: 0.8,
    },
    {
      url: `${baseUrl}/khoa-hoc`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "weekly",
      priority: 0.8,
    },
    {
      url: `${baseUrl}/trac-nghiem`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "weekly",
      priority: 0.9,
    },
    {
      url: `${baseUrl}/gioi-thieu`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "monthly",
      priority: 0.7,
    },
    {
      url: `${baseUrl}/he-thong-cai-nghien`,
      lastModified: SITE_LAST_MODIFIED,
      changeFrequency: "monthly",
      priority: 0.7,
    },
  ];

  // Dynamic article routes (37 bài viết chuyên sâu)
  const articleRoutes: MetadataRoute.Sitemap = articles.map((article) => ({
    url: `${baseUrl}/bai-viet/${article.slug}`,
    lastModified: parseArticleDate(article.date),
    changeFrequency: "weekly",
    priority: 0.85,
  }));

  const courseRoutes: MetadataRoute.Sitemap = getAllCourses().map((course) => ({
    url: `${baseUrl}/khoa-hoc/${course.slug}`,
    lastModified: SITE_LAST_MODIFIED,
    changeFrequency: "weekly",
    priority: 0.8,
  }));

  return [...staticRoutes, ...articleRoutes, ...courseRoutes];
}
