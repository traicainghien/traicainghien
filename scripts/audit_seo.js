import { articles } from '../src/data/articles.ts';

const knownSlugs = new Set(articles.map((article) => article.slug));
const errors = [];
const warnings = [];
const linkPattern = /\]\((\/bai-viet\/[^)\s#?]+)[^)]*\)/g;

for (const article of articles) {
  const links = [...article.content.matchAll(linkPattern)].map((match) => match[1]);
  const uniqueLinks = new Set(links);

  if (links.length < 2) {
    warnings.push(`${article.slug}: only ${links.length} contextual internal link(s)`);
  }

  for (const link of uniqueLinks) {
    const targetSlug = link.replace('/bai-viet/', '');
    if (!knownSlugs.has(targetSlug)) errors.push(`${article.slug}: broken internal link ${link}`);
    if (targetSlug === article.slug) errors.push(`${article.slug}: self-link ${link}`);
  }
}

if (errors.length > 0) {
  console.error('SEO_AUDIT_FAILED');
  for (const error of errors) console.error(`ERROR ${error}`);
  process.exitCode = 1;
} else {
  console.log(`SEO_AUDIT_OK articles=${articles.length} warnings=${warnings.length}`);
  for (const warning of warnings) console.log(`WARN ${warning}`);
}
