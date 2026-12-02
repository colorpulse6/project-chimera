import type { APIRoute } from 'astro';
import { escapeMarkup } from '../data/escape-markup';
import notice from '../assets/copyright.html?raw';
import { courtyardCard, siteName } from '../data/seo';
import { copyrightNoticeMeta, socialMeta } from '../data/page-meta';

function tag(attributes: Record<string, string>) {
  return `<meta ${Object.entries(attributes).map(([key, value]) => `${key}="${escapeMarkup(value)}"`).join(' ')}>`;
}

export const GET: APIRoute = ({ site }) => {
  const base = new URL(import.meta.env.BASE_URL, site);
  const canonical = new URL('copyright.html', base).href;
  const image = new URL(courtyardCard.path, base).href;
  const meta = socialMeta({
    ...copyrightNoticeMeta,
    type: 'website',
    canonical,
    image,
    imageAlt: courtyardCard.alt,
    imageWidth: courtyardCard.width,
    imageHeight: courtyardCard.height,
    siteName,
  });
  const head = [
    `<title>${escapeMarkup(copyrightNoticeMeta.title)}</title>`,
    tag({ name: 'description', content: copyrightNoticeMeta.description }),
    `<link rel="canonical" href="${escapeMarkup(canonical)}">`,
    `<link rel="alternate" type="application/rss+xml" title="${escapeMarkup(`${siteName} updates`)}" href="${escapeMarkup(new URL('updates/feed.xml', base).href)}">`,
    ...meta.map(tag),
  ].join('\n');
  const injectionPoint = '<!-- COPYRIGHT_NOTICE_META -->';
  if (!notice.includes(injectionPoint)) throw new Error('Copyright notice is missing its metadata injection point.');

  return new Response(notice.replace(injectionPoint, () => head), {
    headers: { 'content-type': 'text/html; charset=utf-8' },
  });
};
