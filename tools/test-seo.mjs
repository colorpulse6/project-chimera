import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { parse } from 'parse5';
import sharp from 'sharp';
import { attr, elements, files, text } from './seo-html.mjs';

const dist = process.argv[2] ?? 'dist';
const prefix = (process.env.SITE_BASE ?? '').replace(/^\/+|\/+$/g, '');
const home = new URL(prefix ? `/${prefix}/` : '/', process.env.SITE_URL ?? 'https://projectchimera.dev');
const thumbnailSize = { width: 64, height: 36 };
// JPEG and responsive WebP encodings of the same cover may differ slightly.
const socialCoverDifferenceLimit = 0.03;

function assetPath(value, page) {
  const url = new URL(value, page);
  assert.equal(url.origin, home.origin, `${page}: foreign image ${url}`);
  assert.ok(url.pathname.startsWith(home.pathname), `${page}: image outside site base ${url}`);
  const path = join(dist, decodeURIComponent(url.pathname.slice(home.pathname.length)));
  const file = statSync(path, { throwIfNoEntry: false });
  assert.ok(file?.isFile() && file.size > 0, `${page}: missing or empty image ${url}`);
  return path;
}

const thumbnails = new Map();
async function thumbnail(path) {
  if (!thumbnails.has(path)) {
    thumbnails.set(path, await sharp(path)
      // Decode both formats fully: JPEG decoder shrinking can shift this small crop.
      .resize(thumbnailSize.width, thumbnailSize.height, { fit: 'cover', fastShrinkOnLoad: false })
      .removeAlpha().toColourspace('srgb').raw().toBuffer());
  }
  return thumbnails.get(path);
}

async function imageDifference(firstPath, secondPath) {
  const [first, second] = await Promise.all([thumbnail(firstPath), thumbnail(secondPath)]);
  let difference = 0;
  for (let index = 0; index < first.length; index++) difference += Math.abs(first[index] - second[index]);
  return difference / first.length / 255;
}

async function assertSocialImageMatchesCover(socialImage, coverImage, path) {
  const difference = await imageDifference(socialImage, coverImage);
  assert.ok(difference <= socialCoverDifferenceLimit,
    `${path}: social image does not match the visible record cover (difference ${difference.toFixed(4)})`);
  return difference;
}

function jsonLdGraph(head, path) {
  const scripts = elements(head, 'script').filter((node) => attr(node, 'type') === 'application/ld+json');
  assert.equal(scripts.length, 1, `${path}: expected one JSON-LD graph`);
  const data = JSON.parse(text(scripts[0]));
  assert.equal(data['@context'], 'https://schema.org');
  return data['@graph'];
}

function entity(graph, type, path) {
  const match = graph.find((node) => node['@type'] === type);
  assert.ok(match, `${path}: missing ${type}`);
  return match;
}

function assertHomeEntities(graph, path) {
  const website = entity(graph, 'WebSite', path);
  const game = entity(graph, 'VideoGame', path);
  assert.equal(website['@id'], new URL('#website', home).href, `${path}: WebSite @id`);
  assert.equal(game['@id'], new URL('#game', home).href, `${path}: VideoGame @id`);
  assert.equal(website.about['@id'], game['@id'], `${path}: WebSite game reference`);
  return { website, game };
}

function routeFor(path) {
  if (path === '404.html') return '404/';
  if (path === 'index.html') return '';
  return path.endsWith('/index.html') ? path.slice(0, -'index.html'.length) : path;
}

const pages = files(dist).filter((file) => file.endsWith(sep + 'index.html')
  || [join(dist, '404.html'), join(dist, 'copyright.html')].includes(file));
const canonicals = new Set();
const indexableTitles = new Map();
const indexableDescriptions = new Map();
const imageMetadata = new Map();
async function inspectImage(path) {
  if (!imageMetadata.has(path)) {
    try {
      imageMetadata.set(path, await sharp(path).metadata());
    } catch (error) {
      throw new Error(`Unreadable image: ${path}`, { cause: error });
    }
  }
  return imageMetadata.get(path);
}
let coversChecked = 0;
let recordCardsChecked = 0;
let homeDemoId;
let downloadDemoId;
for (const file of pages) {
  const path = relative(dist, file).split(sep).join('/');
  const route = routeFor(path);
  const expected = new URL(route, home).href;
  const isUpdate = route.startsWith('updates/') && route !== 'updates/';
  const document = parse(readFileSync(file, 'utf8'));
  const [head] = elements(document, 'head');
  const metas = elements(head, 'meta');
  const titles = elements(head, 'title');
  const links = elements(head, 'link').filter((link) => attr(link, 'rel') === 'canonical');
  assert.equal(titles.length, 1, `${path}: expected one title`);
  assert.equal(links.length, 1, `${path}: expected one canonical link`);
  const title = text(titles[0]).trim();
  assert.ok(title, `${path}: empty title`);
  assert.equal(attr(links[0], 'href'), expected, `${path}: canonical`);
  const feeds = elements(head, 'link').filter((link) => attr(link, 'rel') === 'alternate' && attr(link, 'type') === 'application/rss+xml');
  assert.equal(feeds.length, 1, `${path}: RSS discovery`);
  assert.equal(attr(feeds[0], 'href'), new URL('updates/feed.xml', home).href);
  assert.ok(!canonicals.has(expected), `${path}: duplicate canonical`);
  canonicals.add(expected);

  function meta(key) {
    const attribute = key.startsWith('og:') || key.startsWith('article:') ? 'property' : 'name';
    const matches = metas.filter((node) => attr(node, attribute) === key);
    assert.equal(matches.length, 1, `${path}: expected one ${key}`);
    const value = attr(matches[0], 'content');
    assert.ok(value?.trim(), `${path}: empty ${key}`);
    return value;
  }

  const description = meta('description');
  const image = meta('og:image');
  assert.equal(new URL(image).href, image, `${path}: expected an absolute image URL`);
  const filePath = assetPath(image, expected);
  const { width, height, format } = await inspectImage(filePath);
  assert.equal(format, 'jpeg', `${path}: social image format`);
  for (const [key, value] of Object.entries({
    'og:title': title, 'og:description': description, 'og:url': expected,
    'og:type': isUpdate ? 'article' : 'website', 'og:site_name': 'Chimera',
    'og:image:type': `image/${format}`, 'og:image:width': String(width), 'og:image:height': String(height),
    'twitter:card': 'summary_large_image', 'twitter:title': title, 'twitter:description': description,
    'twitter:image': image, 'twitter:image:alt': meta('og:image:alt'),
  })) {
    assert.equal(meta(key), value, `${path}: ${key}`);
  }

  const robots = metas.filter((node) => attr(node, 'name') === 'robots').map((node) => attr(node, 'content'));
  assert.deepEqual(robots, ['404/', 'echo/'].includes(route) ? ['noindex'] : [], `${path}: robots`);
  if (!robots.some((value) => /noindex/i.test(value))) {
    assert.ok(!indexableTitles.has(title), `${path}: duplicate indexable title also used by ${indexableTitles.get(title)}`);
    assert.ok(!indexableDescriptions.has(description), `${path}: duplicate indexable description also used by ${indexableDescriptions.get(description)}`);
    indexableTitles.set(title, path);
    indexableDescriptions.set(description, path);
  }
  for (const img of elements(document, 'img')) {
    assert.notEqual(attr(img, 'alt'), undefined, `${path}: image lacks an alt attribute`);
    const src = attr(img, 'src');
    if (src && !src.startsWith('data:')) await inspectImage(assetPath(src, expected));
    const srcset = attr(img, 'srcset');
    if (!srcset) continue;
    // Astro emits a width descriptor for each generated responsive image.
    for (const candidate of srcset.split(',')) {
      const match = /^(\S+)\s+(\d+)w$/.exec(candidate.trim());
      assert.ok(match, `${path}: invalid responsive image candidate ${candidate}`);
      const variant = await inspectImage(assetPath(match[1], expected));
      assert.equal(variant.width, Number(match[2]), `${path}: incorrect width for ${match[1]}`);
    }
  }

  if (/^(characters|world)\/[^/]+\/$/.test(route)) {
    const main = elements(document, 'main')[0];
    const authoredImage = elements(main, 'img').find((img) => attr(img, 'alt') === meta('og:image:alt'));
    assert.ok(authoredImage, `${path}: missing visible image for the share card`);
    await assertSocialImageMatchesCover(filePath, assetPath(attr(authoredImage, 'src'), expected), path);
    recordCardsChecked++;
  }

  if (route === '' || route === 'updates/' || route === 'download/' || isUpdate) {
    const graph = jsonLdGraph(head, path);
    if (isUpdate) {
      const article = entity(graph, 'BlogPosting', path);
      const articlePage = entity(graph, 'WebPage', path);
      const breadcrumbs = entity(graph, 'BreadcrumbList', path);
      assert.equal(article['@id'], new URL('#article', expected).href, `${path}: BlogPosting @id`);
      assert.equal(article.url, expected);
      assert.equal(article.mainEntityOfPage['@id'], expected, `${path}: BlogPosting page reference`);
      assert.equal(article.headline, text(elements(document, 'h1')[0]));
      assert.equal(article.description, description);
      assert.equal(article.image, image);
      assert.equal(article.datePublished, attr(elements(document, 'time')[0], 'datetime'));
      assert.equal(meta('article:published_time'), article.datePublished);
      assert.equal(article.isPartOf['@id'], new URL('#website', home).href);
      assert.equal(article.about['@id'], new URL('#game', home).href);
      assert.equal(articlePage['@id'], expected, `${path}: WebPage identity`);
      assert.equal(articlePage.url, expected, `${path}: WebPage URL`);
      assert.equal(articlePage.name, article.headline, `${path}: WebPage name`);
      assert.equal(articlePage.mainEntity['@id'], article['@id'], `${path}: WebPage article reference`);
      assert.equal(articlePage.isPartOf['@id'], new URL('#website', home).href, `${path}: WebPage website reference`);
      assert.equal(articlePage.about['@id'], new URL('#game', home).href, `${path}: WebPage game reference`);
      assert.equal(articlePage.breadcrumb['@id'], breadcrumbs['@id'], `${path}: WebPage breadcrumb reference`);
      assert.equal(breadcrumbs['@id'], new URL('#breadcrumbs', expected).href, `${path}: breadcrumb identity`);
      assert.deepEqual(breadcrumbs.itemListElement.map((item) => item.name), ['Chimera', 'Updates', article.headline], `${path}: breadcrumb names`);
      assert.deepEqual(
        breadcrumbs.itemListElement.map((item) => item.item),
        [home.href, new URL('updates/', home).href, expected],
        `${path}: breadcrumb targets`,
      );
      assert.deepEqual(breadcrumbs.itemListElement.map((item) => item.position), [1, 2, 3], `${path}: breadcrumb positions`);
      const visibleBreadcrumb = elements(document, 'nav').find((nav) => attr(nav, 'aria-label') === 'Breadcrumb');
      assert.ok(visibleBreadcrumb, `${path}: missing visible breadcrumb`);
      assert.deepEqual(
        elements(visibleBreadcrumb, 'a').map((link) => [text(link), new URL(attr(link, 'href'), expected).href]),
        [['Chimera', home.href], ['Updates', new URL('updates/', home).href]],
        `${path}: visible breadcrumb links`,
      );
      const cover = elements(document, 'figure').find((node) => attr(node, 'class')?.split(/\s+/).includes('cover'));
      const alt = cover && attr(elements(cover, 'img')[0], 'alt');
      const fallback = new URL('og.jpg', home).href;
      if (alt) {
        assert.notEqual(image, fallback, `${path}: article cover omitted`);
        assert.equal(meta('og:image:alt'), alt);
        const coverImage = assetPath(attr(elements(cover, 'img')[0], 'src'), expected);
        await assertSocialImageMatchesCover(filePath, coverImage, path);
        coversChecked++;
      } else {
        assert.equal(image, fallback, `${path}: missing default card`);
      }
    } else if (route === 'download/') {
      const demo = entity(graph, 'VideoGame', path);
      const content = text(elements(document, 'main')[0]);
      downloadDemoId = demo['@id'];
      assert.equal(demo.url, expected);
      const visiblePreview = content.includes('Development preview, not a Shipping build');
      assert.equal(demo.gameEdition, visiblePreview ? 'Development preview' : 'Public demo');
      if (visiblePreview) {
        assert.ok(content.includes('not accepted until Nic has played it'), `${path}: missing preview acceptance state`);
        assert.ok(content.includes('separate from Demo 0.1.0'), `${path}: missing save-container distinction`);
      }
      assert.equal(demo['@id'], new URL('#demo-' + demo.softwareVersion, expected).href);
      assert.equal(demo.exampleOfWork['@id'], new URL('#game', home).href);
      assert.equal(demo.description, description);
      assert.equal(demo.datePublished, attr(elements(document, 'time')[0], 'datetime'));
      const download = elements(document, 'a').find((a) => text(a).startsWith('Download for Mac'));
      assert.equal(demo.downloadUrl, attr(download, 'href'));
      for (const field of ['name', 'operatingSystem']) assert.ok(content.includes(demo[field]), `${path}: demo ${field}`);
    } else if (route === 'updates/') {
      const archive = entity(graph, 'CollectionPage', path);
      assert.equal(archive.url, expected);
      const rows = elements(document, 'h2').flatMap((h2) => elements(h2, 'a'));
      assert.equal(archive.mainEntity.numberOfItems, rows.length);
      assert.deepEqual(archive.mainEntity.itemListElement, rows.map((a, i) => ({
        '@type': 'ListItem', position: i + 1, url: new URL(attr(a, 'href'), expected).href, name: text(a),
      })));
    } else {
      const { game, website } = assertHomeEntities(graph, path);
      assert.equal(website.url, home.href);
      assert.equal(website.name, meta('og:site_name'));
      assert.equal(website.about['@id'], game['@id']);
      assert.equal(game.name, 'Chimera');
      assert.equal(game.image, image);
      homeDemoId = game.workExample['@id'];
    }
  }
}

assert.ok(canonicals.has(home.href), 'Missing built home page');
assert.ok(downloadDemoId && homeDemoId === downloadDemoId, 'Home must point to the published demo edition');

console.log(`SEO checks passed for ${pages.length} HTML pages with ${coversChecked} update covers and ${recordCardsChecked} people and place cards. Verified ${imageMetadata.size} distinct image files.`);
