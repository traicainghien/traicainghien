import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { articles } from '../src/data/articles.ts';

const currentFile = fileURLToPath(import.meta.url);
const projectRoot = path.dirname(path.dirname(currentFile));
const articlesFile = path.join(projectRoot, 'src', 'data', 'articles.ts');
const source = fs.readFileSync(articlesFile, 'utf8');
const linkPattern = /\]\((\/bai-viet\/[^)\s#?]+)[^)]*\)/g;
const contentPattern = /("content":\s*")((?:\\.|[^"\\])*)(")/g;

function linksFor(article) {
  const existing = [...article.content.matchAll(linkPattern)].map((match) => match[1].replace('/bai-viet/', ''));
  const candidates = articles
    .filter((candidate) => candidate.slug !== article.slug && !existing.includes(candidate.slug))
    .map((candidate, index) => ({
      candidate,
      index,
      score:
        (candidate.pillarTag === article.pillarTag ? 4 : 0) +
        (candidate.categories?.some((category) => article.categories?.includes(category)) ? 2 : 0) +
        (candidate.tags.some((tag) => article.tags.includes(tag)) ? 1 : 0),
    }))
    .sort((left, right) => right.score - left.score || left.index - right.index);

  return candidates.slice(0, 2).map(({ candidate }) => candidate);
}

let updated = 0;
const nextSource = source.replace(contentPattern, (full, prefix, encodedContent, suffix) => {
  const content = JSON.parse(`"${encodedContent}"`);
  const article = articles.find((candidate) => candidate.content === content);
  if (!article || [...content.matchAll(linkPattern)].length >= 2) return full;

  const targets = linksFor(article);
  if (targets.length < 2) return full;

  const block = [
    '',
    '### Đọc tiếp để đi sâu hơn',
    '',
    'Nếu chủ đề này đang chạm đúng điều bạn trải qua, bố con mình có thể đi tiếp qua hai bài viết liên quan:',
    ...targets.map((target) => `- [${target.title}](/bai-viet/${target.slug})`),
  ].join('\n');

  updated += 1;
  return `${prefix}${JSON.stringify(content + block).slice(1, -1)}${suffix}`;
});

if (updated === 0) {
  console.log('INTERNAL_LINKS_OK updated=0');
} else {
  fs.writeFileSync(articlesFile, nextSource);
  console.log(`INTERNAL_LINKS_UPDATED articles=${updated}`);
}
