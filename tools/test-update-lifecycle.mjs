import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { constants } from 'node:fs';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { parse } from 'parse5';
import { attr, elements, text } from './seo-html.mjs';

const slug = '2099-01-01-crawler-fixture';
const title = 'A & B: a "</script>" typography study';
const summary = 'A temporary record with an ampersand (&), angle brackets (< >), and a curly apostrophe (’).';
const base = 'https://fixture.example.test/record/r&d/';
const route = `updates/${slug}/`;
const tiedSlug = slug + '-second';
await mkdir('.astro', { recursive: true });
const fixture = await mkdtemp('.astro/update-lifecycle-');

function build() {
  try {
    execFileSync('npm', ['run', 'build'], {
      cwd: fixture,
      env: { ...process.env, SITE_URL: new URL(base).origin, SITE_BASE: new URL(base).pathname, ASTRO_TELEMETRY_DISABLED: '1' },
      stdio: ['ignore', 'pipe', 'pipe'],
      maxBuffer: 8 * 1024 * 1024,
    });
  } catch (error) {
    process.stderr.write(error.stdout ?? '');
    process.stderr.write(error.stderr ?? '');
    throw error;
  }
}

try {
  // Give Astro its own content, output, and cache. Packages resolve from the parent site.
  await mkdir(join(fixture, 'node_modules'));
  for (const item of ['src', 'public', 'package.json', 'astro.config.mjs', 'tsconfig.json']) {
    await cp(item, join(fixture, item), { recursive: true, mode: constants.COPYFILE_FICLONE });
  }
  await mkdir(join(fixture, 'tools'));
  await cp('tools/check_update_covers.mjs', join(fixture, 'tools/check_update_covers.mjs'));
  const source = join(fixture, 'src/content/updates', slug + '.md');
  const tiedSource = join(fixture, 'src/content/updates', tiedSlug + '.md');
  // Create the later slug first to catch accidental filesystem/insertion ordering.
  await writeFile(tiedSource, [
    '---', 'title: Same-time record', 'summary: The second record in a date tie.',
    'date: 2099-01-01T00:05:00+01:00', '---', '', 'Temporary second record.', '',
  ].join('\n'), { flag: 'wx' });
  await writeFile(source, [
    '---', `title: ${JSON.stringify(title)}`, `summary: ${JSON.stringify(summary)}`,
    'date: 2099-01-01T00:05:00+01:00', '---', '', 'A local fixture. [World](/world/).', '',
  ].join('\n'), { flag: 'wx' });

  build();
  const built = (file) => readFile(join(fixture, 'dist', file), 'utf8');
  const canonical = new URL(route, base).href;
  const document = parse(await built(route + 'index.html'));
  const scripts = elements(document, 'script').filter((element) => attr(element, 'type') === 'application/ld+json');
  assert.equal(scripts.length, 1);
  const article = JSON.parse(text(scripts[0]))['@graph'].find((node) => node['@type'] === 'BlogPosting');
  assert.equal(article.headline, title);
  assert.equal(article.description, summary);
  assert.equal(article.url, canonical);
  assert.equal(article.image, new URL('og.jpg', base).href);
  const pager = elements(document, 'nav').find((nav) => attr(nav, 'aria-label') === 'Other updates');
  assert.deepEqual(elements(pager, 'a').map((a) => text(a)), ['Earlier: Same-time record']);
  assert.equal(article.datePublished, '2098-12-31T23:05:00.000Z');
  assert.ok(elements(document, 'a').some((a) => text(a) === 'World' && attr(a, 'href') === new URL('world/', base).pathname));
  for (const file of ['index.html', 'updates/index.html', 'sitemap.xml', 'updates/feed.xml']) {
    assert.ok((await built(file)).includes(slug), `${file}: new record is missing`);
  }
  // Parse feed output independently of Astro's serializer, including XML-sensitive text.
  execFileSync('python3', ['-c', [
    'import json, sys, xml.etree.ElementTree as ET',
    'channel = ET.parse(sys.argv[1]).find("channel")',
    'self_link = channel.find("{http://www.w3.org/2005/Atom}link")',
    'assert self_link.attrib == {"href": sys.argv[4], "rel": "self", "type": "application/rss+xml"}',
    'items = channel.findall("item")',
    'item = items[0]',
    'assert items[1].findtext("link") == sys.argv[3]',
    'assert [item.findtext(k) for k in ("link", "title", "description")] == json.loads(sys.argv[2])',
  ].join('\n'), join(fixture, 'dist/updates/feed.xml'), JSON.stringify([canonical, title, summary]), new URL(`updates/${tiedSlug}/`, base).href, new URL('updates/feed.xml', base).href]);

  await Promise.all([rm(source), rm(tiedSource)]);
  build();
  await assert.rejects(built(route + 'index.html'), { code: 'ENOENT' });
  await assert.rejects(built(`updates/${tiedSlug}/index.html`), { code: 'ENOENT' });
  for (const file of ['index.html', 'updates/index.html', 'sitemap.xml', 'updates/feed.xml']) {
    assert.ok(!(await built(file)).includes(slug), `${file}: removed record is still advertised`);
  }
  console.log('An added dated update reached its page, home, archive, sitemap and feed. Removing it cleared all five.');
} finally {
  await rm(fixture, { recursive: true, force: true });
}
