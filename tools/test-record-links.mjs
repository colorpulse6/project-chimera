import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { parse } from 'parse5';
import { attr, elements, files, text } from './seo-html.mjs';

const dist = process.argv[2] ?? 'dist';
const prefix = (process.env.SITE_BASE ?? '').replace(/^\/+|\/+$/g, '');
const home = new URL(prefix ? `/${prefix}/` : '/', process.env.SITE_URL ?? 'https://projectchimera.dev');
const pages = new Map();
const archivePath = new URL('updates/', home).pathname;
const updatePagers = new Map();
let updateOrder = [];

for (const file of files(dist).filter((file) => file.endsWith('.html'))) {
  const route = relative(dist, file).split(sep).join('/').replace(/(^|\/)index\.html$/, '$1');
  const document = parse(readFileSync(file, 'utf8'));
  const path = new URL(route, home).pathname;
  if (path === archivePath) {
    updateOrder = elements(document, 'h2').flatMap((h2) => elements(h2, 'a'))
      .map((link) => ({ href: attr(link, 'href'), title: text(link) }));
  } else if (path.startsWith(archivePath)) {
    const pager = elements(document, 'nav').find((nav) => attr(nav, 'aria-label') === 'Other updates');
    assert.ok(pager, `${path}: missing archive navigation`);
    updatePagers.set(path, elements(pager, 'a').map((link) => ({ href: attr(link, 'href'), title: text(link) })));
  }
  const ids = new Set();
  function collectIds(node) {
    const id = node.attrs && attr(node, 'id');
    if (id) ids.add(id);
    (node.childNodes ?? []).forEach(collectIds);
  }
  collectIds(document);
  pages.set(path, {
    document, ids, links: elements(document, 'a'), destinations: new Set(),
  });
}

const rightsPath = new URL('copyright.html', home).pathname;
assert.ok(pages.has(rightsPath), 'Missing standalone rights notice');

function documentOrder(node) {
  return [node, ...(node.childNodes ?? []).flatMap(documentOrder)];
}

function isFocusableLink(node) {
  return node.tagName === 'a' && attr(node, 'href') && attr(node, 'tabindex') !== '-1';
}

for (const [path, page] of pages) {
  // The rights notice is a separate, standalone document rather than a shared Astro page.
  if (path === rightsPath) continue;

  const ordered = documentOrder(page.document);
  const firstLink = ordered.find(isFocusableLink);
  const navigation = elements(page.document, 'nav').find((nav) => attr(nav, 'aria-label') === 'Site');
  assert.ok(firstLink, `${path}: missing a focusable skip link`);
  assert.equal(attr(firstLink, 'href'), '#record-content', `${path}: first focusable link must skip to content`);
  assert.equal(text(firstLink).trim(), 'Skip to content', `${path}: skip link text changed`);
  assert.ok(navigation, `${path}: missing primary navigation`);
  assert.ok(ordered.indexOf(firstLink) < ordered.indexOf(navigation), `${path}: skip link must precede primary navigation`);

  const mains = elements(page.document, 'main').filter((main) => attr(main, 'id') === 'record-content');
  assert.equal(mains.length, 1, `${path}: expected one main#record-content`);
  assert.equal(attr(mains[0], 'tabindex'), '-1', `${path}: content target must accept focus`);

  const brands = elements(page.document, 'a').filter((link) => attr(link, 'class')?.split(/\s+/).includes('brand'));
  assert.equal(brands.length, 1, `${path}: expected one primary brand link`);
  const brand = brands[0];
  assert.equal(new URL(attr(brand, 'href'), new URL(path, home)).pathname, home.pathname, `${path}: brand has wrong home URL`);
  assert.equal(attr(brand, 'aria-current'), path === home.pathname ? 'page' : undefined, `${path}: wrong brand current state`);

  for (const link of elements(navigation, 'a')) {
    const target = new URL(attr(link, 'href'), new URL(path, home)).pathname;
    assert.ok(target.startsWith(home.pathname), `${path}: primary navigation escapes its deployment base`);
    const expectedCurrent = path === target ? 'page' : path.startsWith(target) ? 'location' : undefined;
    assert.equal(attr(link, 'aria-current'), expectedCurrent, `${path}: wrong current state for ${attr(link, 'href')}`);
  }
}

assert.equal(updateOrder.length, updatePagers.size, 'Archive and dated article counts differ');
for (const [i, entry] of updateOrder.entries()) {
  const earlier = updateOrder[i + 1];
  const later = updateOrder[i - 1];
  const expected = [];
  if (earlier) expected.push({ href: earlier.href, title: 'Earlier: ' + earlier.title });
  if (later) expected.push({ href: later.href, title: 'Later: ' + later.title });
  assert.deepEqual(updatePagers.get(entry.href), expected, `${entry.href}: earlier/later links diverge from archive order`);
}

const broken = [];
let checked = 0;
for (const [path, page] of pages) {
  for (const link of page.links) {
    const href = attr(link, 'href');
    if (!href) continue;
    const url = new URL(href, new URL(path, home));
    if (url.origin !== home.origin) continue;
    // The shared footer deliberately sends readers beyond the painting to the 404.
    if (attr(link, 'class') === 'beyond-link' && url.href === new URL('past-the-chapel/', home).href) continue;
    checked++;

    const target = pages.get(url.pathname);
    if (target) {
      page.destinations.add(url.pathname);
      if (url.hash && !target.ids.has(decodeURIComponent(url.hash.slice(1)))) broken.push(`${path} → ${href}`);
    } else {
      const file = join(dist, decodeURIComponent(url.pathname.slice(home.pathname.length)));
      if (!url.pathname.startsWith(home.pathname) || !statSync(file, { throwIfNoEntry: false })?.isFile()) {
        broken.push(`${path} → ${href}`);
      }
    }
  }
}
assert.deepEqual(broken, [], 'Broken internal links or fragments');

const reached = new Set([home.pathname]);
for (const path of reached) {
  for (const destination of pages.get(path).destinations) reached.add(destination);
}
const unlinked = [...pages.keys()].filter((path) => !reached.has(path) &&
  !['echo/', '404.html'].some((route) => path === new URL(route, home).pathname));
assert.deepEqual(unlinked, [], 'Pages without a crawlable link from home');
console.log(`Verified ${checked} internal links and fragments across ${pages.size} HTML files.`);
