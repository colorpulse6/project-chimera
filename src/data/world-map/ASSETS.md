# World map asset inventory

Map selection, 17 December 2026; site publication approved by Nic on 18 December ("lets build and deploy"). Source art is copied, never moved or modified. `approved` means selected for this reviewed set, not final art/game/play acceptance or canon adoption. Future art needs separate publication approval. The White Lamps, Sylvandell, Krystallos, Neo-Veridia, Rustwater and Keepers’ Cove additions on 18 December were approved for publication by Nic on 18 December ("publish it").

The Shadow Country SC-V01–04 refresh was approved for site publication by Nic on 20 December ("psuh deploy etc"); see `approvedShadowUpdate` in the manifest.

Nic approved the reviewed 20 December r29–r35 site refresh for commit, push and deployment ("psuh deploy etc"). `approvedDec20Update` records this scope. It adds 32 fresh concept studies and 20 full-resolution internal editor-game captures (1600 × 900), using original frames behind the supplied r34/r35 boards rather than board crops. Recent studies are not new canon locks. Neo-Veridia’s Garden Citadel study differs from its locked Molten Stopped Foundry canon; the latter remains primary. Ferrus game images are continent prototypes, not proof that Neo-Veridia or Rustwater is built.

The 30 December r96 refresh is local review only; `r96LocalUpdate` in the manifest records that scope. Its standalone region captures are no longer available, so seven clean game frames were extracted from the lossless `evidence/r96-painting-match-20261230/BOARD-R96.png`, excluding all labels, borders and padding. The extracted PNGs are stored in `src/assets/media/`; manifest entries retain the board checksum and crop coordinates. Superseded game views were removed from the Havenwood, Aethelburg and Kesler Pi panels, including all earlier Kesler Pi game captures. Their previously generated web files remain as history, as with earlier refreshes.

Roots: `project` = Chimera repo; `site` = site repo; `drive` = staged `Freelance/.coop-shots/world-map-design/drive-art`; `evidence` = external `Chimera/evidence/round6`. Exact source paths, captions and generated checksums are retained in `tools/world-map-assets.json` and the region JSON records.

Base: `project/fresh-game/concepts/2026-12-17-world-map/candidates/WM-A1-world-base-map-v3.png` (4096 × 3072), SHA-256 `3c40bc4c6864231e11a5964135d9c5bf9b848cbb7821a33f016dad59c9473819`. Web preview 1200 px, zoom image 4096 px.

220 region selections from 208 unique sources. Each source has a 720 px thumbnail and a lightbox copy at up to 2048 px without enlargement. The map and art files, including retained history, occupy about 54.7 MiB. Initial map request is about 198 KB; the 1.6 MB full map loads after zoom passes 1.3×. Gallery art loads when its panel opens.

## Havenwood (`havenwood`)

10 concept / 19 in-game. built; canon.

- **concept**: `project/canon/havenwood-town/art/havenwood-town-v3.png` — Havenwood, v3 painting
- **concept**: `project/fresh-game/art/havenwood-deep-v1/HW-V01-artisan-lane-workshops.png` — Artisan Lane and workshops; 20 Dec concept study
- **concept**: `project/fresh-game/art/havenwood-deep-v1/HW-V02-meadow-shrine-overlook.png` — Meadow Shrine Overlook; 20 Dec concept study
- **concept**: `project/fresh-game/art/havenwood-deep-v1/HW-V03-village-bakery-hearth-interior.png` — Village bakery and hearth interior; 20 Dec concept study
- **concept**: `project/fresh-game/art/havenwood-deep-v1/HW-V04-golden-hour-mill-stream-bridge.png` — Mill stream bridge at golden hour; 20 Dec concept study
- **concept**: `site/src/assets/media/painting-courtyard-concept.jpg` — The Havenwood courtyard, concept painting
- **concept**: `project/fresh-game/concepts/2026-12-17-havenwood-canal-quarter/01-canal-market-establishing.png` — Canal market, establishing candidate
- **concept**: `project/fresh-game/concepts/2026-12-17-havenwood-canal-quarter/02-bridge-street-market-eyelevel.png` — Bridge street market, candidate
- **concept**: `project/fresh-game/concepts/2026-12-17-havenwood-canal-quarter/03-canal-toll-gate-lock.png` — Canal toll gate and lock, candidate
- **concept**: `project/docs/concepts/2026-09-06-havenwood-3d-direction.png` — Havenwood, earlier 3D direction
- **in-game**: `site/src/assets/media/r96-havenwood-square-well.png` — Havenwood square well and marigold flowerbeds; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `site/src/assets/media/r96-havenwood-square-overview.png` — Havenwood square above the bay and harbour market; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00006.png` — Havenwood Pack 3, Artisan Lane; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00009.png` — Havenwood Pack 3, Meadow Shrine Overlook; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r34-harbour-water-market-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00001.png` — Flat Harbour Water Market, canal islands and bridges; 20 Dec r34 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r34-harbour-water-market-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00002.png` — Trimmed North High Spans above the harbour market; 20 Dec r34 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `site/src/assets/media/harbour-kai.jpg` — Kai on the harbour quay
- **in-game**: `evidence/r13-weather-daynight-20261217/run-r13b/daynight-user/Saved/Screenshots/MacEditor/HighresScreenshot00000.png` — Trail arch at rose-gold dawn, 05:55; 17 Dec r13 (editor-game capture)
- **in-game**: `evidence/r13-weather-daynight-20261217/run-r13b/daynight-user/Saved/Screenshots/MacEditor/HighresScreenshot00001.png` — Havenwood Gate Veranda at sunset; 17 Dec r13 (editor-game capture)
- **in-game**: `evidence/r13-weather-daynight-20261217/run-r13b/daynight-user/Saved/Screenshots/MacEditor/HighresScreenshot00002.png` — Moonlit night with stars; 17 Dec r13 (editor-game capture)
- **in-game**: `evidence/r13-weather-daynight-20261217/run-r13b/daynight-user/Saved/Screenshots/MacEditor/HighresScreenshot00003.png` — Harbour in rain; 17 Dec r13 (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00000.png` — Rain across the veranda; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00001.png` — Veranda at night in rain; lanterns remain dim; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00002.png` — Valley stairs in afternoon light; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00003.png` — Trail arch and coastal viaduct by day; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00004.png` — Coastal viaduct at sunset; rough road finish; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r14-morrowind-rain-road-20261217/run-r14c/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00005.png` — Trail arch at night; lanterns remain dim; 17 Dec r14c (editor-game capture)
- **in-game**: `evidence/r15-world-pop-20261217/run-r15d/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00000.png` — Courtyard at indigo night; windows still dark; 17 Dec r15d (editor-game capture)
- **in-game**: `evidence/r15-world-pop-20261217/run-r15d/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00005.png` — Veranda caravan camp; 17 Dec r15d (editor-game capture)

## Lumina Estate (`lumina`)

5 concept / 2 in-game. partial; canon.

- **concept**: `project/studies/painted-slice/world-design/town/lumina-garden.png` — Lumina’s still garden, concept painting
- **concept**: `project/studies/painted-slice/world-design/town/lumina-garden-v1.png` — Lumina garden, earlier painting
- **concept**: `project/fresh-game/briefs/2026-10-22-scale-up/estate/estate-approach-a.png` — Estate approach, concept A
- **concept**: `project/fresh-game/briefs/2026-10-22-scale-up/estate/estate-approach-b.png` — Estate approach, concept B
- **concept**: `project/fresh-game/briefs/2026-10-22-scale-up/estate/estate-approach-c.png` — Estate approach, concept C
- **in-game**: `site/src/assets/media/garden-kai.jpg` — Kai on the garden terrace
- **in-game**: `site/src/assets/media/estate-gate-kai.jpg` — Kai at the estate gate

## The Spillway (`spillway`)

11 concept / 0 in-game. idea; idea.

- **concept**: `drive/spillway/01-establishing-stacked-bowl.jpg` — Spillway idea, not canon: 01 establishing stacked bowl
- **concept**: `drive/spillway/01-alt-establishing-rooftops.jpg` — Spillway idea, not canon: 01 alt establishing rooftops
- **concept**: `drive/spillway/02-street-crush.jpg` — Spillway idea, not canon: 02 street crush
- **concept**: `drive/spillway/02-alt-street-with-rats.jpg` — Spillway idea, not canon: 02 alt street with rats
- **concept**: `drive/spillway/03-the-source-well.jpg` — Spillway idea, not canon: 03 the source well
- **concept**: `drive/spillway/04-market.jpg` — Spillway idea, not canon: 04 market
- **concept**: `drive/spillway/r2-01-night-bowl.jpg` — Spillway idea, not canon: r2 01 night bowl
- **concept**: `drive/spillway/r2-02-rat-king-knot.jpg` — Spillway idea, not canon: r2 02 rat king knot
- **concept**: `drive/spillway/r2-03-fused-doorway.jpg` — Spillway idea, not canon: r2 03 fused doorway
- **concept**: `drive/spillway/r2-04-feeding-cellar.jpg` — Spillway idea, not canon: r2 04 feeding cellar
- **concept**: `drive/spillway/r2-05-birth-pit.jpg` — Spillway idea, not canon: r2 05 birth pit

## Keepers’ Cove (`cove`)

11 concept / 4 in-game. built; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-waiting-settlement-v3/candidates/WS3-V01-distance.png` — Keepers’ Cove v3, listening towers and stringed ring across the causeway; locked concept hero
- **concept**: `project/fresh-game/concepts/2026-12-18-waiting-settlement-v3/candidates/WS3-V02-square-from-gate.png` — Keepers’ Cove v3, linen headwear, steaming table and child/adult waiting chairs; locked square concept
- **concept**: `project/fresh-game/concepts/2026-12-18-waiting-settlement-v3/candidates/WS3-V03-tailored-clothes.png` — Keepers’ Cove v3, graduated dress forms tailored ahead for Kai; locked tailor-tower concept
- **concept**: `project/fresh-game/concepts/2026-12-18-waiting-settlement-v3/candidates/WS3-V04-scriptures-and-keepers.png` — Keepers’ Cove v3, honeycomb prophecy dome and four-colour cords pulling a plumb-bob off-centre; locked hall concept
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/waiting-settlement/WS-A1-causeway.png` — Earlier history: WS-A1-causeway; 8 Dec 2026 causeway study, predating the locked v3 design
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/waiting-settlement/WS-A2-causeway.png` — Earlier history: WS-A2-causeway; 8 Dec 2026 causeway study, predating the locked v3 design
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/waiting-settlement/WS-A3-causeway-wide.png` — Earlier history: WS-A3-causeway-wide; 8 Dec 2026 causeway study, predating the locked v3 design
- **concept**: `project/fresh-game/art/keepers-cove-deep-v1/KC-V01-smugglers-tide-caves-mouth.png` — Smugglers’ Tide Caves, sea-arch approach; 20 Dec concept study
- **concept**: `project/fresh-game/art/keepers-cove-deep-v1/KC-V02-smugglers-tide-cave-grotto.png` — Smugglers’ Tide Cave grotto interior; 20 Dec concept study
- **concept**: `project/fresh-game/art/keepers-cove-deep-v1/KC-V03-lantern-pier-dusk-golden-hour.png` — Lantern Pier at dusk; 20 Dec concept study
- **concept**: `project/fresh-game/art/keepers-cove-deep-v1/KC-V04-sea-cliff-signal-watchtower.png` — Sea-cliff signal watchtower; 20 Dec concept study
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00012.png` — Keepers’ Cove, pier and limestone cliffs; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00017.png` — Kai on the Cove cliff path to the signal beacon; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `site/src/assets/media/cove-dec12-square.jpg` — Keepers’ Cove square; 12 Dec internal build
- **in-game**: `site/src/assets/media/combined-dec14-laundry.jpg` — Laundry beside a cottage door; internal build

## The Long Road (`long-road`)

7 concept / 6 in-game. built; canon.

- **concept**: `project/canon/long-road/art/long-road-v3.png` — long road v3, concept painting
- **concept**: `project/canon/long-road/art/01-the-long-road.png` — 01 the long road, concept painting
- **concept**: `project/canon/long-road/art/01-the-river-crossing.png` — 01 the river crossing, concept painting
- **concept**: `project/canon/long-road/art/02-the-hidden-hollow.png` — 02 the hidden hollow, concept painting
- **concept**: `project/canon/long-road/art/03-beneath-the-ring.png` — 03 beneath the ring, concept painting
- **concept**: `project/canon/long-road/art/04-the-roadside-repair-v1.png` — 04 the roadside repair v1, concept painting
- **concept**: `project/canon/long-road/art/04-the-roadside-repair-v2.png` — 04 the roadside repair v2, concept painting
- **in-game**: `evidence/r34-harbour-water-market-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00014.png` — Kai at the market’s South Toll Arch Gatehouse; 20 Dec r34 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r34-harbour-water-market-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00016.png` — Kai at the Mid-Bay Tide Marker Waystation; 20 Dec r34 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `site/src/assets/media/longroad6-river.jpg` — Long Road: river
- **in-game**: `site/src/assets/media/longroad6-arrival.jpg` — Long Road: arrival
- **in-game**: `site/src/assets/media/longroad6-hollow.jpg` — Long Road: hollow
- **in-game**: `site/src/assets/media/longroad6-repair.jpg` — Long Road: repair

## The High Pass (`high-pass`)

6 concept / 5 in-game. built; canon.

- **concept**: `project/canon/high-pass/art/high-pass-v3.png` — high pass v3, concept painting
- **concept**: `project/canon/high-pass/art/02-the-high-pass.png` — 02 the high pass, concept painting
- **concept**: `project/canon/high-pass/art/route/route-01-cove-farms.jpg` — route 01 cove farms, route painting
- **concept**: `project/canon/high-pass/art/route/route-02-ridge-road.jpg` — route 02 ridge road, route painting
- **concept**: `project/canon/high-pass/art/route/route-03-lakeshore.jpg` — route 03 lakeshore, route painting
- **concept**: `project/canon/high-pass/art/route/route-04-final-climb.jpg` — route 04 final climb, route painting
- **in-game**: `evidence/r29-impostors-continental-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00000.png` — High Pass, Gateway Massif arch overlook; 20 Dec r29 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `site/src/assets/media/par14-highpass-lake.jpg` — Kai and Rex beside the High Pass lake and arch
- **in-game**: `site/src/assets/media/olive-nov22-clear-lake.jpg` — Clear lake view; 22 Nov
- **in-game**: `site/src/assets/media/r12-dec17-climb.jpg` — Grounded mountain climb; 17 Dec r12
- **in-game**: `evidence/world-polish-20261211/run-r5/shots-user/Saved/Screenshots/MacEditor/HighresScreenshot00008.png` — Lakeshore dock; 11 Dec editor-game capture

## Opening desert (`desert`)

2 concept / 2 in-game. built; canon.

- **concept**: `project/backgrounds/desert_wastes.png` — Older desert illustration; not a dedicated Opening desert painting
- **concept**: `project/characters/desert_plateau.png` — Older desert plateau illustration; not a dedicated Opening desert painting
- **in-game**: `site/src/assets/media/desert-arrival.jpg` — Opening desert arrival
- **in-game**: `site/src/assets/media/par12-desert-arrival.jpg` — Opening desert arrival (par12)

## The Salt Road (`salt-road`)

5 concept / 3 in-game. partial; canon.

- **concept**: `project/canon/salt-road/art/salt-road-v3.png` — salt road v3, concept painting
- **concept**: `project/canon/salt-road/art/04-the-salt-road.png` — 04 the salt road, concept painting
- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/C1-salt-road-walkup.png` — Salt Road walkup C1, concept candidate
- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/C2-salt-road-walkup.png` — Salt Road walkup C2, concept candidate
- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/C3-salt-road-walkup.png` — Salt Road walkup C3, concept candidate
- **in-game**: `site/src/assets/media/salt-road-cp2-spurs.jpg` — Salt Road trail with buried hull spurs
- **in-game**: `evidence/r15-world-pop-20261217/run-r15d/visual-user/Saved/Screenshots/MacEditor/HighresScreenshot00004.png` — Silent Guard on the salt flats; 17 Dec r15d editor-game capture
- **in-game**: `site/src/assets/media/r96-kesler-pi-salt-road-approach.png` — End of the Salt Road, facing the Kesler Pi hull and its entrance; 30 Dec r96 internal editor-game checkpoint

## Kesler Pi (`kesler-pi`)

11 concept / 3 in-game. partial; canon.

- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/A12-city-exterior.png` — Kesler Pi, A12 city exterior; Nic’s pick, 5 Nov
- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/A1-city-exterior.png` — A1 city exterior, concept candidate
- **concept**: `project/fresh-game/concepts/2026-11-04-round-1-desert/candidates/B1-deck-market.png` — B1 deck market, concept candidate
- **concept**: `project/fresh-game/concepts/2026-10-25-desert-corsairs/01-desert-dreadnought-city.png` — 01 desert dreadnought city, earlier concept
- **concept**: `project/fresh-game/concepts/2026-10-25-desert-corsairs/02-the-bilge-undercity.png` — 02 the bilge undercity, earlier concept
- **concept**: `project/fresh-game/concepts/2026-11-05-round-2-salt-road-exterior/KP-E2-spurs-ref.png` — KP-E2-spurs-ref, exterior concept reference
- **concept**: `project/fresh-game/concepts/2026-11-05-round-2-salt-road-exterior/KP-E3-threshold-ref.png` — KP-E3-threshold-ref, exterior concept reference
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/kesler-pi/KP-I1-threshold-stack.png` — KP-I1-threshold-stack, interior concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/kesler-pi/KP-I2-bilge-descent.png` — KP-I2-bilge-descent, interior concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-11-round-6-art/cities/DPC-01.png` — DPC-01, city concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-11-round-6-art/cities/DPC-02.png` — DPC-02, city concept candidate
- **in-game**: `site/src/assets/media/r96-kesler-pi-dark-hulk.png` — Kesler Pi, a dark mechanical hulk half buried in dunes; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `site/src/assets/media/r96-kesler-pi-salt-road-approach.png` — End of the Salt Road, facing the Kesler Pi hull and its entrance; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `site/src/assets/media/r96-kesler-pi-direct-entry.png` — Kesler Pi entrance, opening directly into the hull; 30 Dec r96 internal editor-game checkpoint

## Zephyr (`zephyr`)

1 concept / 0 in-game. unbuilt; proposal.

- **concept**: `drive/four-regions/crops/four-regions-shifting-wastes-zephyr.png` — Early four-regions panel: Shifting Wastes / Zephyr; shared concept, not a dedicated set

## Aethelburg (`aethelburg`)

10 concept / 4 in-game. partial; canon.

- **concept**: `project/art/aethelburg-v2/AB-V01-grand-skyline.png` — Aethelburg grand skyline, AB-V01 painting
- **concept**: `project/fresh-game/art/aethelburg-harbor-v1/AB-V09-harborfront-shipyards.png` — Harborfront Shipyards; 20 Dec concept study
- **concept**: `project/fresh-game/art/aethelburg-harbor-v1/AB-V10-sea-wall-promenade-arches.png` — Sea Wall Promenade and arches; 20 Dec concept study
- **concept**: `project/fresh-game/art/aethelburg-harbor-v1/AB-V11-customs-archway-fishmarket.png` — Customs archway and fishmarket; 20 Dec concept study
- **concept**: `project/fresh-game/art/aethelburg-harbor-v1/AB-V12-harbor-breakwater-lighthouse.png` — Harbor breakwater and lighthouse; 20 Dec concept study
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/aethelburg/AE-A2-morning-tables.png` — AE-A2-morning-tables; Nic selected 8 Dec
- **concept**: `project/fresh-game/concepts/2026-12-08-round-6-art/aethelburg/AE-A1-gateway-spire.png` — AE-A1-gateway-spire, concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-11-round-6-art/cities/AB-01.png` — AB-01, city concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-11-round-6-art/cities/AB-02.png` — AB-02, city concept candidate
- **concept**: `project/fresh-game/concepts/2026-12-11-round-6-art/cities/AB-SQUARE-01.png` — AB-SQUARE-01, city concept candidate
- **in-game**: `site/src/assets/media/r96-aethelburg-south-overlook.png` — Aethelburg from the south overlook, with the citadel and western aqueduct; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `site/src/assets/media/r96-aethelburg-market-plaza.png` — Aethelburg morning market plaza beneath the citadel; 30 Dec r96 internal editor-game checkpoint
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00000.png` — Aethelburg Harborfront Shipyards; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r35-ab10-hw03-kc01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00005.png` — Kai on the Sea Wall Promenade; 20 Dec r35 internal editor-game checkpoint, not final art or play acceptance

## Osnis (`osnis`)

3 concept / 2 in-game. partial; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V01-far-distance.png` — OS V01 far distance, proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V02-approach.png` — OS V02 approach, proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V03-breathing-mountain.png` — OS V03 breathing mountain, proposal
- **in-game**: `evidence/r29-impostors-continental-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00010.png` — Osnis, buried-dish observatory; 20 Dec r29 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r29-impostors-continental-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00011.png` — Osnis, bathhouse interior; 20 Dec r29 internal editor-game checkpoint, not final art or play acceptance

## North-east continent (name TBD) (`white-lamps`)

8 concept / 2 in-game. partial; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-white-lamps-celestial/candidates/WLC-V01-distance.png` — North-east gateway continent, distance over still water; concept, name TBD
- **concept**: `project/fresh-game/concepts/2026-12-18-white-lamps-celestial/candidates/WLC-V02-white-hall.png` — White hall with Kai and the White Lamps; concept
- **concept**: `project/fresh-game/concepts/2026-12-18-white-lamps-celestial/candidates/WLC-V03-white-lamps-residents.png` — The White Lamps, tall celestial inhabitants; concept
- **concept**: `project/fresh-game/concepts/2026-12-18-white-lamps-celestial/candidates/WLC-V04-gateway-chamber.png` — Gateway chamber above the low floor mist; concept
- **concept**: `project/fresh-game/art/white-lamps-v1/WL-V01-alabaster-sea-approach.png` — Alabaster sea-cliff approach; 20 Dec concept study
- **concept**: `project/fresh-game/art/white-lamps-v1/WL-V02-stillwater-sanctuary-terrace.png` — Stillwater Sanctuary terrace; 20 Dec concept study
- **concept**: `project/fresh-game/art/white-lamps-v1/WL-V03-quiet-promenade.png` — Quiet Promenade; 20 Dec concept study
- **concept**: `project/fresh-game/art/white-lamps-v1/WL-V04-high-lantern-bell-tower-overlook.png` — High Lantern bell-tower overlook; 20 Dec concept study
- **in-game**: `evidence/r32-f8-cleanup-ab07-ab08-wl01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00012.png` — White Lamps, Stillwater Sanctuary; 20 Dec r32 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r32-f8-cleanup-ab07-ab08-wl01-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00016.png` — White Lamps, High Lantern bell tower; 20 Dec r32 internal editor-game checkpoint, not final art or play acceptance

## The Hanging Sea (`hanging-sea`)

2 concept / 1 in-game. horizon; canon.

- **concept**: `project/canon/hanging-sea/art/hanging-sea-v3.png` — hanging sea v3, concept painting
- **concept**: `project/canon/hanging-sea/art/01-hanging-sea-v2.png` — 01 hanging sea v2, concept painting
- **in-game**: `project/canon/hanging-sea/ingame/world1-V3b-high-pass-back.png` — Horizon only: distant look-back from High Pass

## The Archive Forest (`archive`)

2 concept / 1 in-game. horizon; canon.

- **concept**: `project/canon/archive-forest/art/archive-forest-v3.png` — archive forest v3, concept painting
- **concept**: `project/canon/archive-forest/art/02-archive-forest-v2.png` — 02 archive forest v2, concept painting
- **in-game**: `project/canon/archive-forest/ingame/world1-V2-road-valley.png` — Horizon only: distant Long Road valley view

## Shadow Country (`shadow`)

5 concept / 2 in-game. partial; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-shadow-country/candidates/SC-V01-distance.png` — Shadow Country, silver-daylight braided waterways, detached shadows and the ownerless wall shadow beneath the Colossus tears; locked concept hero
- **concept**: `project/fresh-game/concepts/2026-12-18-shadow-country/candidates/SC-V02-sluice-of-shadows.png` — The Shadow Sluice, pooled shadows beside bright teal water, willow drying racks and a ferry towing a loose shadow; locked concept
- **concept**: `project/fresh-game/concepts/2026-12-18-shadow-country/candidates/SC-V03-aqueduct-hall-of-forgotten.png` — Ruined aqueduct arcade, caged shadows, mismatched arch shadows, pale data dust and white plaster casts; locked concept
- **concept**: `project/fresh-game/concepts/2026-12-18-shadow-country/candidates/SC-V04-inhabitants.png` — Shade-Keepers in linen and wooden stilt-shoes under veiled reed parasols, carrying willow hoops of borrowed shadows; locked inhabitant study
- **concept**: `project/canon/shadow-country/art/shadow-country-v3.png` — Earlier locked vista: Shadow Country v3; its warmer palette is superseded by the locked cooler silver-daylight SC-V01–04 pass
- **in-game**: `site/src/assets/media/sc-w4-wide-water.jpg` — Shadow Country, wide water channels
- **in-game**: `site/src/assets/media/sc-w4-ferry-across.jpg` — Kai on the far bank after the ferry

## The Weeping Colossus (`colossus`)

2 concept / 1 in-game. horizon; canon.

- **concept**: `project/canon/weeping-colossus/art/weeping-colossus-v3.png` — weeping colossus v3, concept painting
- **concept**: `project/canon/weeping-colossus/art/03-weeping-colossus-open-world-v2.png` — 03 weeping colossus open world v2, concept painting
- **in-game**: `evidence/openworld-sky-20261211/run-r2/shots-a-user/Saved/Screenshots/MacEditor/HighresScreenshot00001.png` — Horizon only: shrouded Colossus; full-size internal editor-game view

## The Hush (`hush`)

4 concept / 0 in-game. idea; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-the-hush/candidates/HU-T01-distance.png` — HU T01 distance, twilight concept proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-the-hush/candidates/HU-T02-coolant-falls.png` — HU T02 coolant falls, twilight concept proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-the-hush/candidates/HU-T03-scaffolding.png` — HU T03 scaffolding, twilight concept proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-the-hush/candidates/HU-T04-data-storm.png` — HU T04 data storm, twilight concept proposal

## Rustwater Fishery (`rustwater`)

7 concept / 0 in-game. unbuilt; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V03-rustwater-cliffs.png` — Rustwater Fishery, steaming basalt cliffs and glowing pale-cyan Spark Crabs; locked concept painting
- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V01-distance.png` — Ferrus Magna, two lava-veined basalt islands across the Iron Maelstrom beneath silent bone-grey power rings; locked continent concept
- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V04-citizens-and-sweep.png` — Havenwood-faced engineers and scavengers above a lava channel as a silent System Correction sweep crosses the power rings; locked inhabitants concept
- **concept**: `project/fresh-game/art/ferrus-magna-v1/FM-V01-iron-maelstrom-approach.png` — Ferrus Magna, Iron Maelstrom approach; 20 Dec concept study
- **concept**: `project/fresh-game/art/ferrus-magna-v1/FM-V02-basalt-landing-harbor.png` — Ferrus Magna, Basalt Landing harbor; 20 Dec concept study
- **concept**: `project/fresh-game/art/ferrus-magna-v1/FM-V03-molten-forge-viaduct.png` — Ferrus Magna, Molten Forge viaduct; 20 Dec concept study
- **concept**: `project/fresh-game/art/ferrus-magna-v1/FM-V04-obsidian-citadel-overlook.png` — Ferrus Magna, Obsidian Citadel overlook; 20 Dec concept study

## Neo-Veridia (`neo-veridia`)

11 concept / 2 in-game. unbuilt; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V02-neo-veridia-hollow.png` — Neo-Veridia, Kai overlooking the molten stopped reactor hollow; locked concept painting
- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V01-distance.png` — Ferrus Magna, two lava-veined basalt islands across the Iron Maelstrom beneath silent bone-grey power rings; locked continent concept
- **concept**: `project/fresh-game/concepts/2026-12-18-ferrus-magna-v2/candidates/FM2-V04-citizens-and-sweep.png` — Havenwood-faced engineers and scavengers above a lava channel as a silent System Correction sweep crosses the power rings; locked inhabitants concept
- **concept**: `project/fresh-game/art/neo-veridia-v1/NV-V01-garden-citadel-approach.png` — Garden Citadel approach; 20 Dec concept study
- **concept**: `project/fresh-game/art/neo-veridia-v1/NV-V02-glass-skywalk-concourse.png` — Glass Skywalk concourse; 20 Dec concept study
- **concept**: `project/fresh-game/art/neo-veridia-v1/NV-V03-conservatory-forum-interior.png` — Conservatory Forum interior; 20 Dec concept study
- **concept**: `project/fresh-game/art/neo-veridia-v1/NV-V04-veridian-overlook-promenade.png` — Veridian Overlook promenade; 20 Dec concept study
- **concept**: `project/fresh-game/art/ferrus-magna-deep-v1/FM-V05-foundry-terraces-and-slag-channels.png` — Ferrus Magna, foundry terraces and slag channels; 20 Dec continent study
- **concept**: `project/fresh-game/art/ferrus-magna-deep-v1/FM-V06-steam-lift-market-and-gantries.png` — Ferrus Magna, steam-lift market and gantries; 20 Dec continent study
- **concept**: `project/fresh-game/art/ferrus-magna-deep-v1/FM-V07-guild-smithy-interior-and-cooling-cisterns.png` — Ferrus Magna, guild smithy and cooling cisterns; 20 Dec continent study
- **concept**: `project/fresh-game/art/ferrus-magna-deep-v1/FM-V08-obsidian-promontory-dusk-overlook.png` — Ferrus Magna, obsidian promontory at dusk; 20 Dec continent study
- **in-game**: `evidence/r33-ab09-sy02-fm02-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00012.png` — Ferrus Magna continent prototype, steam-lift market; 20 Dec r33 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r33-ab09-sy02-fm02-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00015.png` — Ferrus Magna continent prototype, upper forge courtyard; 20 Dec r33 internal editor-game checkpoint, not final art or play acceptance

## Sylvandell (`sylvandell`)

10 concept / 3 in-game. partial; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V01-distance.png` — Sylvandell, overrun biosphere seen from the sea; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V02-overgrown-corridor.png` — Overgrown conservatory corridor and robot gardener; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V03-krystallos-huts.png` — Krystallos, tiny reed huts and pale-cyan mineral spires; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-03-hut-vignette.png` — Moss-Hump citizens around their reed huts, with a robot gardener; locked inhabitants design
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-01-lineup-variations.png` — Moss-Hump citizen variations with Kai for scale; locked inhabitants design
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-02-faces-closeup.png` — Moss-Hump citizens, matte-cream Havenwood face studies; locked inhabitants design
- **concept**: `project/fresh-game/art/sylvandell-deep-v1/SY-V01-canopy-river-port.png` — Canopy River Port; 20 Dec concept study
- **concept**: `project/fresh-game/art/sylvandell-deep-v1/SY-V02-treehouse-sanctuary-interior.png` — Treehouse Sanctuary interior; 20 Dec concept study
- **concept**: `project/fresh-game/art/sylvandell-deep-v1/SY-V03-high-canopy-suspension-bridges.png` — High-canopy suspension bridges; 20 Dec concept study
- **concept**: `project/fresh-game/art/sylvandell-deep-v1/SY-V04-mossy-glade-observatory-shrine.png` — Mossy Glade observatory shrine; 20 Dec concept study
- **in-game**: `evidence/r33-ab09-sy02-fm02-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00006.png` — Sylvandell, Mossy Glade shrine; 20 Dec r33 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r33-ab09-sy02-fm02-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00009.png` — Sylvandell, canopy bridges and sanctuaries; 20 Dec r33 internal editor-game checkpoint, not final art or play acceptance
- **in-game**: `evidence/r30-sylvandell-ab05-20261220/warm-verify-user/Saved/Screenshots/MacEditor/HighresScreenshot00008.png` — Sylvandell, Canopy Port river dock; 20 Dec r30 internal editor-game checkpoint, not final art or play acceptance

## Whisperwind Hermitage (`whisperwind`)

1 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/studies/painted-slice/world-design/settlements/2026-10-25-pass-01/whisperwind-hermitage.png` — Whisperwind Hermitage, 25 Oct draft concept

## Krystallos (`krystallos`)

6 concept / 0 in-game. unbuilt; canon.

- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V01-distance.png` — Sylvandell, overrun biosphere seen from the sea; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V02-overgrown-corridor.png` — Overgrown conservatory corridor and robot gardener; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-krystallos-v2/candidates/SY2-V03-krystallos-huts.png` — Krystallos, tiny reed huts and pale-cyan mineral spires; environment concept
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-03-hut-vignette.png` — Moss-Hump citizens around their reed huts, with a robot gardener; locked inhabitants design
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-01-lineup-variations.png` — Moss-Hump citizen variations with Kai for scale; locked inhabitants design
- **concept**: `project/fresh-game/concepts/2026-12-18-sylvandell-critter-a-havenwood/candidates/CRITA-02-faces-closeup.png` — Moss-Hump citizens, matte-cream Havenwood face studies; locked inhabitants design

## The Shifting Wastes (`shifting-wastes`)

2 concept / 0 in-game. idea; proposal.

- **concept**: `drive/four-regions/crops/four-regions-shifting-wastes-zephyr.png` — Early four-regions panel: Shifting Wastes / Zephyr; shared concept
- **concept**: `project/backgrounds/desert_wastes.png` — Older desert illustration, shared reference

## Ash-Snow Bowl (`z-ash`)

3 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V05-ash-snow-bowl.png` — OS V05 ash snow bowl, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z05-ash-snow-bowl-distance.png` — OS Z05 ash snow bowl distance, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z06-ash-snow-bowl-close.png` — OS Z06 ash snow bowl close, zone proposal

## Breathing Mountain (`z-breath`)

3 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V03-breathing-mountain.png` — OS V03 breathing mountain, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z03-breathing-mountain-distance.png` — OS Z03 breathing mountain distance, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z04-breath-court-close.png` — OS Z04 breath court close, zone proposal

## Coolant Organ (`z-coolant`)

4 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V04-coolant-organ.png` — OS V04 coolant organ, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V04b-coolant-organ-surface.png` — OS V04b coolant organ surface, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V04c-coolant-organ-surface-huts.png` — OS V04c coolant organ surface huts, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V09-coolant-organ-interior.png` — OS V09 coolant organ interior, zone proposal

## Held Breath (`z-held`)

2 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V07-held-breath.png` — OS V07 held breath, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z08-held-breath-distance.png` — OS Z08 held breath distance, zone proposal

## Static Snowfield (`z-static`)

2 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-V06-static-snowfield.png` — OS V06 static snowfield, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z07-static-snowfield-distance.png` — OS Z07 static snowfield distance, zone proposal

## Warm Snow (`z-warm`)

2 concept / 0 in-game. unbuilt; proposal.

- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z01-warm-snow-distance.png` — OS Z01 warm snow distance, zone proposal
- **concept**: `project/fresh-game/concepts/2026-12-17-osnis/candidates/OS-Z02-warm-snow-close.png` — OS Z02 warm snow close, zone proposal

## Retained historical art

The old inked `four-regions-sylvandell-krystallos-34e774932d.webp` and its thumbnail remain in `public/media/world-map/art/` as history. They are no longer listed by the Sylvandell or Krystallos panels. The superseded snowy WL set, first SY set, and pre-study `SY2-V04-critters-and-robots.png` are excluded. Whisperwind and the v3 base-map files are unchanged.

Ferrus Magna history: the `rex-ferrus-magna-v1/v2`, `four-regions-ferrus-magna-neo-veridia`, and `rustwater-fishery` WebP files and thumbnails remain in the repo, but are no longer listed in these two panels. The superseded `fresh-game/concepts/2026-12-18-ferrus-magna/` set is excluded. The distinct 20 December `fresh-game/art/ferrus-magna-v1/` studies are listed above. Both pins remain on Ferrus Magna in Act III; the base painting is unchanged.
