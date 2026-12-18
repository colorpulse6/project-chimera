# Painted world map

Implementation of the map design approved on 17 December 2026, approved for site publication by Nic on 18 December ("lets build and deploy"). The top of `/world/` uses `WorldMap.astro`; the old `Chart.astro` and `atlas.ts` remain available while Nic decides whether to show the old distance chart lower down.

`world.json` holds the v3 base image and main-region order. Each file in `regions/` holds one region or Osnis zone. Coordinates use the approved 1600 × 1200 grid. Zone records have `parent: "osnis"` and appear above 3.2× zoom. Marker status and canon/idea/proposal basis are separate fields.

`approved: true` on art means selected under the build brief. The publication authority for this reviewed set is Nic's 18 December site deployment request; the flag alone does not grant permission to publish future art. It does not mean final painting-match acceptance, Nic's play acceptance, or canon adoption. Internal game captures carry checkpoint caveats in the detail panel. Hush twilight pictures are concepts; Hanging Sea, Archive Forest and Colossus captures are horizon views.

See [ASSETS.md](./ASSETS.md) for all 30 records and their exact source assets. `tools/world-map-assets.json` is the reproducible source selection. Source images remain untouched. Web copies live in `public/media/world-map/`, deduplicated by source checksum.

```sh
node tools/prep-world-map.mjs --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-v3-20261217'
npm run check
npm run build
npm test
npm run test:world-map -- --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-v3-20261217'
```

The map uses a small first-paint image and loads the full 4096 px image only after zoom. Pin positions stay fixed to the painting. Labels move into clear space when crowded; on mobile, the whole-world view shows seven spaced overview labels. Optional `mobileLabel` values supply short region names without changing pin coordinates or canon fields. More place labels appear on zoom. Overview labels keep the identity and idea/proposal basis of their own region pin. Mobile zoom controls stay in the same corner when zoom changes; opening a region scrolls its bottom sheet into view. All regions, including ideas and proposals, stay visible. The overview stage fits the 4:3 painting; opening a region expands the stage for its bottom sheet. The creator credit stays in the page footer flow on `/world/`. Every region remains in the keyboard-accessible list. Without JavaScript, the guide lists the regions and their art links.

Controls: drag or arrow keys to pan; wheel, pinch, buttons or +/− to zoom; Fit returns to the whole map. Choose a marker/list item to open details. Tabs have arrow/Home/End navigation. Escape closes the lightbox or panel and returns focus. Region URLs use `#map-<id>` and work with browser back/forward. Server-rendered pin IDs preserve static fragment links. Once the controller mounts, pin IDs use `wm-pin-<id>` so updating a region URL does not trigger a native browser jump to the moving pin. Mobile selection scrolls only enough to reveal a sheet that is outside the viewport. Reduced motion skips the glide.

The browser test checks all 30 coordinates, asset files, all 24 panels and counts, status notes, comparisons, marker clicks/dragging, unfiltered visibility, keyboard/wheel zoom, actual touch pinch/drag, mobile sheet clearance, deep links, Osnis zones, focus restoration, Astro navigation, no-JavaScript fallback and browser cleanup. It also checks the Dec 11 Kai hero, stacked thumbnail captions, mobile overview labels and absence of map filters, 4:3 stage, and credit clearance. It saves desktop/mobile screenshots and a small result receipt to the external evidence directory.

Open design decisions: old chart placement; Rustwater's legacy Aethelgard notes versus the approved Ferrus Magna map pin. The reviewed Osnis/Hush/canal art is included under the 18 December site deployment approval, with its concept/proposal labels retained. This implementation follows the approved pin table. Nothing here changes the game or its release download.
