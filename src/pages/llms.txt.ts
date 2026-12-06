import type { APIRoute } from 'astro';
import { recordPages } from '../data/record-pages';

export const GET: APIRoute = ({ site }) => {
  const base = new URL(import.meta.env.BASE_URL, site);
  const pageList = recordPages
    .map(({ name, path, description }) => `- [${name}](${new URL(path, base)}): ${description}`)
    .join('\n');

  const body = `# Chimera

> Chimera is a painted role-playing game. This is its public development record.

The download page describes what players can try in the public demo. Dated updates also cover internal builds, art studies, and decisions. The roadmap explains which parts are playable, in development, or still planned.

## Public record

${pageList}

## Reference

- [Sitemap](${new URL('sitemap.xml', base)}): All public record pages and dated updates.
- [Updates feed](${new URL('updates/feed.xml', base)}): Dated summaries with links to the full records.
- [Copyright and licensing](${new URL('copyright.html', base)}): Reuse terms for the record and its assets.
`;

  return new Response(body, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
