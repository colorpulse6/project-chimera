import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { parseArgs } from 'node:util';
import { preview } from 'astro';
import { parse } from 'parse5';
import { chromium } from 'playwright';
import { attr, elements, files, text } from './seo-html.mjs';

const { values, positionals } = parseArgs({
  options: { route: { type: 'string', multiple: true }, all: { type: 'boolean' }, reflow: { type: 'boolean' }, 'out-dir': { type: 'string' } },
  allowPositionals: true,
});
assert.ok(!(values.all && values.route?.length), 'Choose --all or --route');
assert.ok(positionals.length <= 1 && !(positionals.length && values['out-dir']), 'Supply one output directory');
const dist = values['out-dir'] ?? positionals[0] ?? 'dist';
const prefix = (process.env.SITE_BASE ?? '').replace(/^\/+|\/+$/g, '');
const home = new URL(prefix ? `/${prefix}/` : '/', process.env.SITE_URL ?? 'https://projectchimera.dev');

function snapshot(html) {
  const doc = parse(html);
  const [head] = elements(doc, 'head');
  return {
    title: text(elements(head, 'title')[0]),
    canonical: attr(elements(head, 'link').find((link) => attr(link, 'rel') === 'canonical'), 'href'),
    meta: elements(head, 'meta').flatMap((node) => {
      const name = attr(node, 'name') ?? attr(node, 'property') ?? '';
      return /^(og:|twitter:|article:|description$|robots$)/.test(name) ? [[name, attr(node, 'content')]] : [];
    }).sort(([a], [b]) => a.localeCompare(b)),
    graph: elements(head, 'script').filter((s) => attr(s, 'type') === 'application/ld+json')
      .map((s) => JSON.parse(text(s))),
    heading: text(elements(doc, 'h1')[0]).trim(),
  };
}

const built = new Map();
for (const file of files(dist).filter((file) => file.endsWith(sep + 'index.html'))) {
  const path = relative(dist, file).split(sep).join('/').slice(0, -'index.html'.length);
  built.set(path, snapshot(readFileSync(file, 'utf8')));
}

function firstBuiltRoute(pattern) {
  return [...built.keys()].find((route) => pattern.test(route));
}

function defaultRoutes() {
  return [
    'world/',
    'characters/',
    firstBuiltRoute(/^world\/[^/]+\/$/),
    firstBuiltRoute(/^characters\/[^/]+\/$/),
  ].filter((route) => built.has(route));
}

async function assertPage(page, route) {
  const expected = built.get(route);
  assert.ok(expected, `Missing generated record: /${route}`);
  assert.equal(expected.canonical, new URL(route, home).href);
  assert.deepEqual(snapshot(await page.content()), expected, `/${route}: browser page differs from the build`);
}

async function skipNavigation(page) {
  await page.keyboard.press('Tab');
  const skip = page.getByRole('link', { name: 'Skip to content', exact: true });
  assert.ok(await skip.evaluate((link) => {
    const box = link.getBoundingClientRect();
    const top = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
    return document.activeElement === link && top?.closest('a') === link;
  }), 'The first Tab must reveal the skip link above the site navigation');
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => document.activeElement === document.querySelector('main'));
  await page.keyboard.press('Tab');
  assert.ok(await page.evaluate(() => document.querySelector('main').contains(document.activeElement)),
    'After skipping the header, the next Tab should reach a link in the record');
}

async function marker(page) {
  return page.evaluate(() => {
    window.__seoLoadedPath = location.pathname;
    document.addEventListener('astro:page-load', () => { window.__seoLoadedPath = location.pathname; });
    return (window.__seoNavigationMarker = crypto.randomUUID());
  });
}

async function arrived(page, pathname, navigationMarker) {
  await page.waitForFunction(({ path, id }) =>
    location.pathname === path && window.__seoLoadedPath === path && window.__seoNavigationMarker === id, { path: pathname, id: navigationMarker });
}

async function waitForEnhancement(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(requestAnimationFrame);
    await new Promise(requestAnimationFrame);
  });
}

async function closeRecord(page, trigger) {
  const dialog = page.getByRole('dialog');
  await page.keyboard.press('Escape');
  await dialog.waitFor({ state: 'hidden' });
  await page.waitForFunction(() => !document.documentElement.classList.contains('record-open'));
  if (trigger) {
    assert.ok(await trigger.evaluate((node) => document.activeElement === node), 'Dialog should restore focus to its trigger');
  }
}

async function assertReflow(page, route, widths) {
  const original = page.viewportSize();
  for (const width of widths) {
    await page.setViewportSize({ width, height: 844 });
    await waitForEnhancement(page);
    const metrics = await page.locator('h1').evaluate((heading) => {
      const box = heading.getBoundingClientRect();
      const root = document.documentElement;
      return { left: box.left, right: box.left + Math.max(box.width, heading.scrollWidth),
        pageWidth: root.scrollWidth, viewport: root.clientWidth };
    });
    assert.ok(metrics.left >= -1 && metrics.right <= metrics.viewport + 1,
      `/${route}: heading exceeds the ${width}px viewport`);
    assert.ok(metrics.pageWidth <= metrics.viewport + 1,
      `/${route}: page is ${metrics.pageWidth}px wide at ${width}px`);
  }
  await page.setViewportSize(original);
}

let server;
let browser;
try {
  server = await preview({ root: process.cwd(), outDir: dist, server: { host: '127.0.0.1', port: 0 } });
  // Astro 5 reports the requested port (0); its Node listener has the bound port.
  const local = new URL(home.pathname, `http://127.0.0.1:${server.server.address().port}`);
  for (const [route, mime] of [
    ['robots.txt', /^text\/plain/], ['llms.txt', /^text\/plain/],
    ['sitemap.xml', /^(text|application)\/xml/], ['updates/feed.xml', /^(text\/xml|application\/(rss\+xml|xml))/],
    ['copyright.html', /^text\/html/],
  ]) {
    const response = await fetch(new URL(route, local));
    assert.equal(response.status, 200, `${route}: expected HTTP 200`);
    assert.match(response.headers.get('content-type') ?? '', mime, `${route}: content type`);
    assert.equal(await response.text(), readFileSync(join(dist, route), 'utf8'), `${route}: response differs from the build`);
  }
  const missing = await fetch(new URL('past-the-chapel/', local));
  assert.equal(missing.status, 404, 'The missing-page route should return HTTP 404');
  assert.ok(snapshot(await missing.text()).meta.some(([key, value]) => key === 'robots' && value === 'noindex'));
  browser = await chromium.launch({ channel: process.env.SEO_BROWSER_CHANNEL || 'chrome', headless: true });
  async function newPage(javaScriptEnabled) {
    const context = await browser.newContext({ javaScriptEnabled, reducedMotion: 'reduce', serviceWorkers: 'block' });
    await context.route('**/*', (route) => new URL(route.request().url()).origin === local.origin
      ? route.continue() : route.abort());
    return context.newPage();
  }
  const page = await newPage(true);
  const goto = (tab, url) => tab.goto(url.href, { waitUntil: 'domcontentloaded' });

  if (values.reflow) {
    await goto(page, new URL('copyright.html', local));
    await assertReflow(page, 'copyright.html', [320, 390, 768]);
  }
  await goto(page, local);
  await assertPage(page, '');
  await skipNavigation(page);
  const id = await marker(page);
  const update = page.locator('a.update').first();
  const articleUrl = new URL(await update.getAttribute('href'), local);
  const article = articleUrl.pathname.slice(local.pathname.length);
  await update.click();
  await arrived(page, articleUrl.pathname, id);
  await assertPage(page, article);
  await page.locator('a.brand').click();
  await arrived(page, local.pathname, id);
  await assertPage(page, '');
  articleUrl.search = '?seo-check=1';
  await goto(page, articleUrl);
  await assertPage(page, article);

  const routes = values.all
    ? [...built.keys()].filter((route) => !built.get(route).meta.some(([name, value]) => name === 'robots' && /noindex/i.test(value)))
    : values.route?.map((r) => r.replace(/^\/+/, '')) ?? defaultRoutes();
  if (routes.length) {
    const plain = await newPage(false);
    await goto(plain, local);
    await skipNavigation(plain);
    for (const route of routes) {
      assert.ok(built.has(route), `Unknown record route: /${route}`);
      const target = new URL(route, local);
      const parent = route.match(/^(world|characters)\/[^/]+\/$/)?.[1];
      const isUpdate = route.startsWith('updates/') && route !== 'updates/';
      const source = parent ? new URL(parent + '/', local) : (!route || isUpdate ? new URL('updates/', local) : local);
      await page.bringToFront();
      await goto(page, source);
      let navId = await marker(page);
      const selector = parent ? 'main a[data-dialog]' : (isUpdate ? 'main h2 a' : 'header a, footer a');
      const links = page.locator(selector);
      const index = await links.evaluateAll((nodes, href) => nodes.findIndex((node) => node.href === href), target.href);
      assert.notEqual(index, -1, `${source.pathname}: no navigation link to ${target.pathname}`);
      const link = links.nth(index);
      await link.click();
      if (parent) {
        const dialog = page.getByRole('dialog');
        await dialog.waitFor({ state: 'visible' });
        assert.equal(await dialog.locator('h2').innerText(), built.get(route).heading, `/${route}: dialog heading`);
        await closeRecord(page, link);

        const legacyId = await link.evaluate((node) => node.id || node.closest('[id][data-record-dialog]')?.id);
        assert.ok(legacyId, `/${route}: record link needs a legacy hash target`);
        const legacy = new URL(`#${legacyId}`, source);
        await goto(page, local);
        await goto(page, legacy);
        await dialog.waitFor({ state: 'visible' });
        assert.equal(await dialog.getAttribute('id'), await link.getAttribute('data-dialog'), `/${route}: legacy hash opened the original dialog`);
        await closeRecord(page);

        await goto(page, source);
        navId = await marker(page);
        const pageLink = page.locator(selector).nth(index);
        await pageLink.click();
        await page.getByRole('dialog').getByRole('link', { name: 'Open as a page' }).click();
      }
      await arrived(page, target.pathname, navId);
      await assertPage(page, route);
      if (values.reflow || parent) await assertReflow(page, route, values.reflow ? [320, 390, 768] : [320]);
      await page.goBack({ waitUntil: 'domcontentloaded' });
      await arrived(page, source.pathname, navId);
      await assertPage(page, source.pathname.slice(local.pathname.length));
      if (parent) {
        await goto(plain, source);
        const tile = plain.locator(`a[data-dialog][href="${target.pathname}"]`).first();
        await tile.click();
        await plain.waitForURL(target.href);
      } else {
        const response = await goto(plain, target);
        assert.equal(response.status(), 200, `/${route}: direct response`);
      }
      await assertPage(plain, route);
      console.log(`Verified /${route} from its referring page, through browser history and without JavaScript.`);
    }
  }
  console.log('Browser SEO navigation checks passed.');
} finally {
  // Closing Playwright's browser also closes its temporary contexts and profile.
  try { await browser?.close(); } finally { await server?.stop(); }
}
