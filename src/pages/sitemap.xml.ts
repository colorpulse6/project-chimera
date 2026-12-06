import type { APIRoute } from 'astro';
import { escapeMarkup } from '../data/escape-markup';
import { getCollection } from 'astro:content';
import { getImage } from 'astro:assets';
import type { ImageMetadata } from 'astro';
import { recordPages } from '../data/record-pages';
import { kai, townsfolk } from '../data/characters';
import { places } from '../data/places';

type SitemapEntry = {
  path: string;
  image?: string;
};

export const GET: APIRoute = async ({ site }) => {
  const base = new URL(import.meta.env.BASE_URL, site);
  const updates = await getCollection('updates');
  const imageUrl = async (source: ImageMetadata, width: number) => {
    const image = await getImage({ src: source, width: Math.min(width, source.width) });
    return new URL(image.src, site).href;
  };
  const personEntries = await Promise.all([kai, ...townsfolk].map(async (person) => ({
    path: `characters/${person.slug}/`,
    image: await imageUrl(person.drawing, 600),
  })));
  const placeEntries = await Promise.all(places.map(async (place) => ({
    path: `world/${place.slug}/`,
    image: await imageUrl(place.image, 1600),
  })));
  const updateEntries = await Promise.all(updates.map(async (entry) => ({
    path: `updates/${entry.id}/`,
    image: entry.data.cover ? await imageUrl(entry.data.cover, 1600) : undefined,
  })));
  const entries: SitemapEntry[] = [
    ...recordPages.map((page) => ({ path: page.path })),
    { path: 'copyright.html' },
    ...personEntries,
    ...placeEntries,
    ...updateEntries.sort((a, b) => a.path.localeCompare(b.path)),
  ];

  const urls = entries.map(({ path, image }) => {
    const location = escapeMarkup(new URL(path, base).href);
    const imageEntry = image ? `\n    <image:image><image:loc>${escapeMarkup(image)}</image:loc></image:image>` : '';
    return `  <url><loc>${location}</loc>${imageEntry}\n  </url>`;
  });
  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
${urls.join('\n')}
</urlset>
`;
  return new Response(body, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
