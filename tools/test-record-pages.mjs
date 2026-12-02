import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { parse } from 'parse5';
import { attr, elements, files, text } from './seo-html.mjs';

const dist = process.argv[2] ?? 'dist';
const prefix = (process.env.SITE_BASE ?? '').replace(/^\/+|\/+$/g, '');
const home = new URL(prefix ? `/${prefix}/` : '/', process.env.SITE_URL ?? 'https://projectchimera.dev');
const sections = [
  { path: 'world/', dialogPrefix: 'place-', name: 'World' },
  { path: 'characters/', dialogPrefix: 'person-', name: 'The people' },
];

const documentAt = (path) => parse(readFileSync(join(dist, path, 'index.html'), 'utf8'));
const hasClass = (node, name) => (attr(node, 'class') ?? '').split(/\s+/).includes(name);
const images = (root) => elements(root, 'img').map((image) => [attr(image, 'src'), attr(image, 'alt')]);
const paragraphs = (root) => elements(root, 'p')
  .filter((p) => !hasClass(p, 'state') && text(p).trim() !== 'Open as a page').map((p) => text(p).trim());
const routePath = (url) => url.pathname.slice(home.pathname.length);
function legacyId(trigger) {
  if (attr(trigger, 'id')) return attr(trigger, 'id');
  for (let node = trigger.parentNode; node?.attrs; node = node.parentNode) {
    if (attr(node, 'data-record-dialog') === attr(trigger, 'data-dialog')) return attr(node, 'id');
  }
}

function emittedRecordPaths(section) {
  const sectionDirectory = join(dist, section.path);
  return new Set(files(sectionDirectory)
    .filter((file) => file.endsWith(sep + 'index.html') && relative(sectionDirectory, file) !== 'index.html')
    .map((file) => `${section.path}${relative(sectionDirectory, file).split(sep).join('/').slice(0, -'index.html'.length)}`));
}

let checked = 0;
for (const section of sections) {
  const index = documentAt(section.path);
  const links = elements(index, 'a');
  const dialogs = elements(index, 'dialog').filter((dialog) => hasClass(dialog, 'record'));
  const tiles = links.filter((link) => attr(link, 'data-dialog'));
  const dialogById = new Map(dialogs.map((dialog) => [attr(dialog, 'id'), dialog]));
  const legacyIds = new Set();
  const targetPaths = new Set();

  assert.ok(tiles.length > 0, `${section.path}: missing source record tiles`);
  assert.equal(dialogs.length, tiles.length, `${section.path}: source tiles and record dialogs differ`);
  assert.equal(dialogById.size, dialogs.length, `${section.path}: duplicate record dialog ID`);

  const archive = new URL(section.path, home);
  const [indexHead] = elements(index, 'head');
  const indexCanonical = elements(indexHead, 'link').find((link) => attr(link, 'rel') === 'canonical');
  assert.equal(attr(indexCanonical, 'href'), archive.href, `${section.path}: archive canonical`);
  const collectionGraph = JSON.parse(text(elements(indexHead, 'script')
    .find((script) => attr(script, 'type') === 'application/ld+json')))['@graph'];
  const collection = collectionGraph.find((node) => node['@type'] === 'CollectionPage');
  assert.ok(collection, `${section.path}: missing CollectionPage`);
  assert.equal(collection['@id'], new URL('#archive', archive).href, `${section.path}: archive identity`);
  assert.equal(collection.url, archive.href, `${section.path}: archive URL`);
  assert.equal(collection.isPartOf['@id'], new URL('#website', home).href, `${section.path}: archive website reference`);
  assert.equal(collection.about['@id'], new URL('#game', home).href, `${section.path}: archive game reference`);
  assert.equal(collection.mainEntity['@type'], 'ItemList', `${section.path}: archive item list type`);
  assert.equal(collection.mainEntity.numberOfItems, tiles.length, `${section.path}: archive item count`);
  assert.deepEqual(
    collection.mainEntity.itemListElement,
    tiles.map((tile, index) => {
      const dialog = dialogById.get(attr(tile, 'data-dialog'));
      const target = new URL(attr(tile, 'href'), archive);
      return { '@type': 'ListItem', position: index + 1, url: target.href, name: text(elements(dialog, 'h2')[0]) };
    }),
    `${section.path}: archive records differ from visible tiles`,
  );

  for (const tile of tiles) {
    const sourceId = legacyId(tile);
    const dialogId = attr(tile, 'data-dialog');
    assert.ok(sourceId, `${section.path}: source tile has no legacy ID`);
    assert.ok(!legacyIds.has(sourceId), `${section.path}: duplicate legacy ID ${sourceId}`);
    legacyIds.add(sourceId);
    assert.equal(dialogId, `${section.dialogPrefix}${sourceId}`, `${section.path}: legacy ID and dialog ID disagree`);

    const dialog = dialogById.get(dialogId);
    assert.ok(dialog, `${section.path}: source tile ${sourceId} has no matching record dialog`);
    const target = new URL(attr(tile, 'href'), new URL(section.path, home));
    const path = routePath(target);
    assert.equal(path, `${section.path}${sourceId}/`, `${section.path}: source tile ${sourceId} has the wrong direct target`);
    assert.ok(!targetPaths.has(path), `${section.path}: duplicate direct target ${path}`);
    targetPaths.add(path);

    const direct = elements(dialog, 'a').find((link) => text(link) === 'Open as a page');
    assert.ok(direct, `${section.path}: record dialog ${dialogId} has no direct-page link`);
    assert.equal(new URL(attr(direct, 'href'), home).href, target.href, `${path}: dialog direct link`);

    const child = documentAt(path);
    const [main] = elements(child, 'main');
    const [head] = elements(child, 'head');
    const headings = elements(main, 'h1');
    assert.equal(headings.length, 1, `${path}: expected one primary heading`);
    const name = text(headings[0]);
    assert.equal(name, text(elements(dialog, 'h2')[0]), `${path}: detail name differs from source dialog`);
    const primaryImage = elements(main, 'img')[0];
    const dialogPrimaryImage = elements(dialog, 'img')[0];
    assert.ok(primaryImage, `${path}: missing primary record image`);
    assert.ok(dialogPrimaryImage, `${path}: missing dialog primary image`);
    assert.equal(attr(primaryImage, 'loading'), 'eager', `${path}: direct primary image loading`);
    assert.equal(attr(primaryImage, 'fetchpriority'), 'high', `${path}: direct primary image priority`);
    assert.equal(attr(dialogPrimaryImage, 'loading'), 'lazy', `${path}: dialog primary image loading`);
    assert.notEqual(attr(dialogPrimaryImage, 'fetchpriority'), 'high', `${path}: dialog primary image priority`);

    const status = elements(dialog, 'span').find((span) => hasClass(span, 'state'));
    const publishedStatus = elements(main, 'p').find((paragraph) => hasClass(paragraph, 'state'));
    assert.equal(text(publishedStatus), text(status), `${path}: status differs from the overview`);
    assert.deepEqual(images(main), images(dialog), `${path}: record images or their alts changed`);
    assert.deepEqual(paragraphs(main), paragraphs(dialog), `${path}: record text changed`);

    const canonical = elements(head, 'link').find((link) => attr(link, 'rel') === 'canonical');
    assert.equal(attr(canonical, 'href'), target.href, `${path}: canonical`);
    const graph = JSON.parse(text(elements(head, 'script').find((script) => attr(script, 'type') === 'application/ld+json')))['@graph'];
    const page = graph.find((node) => node['@type'] === 'WebPage');
    const crumbs = graph.find((node) => node['@type'] === 'BreadcrumbList');
    assert.equal(page['@id'], new URL('#record', target).href, `${path}: record identity`);
    assert.equal(page.url, target.href, `${path}: record URL`);
    assert.equal(page.name, name, `${path}: record name`);
    assert.equal(page.about['@id'], new URL('#game', home).href, `${path}: game reference`);
    assert.equal(page.isPartOf['@id'], new URL('#website', home).href, `${path}: website reference`);
    assert.equal(page.breadcrumb['@id'], crumbs['@id'], `${path}: breadcrumb identity`);
    assert.equal(crumbs['@id'], new URL('#breadcrumbs', target).href, `${path}: breadcrumb ID`);

    const visibleBreadcrumb = elements(main, 'nav').find((nav) => attr(nav, 'aria-label') === 'Breadcrumb');
    assert.ok(visibleBreadcrumb, `${path}: missing visible breadcrumb`);
    const visibleLinks = elements(visibleBreadcrumb, 'a');
    assert.equal(visibleLinks.length, 2, `${path}: visible breadcrumb link count`);
    const [homeLink, parentLink] = visibleLinks;
    assert.deepEqual(
      visibleLinks.map((link) => [text(link), new URL(attr(link, 'href'), target).href]),
      [['Chimera', home.href], [section.name, new URL(section.path, home).href]],
      `${path}: visible breadcrumb links`,
    );
    assert.deepEqual(crumbs.itemListElement.map((item) => item.name), [text(homeLink), text(parentLink), name], `${path}: breadcrumb names`);
    assert.deepEqual(
      crumbs.itemListElement.map((item) => item.item),
      [home.href, new URL(section.path, home).href, target.href],
      `${path}: breadcrumb targets`,
    );
    assert.deepEqual(crumbs.itemListElement.map((item) => item.position), [1, 2, 3], `${path}: breadcrumb positions`);
    assert.ok(paragraphs(dialog).includes(page.description), `${path}: description differs from the record`);
    const alt = attr(elements(head, 'meta').find((meta) => attr(meta, 'property') === 'og:image:alt'), 'content');
    assert.ok(images(dialog).some(([, description]) => description === alt), `${path}: share image alt differs from the record`);
    checked++;
  }

  assert.deepEqual(new Set(dialogById.keys()), new Set(tiles.map((tile) => attr(tile, 'data-dialog'))), `${section.path}: unlinked or duplicate record dialogs`);
  assert.deepEqual(emittedRecordPaths(section), targetPaths, `${section.path}: source tiles and generated direct records are not bijective`);
}

console.log(`Verified ${checked} direct records, their source tiles, legacy IDs, images, canonical identities and breadcrumbs.`);
