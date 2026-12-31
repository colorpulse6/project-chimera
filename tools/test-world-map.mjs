import assert from "node:assert/strict";
import { readFile, mkdir, writeFile, stat } from "node:fs/promises";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { preview } from "astro";
import { chromium } from "playwright";
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const { values } = parseArgs({
  options: { "evidence-dir": { type: "string" } },
});
const out = values["evidence-dir"];
assert.ok(
  out?.startsWith("/Volumes/Agent Workspace/Chimera/evidence/"),
  "Evidence must be external",
);
// Refuse to create evidence on the internal disk when the external volume is absent.
const volume = await stat("/Volumes/Agent Workspace");
if (volume.dev === (await stat("/Volumes")).dev)
  throw Error("Agent Workspace must be a mounted external volume");
await mkdir(out, { recursive: true });
const expected = {
  havenwood: [584, 702],
  lumina: [560, 670],
  spillway: [549, 726],
  cove: [776, 766],
  "long-road": [696, 684],
  "high-pass": [352, 432],
  desert: [240, 618],
  "salt-road": [368, 696],
  "kesler-pi": [232, 714],
  zephyr: [320, 736],
  aethelburg: [584, 504],
  osnis: [480, 324],
  "white-lamps": [1339, 98],
  "hanging-sea": [784, 522],
  archive: [848, 678],
  shadow: [912, 540],
  colossus: [800, 132],
  hush: [800, 256],
  rustwater: [1184, 474],
  "neo-veridia": [1328, 756],
  sylvandell: [288, 1026],
  whisperwind: [184, 1002],
  krystallos: [368, 1062],
  "shifting-wastes": [256, 156],
  "z-warm": [466, 340],
  "z-breath": [480, 323],
  "z-coolant": [464, 320],
  "z-ash": [496, 327],
  "z-static": [468, 308],
  "z-held": [493, 307],
};
const records = [];
const checked = new Set();
for (const [id, pos] of Object.entries(expected)) {
  const r = JSON.parse(
    await readFile(
      join(root, "src/data/world-map/regions", id + ".json"),
      "utf8",
    ),
  );
  records.push(r);
  assert.deepEqual([r.map.x, r.map.y], pos, id);
  if (id.startsWith("z-")) {
    assert.equal(r.parent, "osnis");
    assert.equal(r.showFromZoom, 3.2);
  }
  for (const a of r.art) {
    assert.ok(
      a.approved && ["concept", "in-game"].includes(a.kind) && a.caption,
    );
    for (const field of ["src", "thumbnail"])
      if (!checked.has(a[field])) {
        assert.ok((await stat(join(root, "public", a[field]))).size > 0);
        checked.add(a[field]);
      }
  }
}
const lamps = records.find((r) => r.id === "white-lamps");
assert.equal(lamps.name, "North-east continent (name TBD)");
assert.equal(lamps.continent, "North-east continent (name TBD)");
assert.equal(lamps.act, "Act III/IV");
assert.ok(!lamps.weather.includes("Snow"));
assert.match(lamps.blurb, /home to The White Lamps/);
assert.equal(lamps.art.length, 10);
assert.match(lamps.art[0].src, /WLC-V01-distance/);
for (const id of ["white-lamps", "sylvandell", "krystallos"]) {
  const region = records.find((r) => r.id === id);
  assert.equal(region.basis, "canon");
  assert.equal(region.status, id === "krystallos" ? "unbuilt" : "partial");
  assert.equal(region.art.filter((a) => a.kind === "in-game").length,
    id === "white-lamps" ? 2 : id === "sylvandell" ? 3 : 0);
  assert.ok(!region.art.some((a) => /four-regions|SY2-V04/.test(a.src)));
  if (id !== "white-lamps") {
    assert.equal(region.art.length, id === "sylvandell" ? 13 : 6);
    assert.match(region.art[0].src, /SY2-V01-distance/);
    assert.equal(region.art.filter((a) => /CRITA-/.test(a.src)).length, 3);
    assert.match(region.blurb, /Moss-Hump citizens/);
    assert.ok(!region.note.includes("2025"));
  }
}
const assetManifest = JSON.parse(await readFile(join(root, "tools/world-map-assets.json"), "utf8"));
assert.ok(!assetManifest.art.some((a) =>
  a.source.startsWith("fresh-game/concepts/2026-12-18-white-lamps/")),
  "Superseded snowy White Lamps candidates must stay excluded");
assert.equal(assetManifest.approvedDec20Update.visibility, "publication-approved");
const neo = records.find((r) => r.id === "neo-veridia");
assert.equal(neo.status, "unbuilt", "Continent views do not establish the city as built");
assert.match(neo.captureNote, /Neo-Veridia itself is not built yet/);
assert.match(neo.art[0].src, /FM2-V02-neo-veridia-hollow/);
assert.equal(records.find((r) => r.id === "rustwater").status, "unbuilt");
for (const region of records) for (const art of region.art) {
  if (art.kind === "in-game" && /20 Dec r\d+ internal/.test(art.caption)) {
    assert.deepEqual([art.sourceWidth, art.sourceHeight], [1600, 900], "Use full-resolution checkpoint sources");
  }
}
const kesler = records.find((r) => r.id === "kesler-pi");
assert.match(kesler.art[0].src, /A12-city-exterior/);
assert.equal(kesler.art.find((a) => a.kind === "in-game").sourceWidth, 924);
assert.equal(kesler.art.find((a) => a.kind === "in-game").sourceHeight, 520);
assert.equal(records.find((r) => r.id === "spillway").art.length, 11);
assert.match(
  records.find((r) => r.id === "spillway").art[0].caption,
  /01 establishing stacked bowl/,
);
assert.equal(
  records.find((r) => r.id === "hush").art.filter((a) => a.kind === "concept")
    .length,
  4,
);
assert.ok(
  records
    .find((r) => r.id === "havenwood")
    .art.some((a) => /dawn/.test(a.caption)) &&
    records
      .find((r) => r.id === "havenwood")
      .art.some((a) => /night/.test(a.caption)),
);
const kaiSource = kesler.art.find((a) => a.kind === "in-game");
assert.match(
  kaiSource.src,
  /r96-kesler-pi-dark-hulk/,
  "r96 Kesler Pi hulk capture must lead",
);
const r96Pairs = {
  havenwood: [/havenwood-town-v3/, /r96-havenwood-square-well/],
  aethelburg: [/AB-V01-grand-skyline/, /r96-aethelburg-south-overlook/],
  "kesler-pi": [/A12-city-exterior/, /r96-kesler-pi-dark-hulk/],
};
for (const [id, [concept, game]] of Object.entries(r96Pairs)) {
  const r = records.find((r) => r.id === id);
  assert.match(r.art.find((a) => a.kind === "concept").src, concept, id);
  assert.match(r.art.find((a) => a.kind === "in-game").src, game, id);
  const selected = assetManifest.art.filter((a) => a.region === id);
  assert.deepEqual(selected.map((a) => [a.kind, a.caption]), r.art.map((a) => [a.kind, a.caption]), id);
}
assert.equal(kesler.art.filter((a) => a.kind === "in-game").length, 3);
assert.ok(!/bazaar|HighresScreenshot/i.test(JSON.stringify({
  blurb: kesler.blurb, note: kesler.note,
  game: kesler.art.filter((a) => a.kind === "in-game"),
})), "Superseded Kesler Pi game views must stay excluded");
assert.match(kesler.blurb, /dark, self-contained mechanical hulk half buried/);

async function creditClear(page) {
  const credit = page.locator(".creator-credit");
  assert.ok(await credit.isVisible(), "Credit must remain visible");
  assert.equal(
    await credit.evaluate((n) => getComputedStyle(n).position),
    "static",
  );
  const c = await credit.boundingBox(),
    m = await page.locator("[data-world-map]").boundingBox();
  assert.ok(c.y >= m.y + m.height, "Credit must follow the map in page flow");
}
async function captionStacks(panel) {
  const captions = await panel.locator(".wm-art-caption").all();
  assert.ok(captions.length > 0);
  for (const c of captions) {
    const badge = await c.locator(".wm-art-tag").boundingBox(),
      description = await c.locator(".wm-art-description").boundingBox();
    assert.ok(
      description.y >= badge.y + badge.height,
      "Caption must start below the badge",
    );
    assert.ok(
      await c.evaluate((n) => n.scrollWidth <= n.clientWidth),
      "Caption must fit its card",
    );
  }
}
async function navigationSettled(page) {
  // History changes the URL before Astro swaps the document. Wait for both.
  if (new URL(page.url()).pathname.endsWith("/world/"))
    await page.locator("[data-world-map][data-ready=true]").waitFor();
  else await page.locator("[data-world-map]").waitFor({ state: "detached" });
  await page.waitForFunction(
    () => !document.documentElement.hasAttribute("data-astro-transition"),
    undefined,
    { timeout: 5000 },
  );
}
async function pageShot(page, file) {
  await page.evaluate(async () => {
    await new Promise((resolve) => requestAnimationFrame(resolve));
    const visibleImages = [...document.images].filter((img) => {
      const rect = img.getBoundingClientRect();
      const clip = img.closest(".wm-panel")?.getBoundingClientRect();
      return (
        rect.width &&
        rect.height &&
        rect.right > 0 &&
        rect.left < innerWidth &&
        rect.bottom > Math.max(0, clip?.top ?? 0) &&
        rect.top < Math.min(innerHeight, clip?.bottom ?? innerHeight)
      );
    });
    await Promise.all(
      visibleImages.map(async (img) => {
        img.loading = "eager";
        await img.decode();
      }),
    );
  });
  await page.screenshot({ path: join(out, file) });
}
let server, driver, browser, pid, page, mobile;
const errors = [];
const results = [];
const record = (message) => {
  results.push(message);
  console.log("PASS: " + message);
};
try {
  server = await preview({ root, server: { host: "127.0.0.1", port: 0 } });
  const origin = "http://127.0.0.1:" + server.server.address().port;
  driver = await chromium.launchServer({ headless: true });
  pid = driver.process().pid;
  browser = await chromium.connect(driver.wsEndpoint());
  page = await browser.newPage({ viewport: { width: 1440, height: 1200 } });
  page.on("pageerror", (e) => {
    errors.push(e.message);
    console.error(
      "Browser error after " + results.at(-1) + " at " + page.url(),
      e.stack,
    );
  });
  let fullMapRequests = 0,
    artRequests = 0;
  page.on("request", (r) => {
    if (r.url().includes("world-v3-full.webp")) fullMapRequests++;
    if (r.url().includes("/media/world-map/art/")) artRequests++;
  });
  await page.goto(origin + "/world/", { waitUntil: "networkidle" });
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  const map = page.locator("[data-world-map]"),
    stage = page.locator("[data-map-stage]"),
    panel = page.locator("[data-panel]");
  const checkpoint = page.locator(".world-checkpoint");
  assert.match(await checkpoint.innerText(), /65 loaded regions/);
  await checkpoint.locator("summary").click();
  assert.equal(await checkpoint.locator("li").count(), 16);
  assert.match(await checkpoint.innerText(), /public download stays at r12/);
  await checkpoint.locator("summary").click();
  assert.equal(
    await page.locator("[data-pin=havenwood]").getAttribute("id"),
    "wm-pin-havenwood",
  );
  assert.equal(await page.locator("[data-pin]:visible").count(), 24);
  assert.equal(fullMapRequests, 0, "Full-resolution map must wait for zoom");
  assert.equal(artRequests, 0, "Art should wait for a selected region");
  await creditClear(page);
  await map.evaluate((n) => n.scrollIntoView({ block: "start" }));
  await pageShot(page, "desktop-world.png");
  const filterControls =
    "[data-filter], [data-filter-toggle], [data-proposals], [data-reset-filters], [data-filter-count]";
  assert.equal(
    await map.locator(filterControls).count(),
    0,
    "Map filter controls must be removed",
  );
  assert.equal(
    await map.locator("[data-map-list]").count(),
    24,
    "All regions must remain accessible",
  );
  const stageStart = await stage.boundingBox(),
    mapStart = await map.boundingBox();
  assert.ok(
    stageStart.y - mapStart.y < 32,
    "The painting should lead the map without a toolbar gap",
  );
  await page.evaluate(() =>
    document.dispatchEvent(new Event("astro:page-load")),
  );
  assert.equal(await page.locator("[data-pin]:visible").count(), 24);
  record(
    "All 24 regions visible without filter controls; painting leads the map; repeat mount",
  );
  await stage.focus();
  await page.keyboard.press("+");
  await page.keyboard.press("ArrowRight");
  assert.ok(Number(await stage.getAttribute("data-zoom")) > 1);
  await page.locator("[data-zoom-in]").click();
  const z = Number(await stage.getAttribute("data-zoom"));
  await stage.hover({ position: { x: 400, y: 150 } });
  await page.mouse.wheel(0, -150);
  assert.ok(Number(await stage.getAttribute("data-zoom")) > z);
  const before = await page.locator("[data-painting]").getAttribute("style");
  const rect = await stage.boundingBox();
  await page.mouse.move(rect.x + 400, rect.y + 150);
  await page.mouse.down();
  await page.mouse.move(rect.x + 455, rect.y + 200, { steps: 5 });
  await page.mouse.up();
  assert.notEqual(
    await page.locator("[data-painting]").getAttribute("style"),
    before,
  );
  await page.locator("[data-fit]").click();
  assert.equal(Number(await stage.getAttribute("data-zoom")), 1);
  assert.equal(fullMapRequests, 1, "Full map should load only once after zoom");
  record("Button, wheel and keyboard zoom; keyboard/pointer pan; fit");
  const havenPin = page.locator("[data-pin=havenwood]");
  const scrollBeforePin = await page.evaluate(() => scrollY);
  await havenPin.click();
  await page.waitForTimeout(500);
  assert.ok(
    Math.abs((await page.evaluate(() => scrollY)) - scrollBeforePin) <= 1,
    "Selecting a map pin must not scroll the desktop page",
  );
  assert.ok(
    page.url().endsWith("#map-havenwood"),
    "Pin selection must keep its shareable URL",
  );
  assert.equal(
    await page.locator("[data-region-title]").innerText(),
    "Havenwood",
  );
  await page.keyboard.press("Escape");
  await page.locator("[data-fit]").click();
  await page.locator("[data-zoom-in]").click();
  const pbox = await havenPin.boundingBox();
  await page.mouse.move(pbox.x + pbox.width / 2, pbox.y + pbox.height / 2);
  await page.mouse.down();
  await page.mouse.move(pbox.x + 90, pbox.y + 55, { steps: 5 });
  await page.mouse.up();
  assert.ok(
    !(await panel.isVisible()),
    "Dragging from a marker must not open it",
  );
  await page.locator("[data-fit]").click();
  const slow = await havenPin.boundingBox();
  await page.mouse.move(slow.x + slow.width / 2, slow.y + slow.height / 2);
  await page.mouse.down();
  await page.mouse.move(
    slow.x + slow.width / 2 + 20,
    slow.y + slow.height / 2,
    { steps: 40 },
  );
  await page.mouse.up();
  assert.ok(
    !(await panel.isVisible()),
    "Cumulative slow drag must not open a pin",
  );
  await page.locator("[data-fit]").click();
  for (const r of records.filter((r) => !r.parent)) {
    await page.locator(`[data-map-list="${r.id}"]`).click();
    await page.waitForTimeout(300);
    assert.equal(await page.locator("[data-region-title]").innerText(), r.name);
    assert.equal(
      await page.locator("[data-art-tab=all]").innerText(),
      `All (${r.art.length})`,
    );
    const concept = r.art.filter((a) => a.kind === "concept").length,
      game = r.art.length - concept;
    assert.equal(
      await page.locator("[data-art-tab=concept]").innerText(),
      `Concept art (${concept})`,
    );
    assert.equal(
      await page.locator("[data-art-tab=in-game]").innerText(),
      `In-game (${game})`,
    );
    if (concept && game)
      assert.ok(
        await panel
          .getByText("Concept vs. in-game", { exact: true })
          .isVisible(),
      );
    if (r.status === "horizon")
      assert.ok(
        (await panel.innerText()).includes(
          "horizon only, no playable area built yet",
        ),
      );
    if (["unbuilt", "idea"].includes(r.status))
      assert.ok((await panel.innerText()).includes("not built yet"));
  }
  for (const [id, [concept, game]] of Object.entries(r96Pairs)) {
    await page.locator('[data-map-list="' + id + '"]').click();
    const buttons = panel.locator(".wm-art-button");
    assert.match(await buttons.nth(0).locator("img").getAttribute("src"), concept, id);
    assert.match(await buttons.nth(1).locator("img").getAttribute("src"), game, id);
    await buttons.nth(1).click();
    assert.match(await page.locator("[data-lightbox-image]").getAttribute("src"), game, id);
    assert.equal(await page.locator("[data-lightbox-kind]").textContent(), "In-game");
    await page.keyboard.press("Escape");
  }
  record(
    "All 24 region panels, art counts, comparisons and build-status notes",
  );
  await page.locator("[data-map-list=kesler-pi]").click();
  await page.waitForTimeout(400);
  await captionStacks(panel);
  const pair = panel.locator(".wm-art-button").nth(1);
  assert.match(
    await pair.locator("img").getAttribute("src"),
    /r96-kesler-pi-dark-hulk/,
  );
  await map.evaluate((n) => n.scrollIntoView({ block: "start" }));
  await pageShot(page, "desktop-kesler.png");
  await panel.evaluate((n) => {
    n.scrollTop = 350;
  });
  await pageShot(page, "desktop-captions.png");
  await panel.evaluate((n) => {
    n.scrollTop = 0;
  });
  const thumb = panel.getByRole("button", {
    name: "Expand Kesler Pi, A12 city exterior; Nic’s pick, 5 Nov",
    exact: true,
  });
  await thumb.click();
  const lb = page.locator("[data-lightbox]");
  assert.ok(await lb.isVisible());
  assert.match(
    await page.locator("[data-lightbox-image]").getAttribute("src"),
    /A12-city-exterior/,
  );
  await lb.getByRole("button", { name: "In-game", exact: true }).click();
  assert.equal(
    await page.locator("[data-lightbox-kind]").textContent(),
    "In-game",
  );
  assert.ok(
    await lb.evaluate((n) => n.contains(document.activeElement)),
    "Type switching must keep focus in the lightbox",
  );
  const firstGame = await page
    .locator("[data-lightbox-image]")
    .getAttribute("src");
  await page.keyboard.press("ArrowRight");
  assert.notEqual(
    await page.locator("[data-lightbox-image]").getAttribute("src"),
    firstGame,
  );
  await page.locator("[data-prev]").click();
  assert.equal(
    await page.locator("[data-lightbox-image]").getAttribute("src"),
    firstGame,
  );
  await page.waitForTimeout(300);
  await pageShot(page, "desktop-lightbox.png");
  await page.keyboard.press("Escape");
  assert.ok(!(await lb.isVisible()));
  assert.ok(await thumb.evaluate((n) => document.activeElement === n));
  await thumb.click();
  await page.mouse.click(1, 1);
  assert.ok(!(await lb.isVisible()));
  await page.locator("[data-art-tab=concept]").click();
  await page.keyboard.press("ArrowRight");
  assert.equal(
    await page.locator("[data-art-tab=in-game]").getAttribute("aria-selected"),
    "true",
  );
  await page.keyboard.press("Escape");
  assert.ok(!(await panel.isVisible()));
  assert.ok(
    await page
      .locator("[data-map-list=kesler-pi]")
      .evaluate((n) => document.activeElement === n),
  );
  record(
    "Lightbox traversal/type switching/backdrop/Escape; tab keyboard navigation; focus restoration",
  );
  await page.goto(origin + "/world/#map-osnis");
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  assert.equal(await page.locator("[data-region-title]").innerText(), "Osnis");
  await panel
    .getByRole("button", { name: "Zoom to Osnis", exact: true })
    .click();
  await page.waitForTimeout(400);
  assert.equal(await page.locator("[data-pin][data-zone]:visible").count(), 6);
  for (const zone of records.filter((r) => r.parent)) {
    await page.locator(`[data-pin="${zone.id}"]`).click();
    assert.equal(
      await page.locator("[data-region-title]").innerText(),
      zone.name,
    );
    assert.ok(page.url().endsWith("#map-" + zone.id));
    await panel
      .getByRole("button", { name: "Back to Osnis", exact: true })
      .click();
  }
  await map.screenshot({ path: join(out, "desktop-osnis.png") });
  await page.locator("[data-map-list=hush]").click();
  await page.goBack();
  assert.equal(await page.locator("[data-region-title]").innerText(), "Osnis");
  await page.goForward();
  assert.equal(
    await page.locator("[data-region-title]").innerText(),
    "The Hush",
  );
  record(
    "Shared deep link, all six Osnis zones, parent selector and browser back/forward",
  );
  await page.locator("[data-pin=white-lamps]").focus();
  await page.waitForTimeout(350);
  assert.deepEqual(
    await stage.evaluate((n) => [n.scrollLeft, n.scrollTop]),
    [0, 0],
    "Keyboard focus must not scroll the map container",
  );
  await page.goto(origin + "/world/#map-osnis");
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  await panel.getByRole("button", { name: "Warm Snow", exact: true }).click();
  await page.waitForTimeout(350);
  for (let i = 0; i < 5; i++) await page.locator("[data-zoom-out]").click();
  await page.keyboard.press("Escape");
  assert.ok(
    await page
      .locator("[data-pin=osnis]")
      .evaluate((n) => document.activeElement === n),
    "A hidden zone must return focus to Osnis",
  );
  await page.locator("[data-map-list=havenwood]").click();
  await page.locator("a.brand").click();
  await page.waitForURL(origin + "/");
  await navigationSettled(page);
  await page.goBack();
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  assert.equal(
    await page.locator("[data-region-title]").innerText(),
    "Havenwood",
  );
  await page.goForward();
  await page.waitForURL(origin + "/");
  await navigationSettled(page);
  await page.goBack();
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  await page.locator("[data-close-panel]").click();
  await page.locator("a.brand").click();
  await page.waitForURL(origin + "/");
  await navigationSettled(page);
  await page.goBack();
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  assert.ok(!(await panel.isVisible()));
  record(
    "Repeat mount, cumulative drag, offscreen focus, hidden-zone focus and cross-page history",
  );
  mobile = await browser.newPage({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
  });
  mobile.on("pageerror", (e) => {
    errors.push(e.message);
    console.error(
      "Mobile error after " + results.at(-1) + " at " + mobile.url(),
      e.stack,
    );
  });
  await mobile.goto(origin + "/world/", { waitUntil: "networkidle" });
  await mobile.locator("[data-world-map][data-ready=true]").waitFor();
  assert.ok(
    await mobile.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  assert.equal(
    await mobile.locator(filterControls).count(),
    0,
    "Mobile map has no filter controls",
  );
  assert.equal(await mobile.locator("[data-pin]:visible").count(), 24);
  const firstStage = await mobile.locator("[data-map-stage]").boundingBox();
  assert.ok(
    firstStage.y >= 0 && firstStage.y + firstStage.height < 844,
    "Whole mobile map should fit above the fold",
  );
  assert.ok(
    Math.abs(firstStage.width / firstStage.height - 4 / 3) < 0.02,
    "Mobile stage must fit the 4:3 painting",
  );
  await mobile
    .locator("[data-painting] img")
    .first()
    .evaluate(async (img) => {
      await img.decode();
    });
  for (const id of [
    "havenwood",
    "aethelburg",
    "osnis",
    "colossus",
    "rustwater",
    "sylvandell",
    "shifting-wastes",
  ])
    assert.ok(
      await mobile.locator(`[data-pin="${id}"] .wm-pin-label`).isVisible(),
      id + " needs a world-view label",
    );
  const labels = await mobile
    .locator(".wm-pin-label:visible")
    .evaluateAll((nodes) =>
      nodes.map((n) => n.getBoundingClientRect().toJSON()),
    );
  const dots = await mobile
    .locator("[data-pin]:not([hidden]) .wm-dot")
    .evaluateAll((nodes) =>
      nodes.map((n) => n.getBoundingClientRect().toJSON()),
    );
  const intersects = (a, b) =>
    a.x < b.x + b.width &&
    a.x + a.width > b.x &&
    a.y < b.y + b.height &&
    a.y + a.height > b.y;
  for (let i = 0; i < labels.length; i++) {
    assert.ok(
      !labels.slice(i + 1).some((l) => intersects(labels[i], l)),
      "Mobile labels must not overlap",
    );
    assert.ok(
      !dots.some((d) => intersects(labels[i], d)),
      "Mobile labels must clear every pin",
    );
  }
  const overviewGeometry = await mobile
    .locator("[data-overview-label]")
    .evaluateAll((nodes) =>
      nodes.map((n) => {
        const label = n.querySelector(".wm-pin-label").getBoundingClientRect();
        const dot = n.querySelector(".wm-dot").getBoundingClientRect();
        const x = dot.x + dot.width / 2,
          y = dot.y + dot.height / 2;
        return {
          id: n.dataset.pin,
          label: label.toJSON(),
          distance: Math.hypot(
            x - Math.max(label.left, Math.min(x, label.right)),
            y - Math.max(label.top, Math.min(y, label.bottom)),
          ),
        };
      }),
    );
  const mapControls = await mobile
    .locator(".wm-controls, [data-zoom-label]")
    .evaluateAll((nodes) =>
      nodes.map((n) => n.getBoundingClientRect().toJSON()),
    );
  for (const entry of overviewGeometry) {
    assert.ok(
      entry.distance <= 60,
      entry.id + ": overview label must stay near its pin",
    );
    assert.ok(
      entry.label.x >= firstStage.x &&
        entry.label.y >= firstStage.y &&
        entry.label.right <= firstStage.x + firstStage.width &&
        entry.label.bottom <= firstStage.y + firstStage.height,
      entry.id + ": label must stay within the stage",
    );
    assert.ok(
      !mapControls.some((control) => intersects(entry.label, control)),
      entry.id + ": label must clear map controls",
    );
  }
  await creditClear(mobile);
  await pageShot(mobile, "mobile-world.png");
  await mobile
    .locator("[data-map-stage]")
    .screenshot({ path: join(out, "mobile-map-detail.png") });
  // Direct touch selection must bring the newly expanded sheet into view.
  await mobile.locator("[data-pin=colossus] .wm-dot").tap();
  await mobile.waitForTimeout(700);
  assert.equal(
    await mobile.locator("[data-region-title]").innerText(),
    "The Weeping Colossus",
  );
  const tappedSheet = await mobile.locator("[data-panel]").boundingBox();
  assert.ok(
    tappedSheet.y >= 0 && tappedSheet.y + tappedSheet.height <= 844,
    "Pin tap must show the sheet in the viewport",
  );
  const scrollWithSheet = await mobile.evaluate(() => scrollY);
  await mobile.locator("[data-pin=hush] .wm-dot").tap();
  await mobile.waitForTimeout(700);
  assert.equal(
    await mobile.locator("[data-region-title]").innerText(),
    "The Hush",
  );
  assert.ok(
    Math.abs((await mobile.evaluate(() => scrollY)) - scrollWithSheet) <= 1,
    "Selecting another mobile area must keep the visible stage in place",
  );
  await mobile.keyboard.press("Escape");
  await mobile.locator("[data-fit]").click();
  const controlsBeforeZoom = await mobile.locator(".wm-controls").boundingBox();
  await mobile.locator("[data-zoom-in]").tap();
  await mobile.locator("[data-zoom-in]").tap();
  const controlsAfterZoom = await mobile.locator(".wm-controls").boundingBox();
  assert.ok(
    Math.abs(controlsBeforeZoom.x - controlsAfterZoom.x) < 1 &&
      Math.abs(controlsBeforeZoom.y - controlsAfterZoom.y) < 1,
    "Zoom controls must stay put across consecutive taps",
  );
  await mobile.locator("[data-fit]").click();
  await mobile.locator("[data-map-list=kesler-pi]").click();
  await mobile.waitForTimeout(600);
  const mobilePanel = mobile.locator("[data-panel]");
  await captionStacks(mobilePanel);
  await creditClear(mobile);
  assert.match(
    await mobilePanel
      .locator(".wm-art-button")
      .nth(1)
      .locator("img")
      .getAttribute("src"),
    /r96-kesler-pi-dark-hulk/,
  );
  await mobile.locator("[data-map-stage]").scrollIntoViewIfNeeded();
  await pageShot(mobile, "mobile-kesler.png");
  await mobilePanel.evaluate((n) => {
    n.scrollTop = 350;
  });
  await pageShot(mobile, "mobile-captions.png");
  await mobilePanel.evaluate((n) => {
    n.scrollTop = 0;
  });
  await mobilePanel.locator(".wm-art-button").nth(1).click();
  await mobile.waitForTimeout(300);
  await pageShot(mobile, "mobile-lightbox.png");
  await mobile.keyboard.press("Escape");
  record(
    "Credit in page flow; unfiltered mobile world; 4:3 stage above fold; non-overlapping overview labels; r96 Kesler Pi comparison pair; stacked captions",
  );
  for (const id of ["havenwood", "white-lamps", "sylvandell"]) {
    await mobile.locator(`[data-map-list="${id}"]`).click();
    await mobile.waitForTimeout(600);
    const pin = await mobile.locator(`[data-pin="${id}"]`).boundingBox(),
      sheet = await mobile.locator("[data-panel]").boundingBox();
    assert.ok(
      pin.y + pin.height / 2 < sheet.y,
      `${id}: selected marker must stay above mobile sheet`,
    );
  }
  await mobile.locator("[data-map-list=havenwood]").click();
  await mobile.waitForTimeout(500);
  await creditClear(mobile);
  await mobile.locator("[data-map-stage]").scrollIntoViewIfNeeded();
  await pageShot(mobile, "mobile-havenwood.png");
  await mobile.keyboard.press("Escape");
  await mobile.locator("[data-fit]").click();
  const touch = await mobile.context().newCDPSession(mobile);
  await mobile.locator("[data-map-stage]").scrollIntoViewIfNeeded();
  const box = await mobile.locator("[data-map-stage]").boundingBox();
  const point = (x, y, id) => ({ x: box.x + x, y: box.y + y, id });
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchStart",
    touchPoints: [point(110, 120, 1), point(210, 120, 2)],
  });
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchMove",
    touchPoints: [point(65, 110, 1), point(265, 130, 2)],
  });
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchEnd",
    touchPoints: [],
  });
  assert.ok(
    Number(await mobile.locator("[data-map-stage]").getAttribute("data-zoom")) >
      1.3,
    "Actual two-finger pinch must zoom",
  );
  const priorStyle = await mobile
    .locator("[data-painting]")
    .getAttribute("style");
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchStart",
    touchPoints: [point(100, 160, 1)],
  });
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchMove",
    touchPoints: [point(155, 205, 1)],
  });
  await touch.send("Input.dispatchTouchEvent", {
    type: "touchEnd",
    touchPoints: [],
  });
  assert.notEqual(
    await mobile.locator("[data-painting]").getAttribute("style"),
    priorStyle,
  );
  await touch.detach();
  record(
    "390px reflow, edge-region sheet clearance, real touch pinch and one-finger drag",
  );
  for (const [p, size] of [
    [page, "desktop"],
    [mobile, "mobile"],
  ]) {
    await creditClear(p);
    await p.locator(".creator-credit").scrollIntoViewIfNeeded();
    await pageShot(p, size + "-credit.png");
  }
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(origin + "/world/#map-z-held");
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  assert.equal(
    await page.locator("[data-region-title]").innerText(),
    "Held Breath",
  );
  assert.ok(Number(await stage.getAttribute("data-zoom")) >= 6);
  record("Reduced-motion deep link");
  await page.goto(origin + "/");
  assert.equal(
    await page
      .locator(".creator-credit")
      .evaluate((n) => getComputedStyle(n).position),
    "fixed",
  );
  await page.locator('a[href="/world/"]').first().click();
  await page.locator("[data-world-map][data-ready=true]").waitFor();
  await navigationSettled(page);
  await creditClear(page);
  await page.locator("[data-map-list=hush]").click();
  assert.equal(
    await page.locator("[data-region-title]").innerText(),
    "The Hush",
  );
  record("Astro page navigation unmount/remount");
  const plain = await browser.newPage({ javaScriptEnabled: false });
  await plain.goto(origin + "/world/");
  assert.ok(
    await plain
      .locator("noscript")
      .getByRole("heading", { name: "Osnis", exact: true })
      .isVisible(),
  );
  assert.equal(
    await plain.locator("[data-pin=havenwood]").getAttribute("id"),
    "map-havenwood",
  );
  record("No-JavaScript region/art guide");
  assert.deepEqual(errors, [], "Browser errors");
  console.log(
    `World map PASS: ${results.length} interaction groups; 30 coordinate records; ${checked.size} art files.`,
  );
} catch (error) {
  console.error(error.stack ?? error);
  if (mobile)
    await mobile
      .screenshot({ path: join(out, "failure-mobile.png") })
      .catch(() => {});
  if (page)
    await page
      .screenshot({ path: join(out, "failure.png"), fullPage: true })
      .catch(() => {});
  throw error;
} finally {
  await browser?.close();
  await driver?.close();
  await server?.stop();
  let exited = !pid;
  try {
    if (pid) process.kill(pid, 0);
  } catch (e) {
    if (e.code === "ESRCH") exited = true;
    else throw e;
  }
  await writeFile(
    join(out, "world-map-test-result.json"),
    JSON.stringify(
      {
        results,
        errors,
        browserPid: pid,
        browserExited: exited,
        previewStopped: true,
      },
      null,
      2,
    ) + "\n",
  );
  assert.ok(exited, "Task-owned browser did not exit");
}
