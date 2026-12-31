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

Open design decision: old chart placement. Rustwater stays on Ferrus Magna, as confirmed by Nic's 18 December Molten Stopped Foundry update. The reviewed Osnis/Hush/canal art is included under the 18 December site deployment approval, with its concept/proposal labels retained. This implementation follows the approved pin table. Nothing here changes the game or its release download.

## 18 December local art refresh

The north-east continent (name TBD), inhabited by the White Lamps, and Sylvandell/Krystallos now follow their locked canon cards. Their ten new paintings were reviewed locally and approved for publication by Nic on 18 December ("publish it"). `approvedArtUpdate` in the asset manifest records that authority. The region concepts are canon and unbuilt; environment concept art does not imply final art/game acceptance. Whisperwind, the golden-mountain base painting, and the historical four-regions crop files are preserved.

Refresh only these regions without rewriting the base map or unrelated records:

```sh
node tools/prep-world-map.mjs --regions white-lamps,sylvandell,krystallos --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-art-update-20261218'
```

## 18 December local Ferrus Magna refresh

Neo-Veridia and Rustwater now follow the locked Molten Stopped Foundry revision in `canon/ferrus-magna/card.md`. FM2-V02 leads Neo-Veridia; FM2-V03 leads Rustwater. Both also show the FM2-V01 continent view and FM2-V04 citizens/Correction scene. These four paintings retain canon/unbuilt labels and were approved for publication by Nic on 18 December ("publish it"). Prior art files remain as history. The base painting, map behaviour and other regions are unchanged.

```sh
node tools/prep-world-map.mjs --regions neo-veridia,rustwater --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-ferrus-art-20261218'
```

## 18 December local Keepers’ Cove v3 refresh

The Keepers’ Cove panel now leads with Nic’s locked WS3-V01 causeway painting, followed by WS3-V02 square, WS3-V03 dress-form amphitheater and WS3-V04 prophecy dome. Locked v3 details follow `canon/waiting-settlement/card.md` and Nic’s 18 December decision. All four paintings and revised copy were approved for publication by Nic on 18 December ("publish it"). The three distinct 8 December WS-A studies follow as clearly captioned earlier history; they are not the superseded 18 December WS-/WS2- sets, which are excluded. Both existing in-game records and the Concept vs. in-game pair remain. The built status describes the existing settlement; a panel notice explains that the older game captures do not establish a v3 rebuild or acceptance. Pin identity, placement, continent, act and base painting are unchanged.

```sh
node tools/prep-world-map.mjs --regions cove --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-waiting-settlement-art-20261218'
```

## 18 December local Shadow Country refresh

The Shadow Country panel now leads with SC-V01–04, the cooler silver-daylight scene and Shade-Keeper pass locked by Nic on 18 December in `canon/shadow-country/card.md`. It replaces the pending-twilight copy. The earlier locked v3 vista follows as clearly labelled history, with its warmer palette superseded by this pass. The older `03-the-shadow-country` study is omitted from this gallery because it predates the retained v3 target; its source and generated files remain intact. Both existing game captures and the Concept vs. in-game pair remain. The partial status describes those earlier checkpoints; the panel note makes clear that they do not show the new scenes or Shade-Keepers. Pin identity, placement, continent, act, base painting and every other region are unchanged.

Nic approved publication of this reviewed set on 20 December ("psuh deploy etc"). `approvedShadowUpdate` records that authority separately from concept-art and game acceptance.

```sh
node tools/prep-world-map.mjs --regions shadow --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-shadow-country-art-20261218'
```

## 20 December world milestone record

Nic first requested a local-only r29–r35 update, then approved commit, push and site deployment after review on 20 December ("psuh deploy etc"). `checkpoint.ts` records the verified 65 loaded regions from r32 onward and the 16 travel-menu hubs retained through r35. These counts are separate from the 24 painting pins and six Osnis zone proposals. No base-map repaint, pin move, menu filter or selection behavior change is made.

The map adds recent studies from `fresh-game/art/` and full-resolution game captures from the r29–r35 receipts. `approvedDec20Update` records the reviewed set and its publication authority. `captureNote` shows a checkpoint caveat above every gallery tab where the distinction is important. Osnis, Sylvandell and the White Lamps continent now have partial scene prototypes; Krystallos remains unbuilt. Neo-Veridia remains unbuilt: its panel identifies the wider Ferrus Magna game prototypes separately from the locked city. Garden Citadel studies do not revise molten-foundry canon.

New record media is reproducible with `tools/prep_media.py --world-dec20` and `tools/dec20-media.json`. The original r34/r35 boards remain untouched; their original game frames supply the web images. `tools/record-watch.json` stores the explicit approval under `approved_site_update`; its cursor advances to the r35 capture manifest time, without implying game acceptance. Public downloads and release metadata are unchanged.

```sh
node tools/prep-world-map.mjs --regions havenwood,cove,aethelburg,neo-veridia,rustwater,white-lamps,sylvandell,long-road,high-pass,osnis --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/dec20-world-milestones-20261220'
```

The old radar-chart placement remains undecided. Rustwater stays on Ferrus Magna. Whisperwind and the locked base painting are untouched. The approval covers this reviewed site set only, not future art or a new game package.

## 30 December local r96 refresh

Prepared for Nic’s review on a separate local branch; not approved for publication. Havenwood, Aethelburg and Kesler Pi lead their Concept vs. in-game comparisons with the r96 target paintings and matching r96 game captures. Kesler Pi now describes the dark, self-contained, half-buried hulk with direct entry. The Salt Road gains the approach to that entrance. The standalone r96 region captures were no longer available; clean crops from the lossless board are stored under `src/assets/media/r96-*.png` and also supply the linked place records. See [ASSETS.md](./ASSETS.md). Many older original sources are no longer on the external drive, so this refresh generated only the new web images and preserved existing ones.
