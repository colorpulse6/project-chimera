import type { APIRoute } from 'astro';
import { escapeMarkup } from '../../data/escape-markup';
import rss from '@astrojs/rss';
import { latestUpdates } from '../../data/updates';

export const GET: APIRoute = async ({ site }) => {
  const base = new URL(import.meta.env.BASE_URL, site);
  const archive = new URL('updates/', base);
  const feed = new URL('updates/feed.xml', base);
  const updates = await latestUpdates();
  return rss({
    title: 'Chimera updates',
    description: 'Dated entries from the public development record of Chimera.',
    site: archive,
    xmlns: { atom: 'http://www.w3.org/2005/Atom' },
    customData: `<language>en</language><atom:link href="${escapeMarkup(feed.href)}" rel="self" type="application/rss+xml" />`,
    items: updates.map(({ id, data }) => ({
      title: data.title,
      description: data.summary,
      pubDate: data.date,
      link: new URL(id + '/', archive).href,
    })),
  });
};
