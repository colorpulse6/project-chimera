# Chimera record site SEO

## Session

Opened 30 November 2026 at 21:48 CET. The requested close is 1 December at or after 22:30 CET (Europe/Madrid).

The parent worktree starts at `5c25f8d`. The site has its own repository, so its `codex/site-seo-20261201` branch starts at `a6e5215` inside the requested `site/` directory. This log records local site changes and checks.

## Progress

- Checked the source layout and package scripts. The site builds with Astro and a cover-image prebuild check. Its People record is `/characters/`.
- Live HTTP baseline on 30 November: home, download, and Characters returned 200. The three crawler files and the unused `/people/` path returned 404. The live home supplied five OG properties and a Twitter card type.
- `b9a7c9e` adds linked WebSite and VideoGame data to the home page and completes the shared social previews. The hidden Echo page and the error document now ask crawlers to skip indexing.
- `f3901cb` adds robots.txt, sitemap.xml, and llms.txt to the static build. The sitemap contains 13 public record routes and 46 dated updates. The guide links the rights notice. The sitemap omits modification dates because the record entries carry publication dates.
- Local Node 22 build passed. A comparison with the original rendered HTML matched titles, descriptions, canonical URLs, existing Open Graph and Twitter values, and all 552 inline image alt attributes across 62 HTML files. An overlapping first image build failed on a missing output path. The subsequent build ran alone and completed all 1,073 image variants.
- The original `npm run check` reported missing development dependencies and exited zero. The checker now runs and reports zero errors or warnings across 44 source files. Seven hints remain, including older unused imports and the existing browser platform lookup.
- The new `npm test` checks the rendered head on 61 Astro pages and reconciles the sitemap with 59 public routes. The separate copyright notice is linked from the guide.

- `33343da` makes the Astro check runnable from the lockfile and adds rendered SEO tests. A second static build for `https://archive.example.test/records/` passed the same 61-page head checks and 59-route discovery checks.

- `ef55165` gives all 46 dated records BlogPosting metadata. The 44 records with described covers use those images for sharing. Both coverless records use the courtyard card. Tests decoded each distinct JPEG to verify its advertised dimensions and compared its alt text with the article. The existing page data and all 552 inline image alt attributes matched the baseline, allowing only the intended article type and share-image changes.
- Found and repaired 80 article links that had dropped the configured host path, plus two roadmap fragment references. Both static builds passed 1,540 local link and fragment checks and a crawl from the home page.
- The first browser test exposed a local Chromium headless-shell 159 media problem. An isolated HTML page containing the record’s audio source reproduced the timeout. Full Google Chrome in headless mode loaded the complete pages and passed the home → update → home navigation test, including query-free canonical and structured data checks. Each browser used a temporary profile and was closed by Playwright.

- `e72fc38` contains the link repairs, crawl checks, and Chrome navigation tests. The browser test passed for both the root and `/records/` builds. An independent read-only Codex review through this commit found two test gaps: cross-page schema identity and verification of a cover’s actual pixels. Both cases are now covered.
- The local updates archive now exposes an RSS feed and a CollectionPage list built from the same dated entries as the page. Both builds passed checks for 46 feed entries, 59 sitemap URLs, 61 HTML heads, and 1,541 internal links. The original inline image alts still match.

- `b691e15` contains the RSS feed and archive list. On the download page, separate structured data for the demo now points to the download button’s exact file. Its platform, minimum OS, version, and publication date come from the same release shown on the page. A local check matched Demo 0.1.0 to 27 October 2026 and the visible download URL; the underlying disk image was not downloaded or launched.

- `8d92e75` contains the demo metadata. Root and prefix static checks passed for the demo, including its link back to the game identity.
- Rejected both review mutations. Coherently renamed home IDs failed the cross-page identity check. A wrong share JPEG of the same dimensions differed from the visible cover by 0.3184 on the normalized thumbnail comparison. The largest ordinary JPEG/WebP difference was 0.0208 across 44 covers, below the 0.03 tolerance.
- Extended the browser test to compare the rendered head and heading with the generated HTML, exercise back navigation, and load each selected route with JavaScript disabled. A first history check read the old head before Astro finished swapping pages. The check now waits for Astro’s page-load event. Home, Download, and a dated update passed all three paths.

- `dd555bf` contains the stronger identity, pixel, and browser-history assertions. Its 59 public routes in two host layouts are pinned for a 118-case browser audit across the requested session. The first five root cases completed in full Chrome and with JavaScript disabled. The browser process and preview listener both closed. Later batches have separate evidence.
- A disposable site copy built a new, coverless record with quotes, XML delimiters, a closing-script string, and a timestamp crossing a UTC date boundary. The actual home, article, archive, XML sitemap, and RSS feed all included it with the expected text and links. Removing it and rebuilding removed the article and all four references. The test removed the temporary copy.

- `c2cc9a0` adds the build-and-remove fixture as `npm run test:update`.
- Added individual record URLs for the 19 previously published World dialogs and 16 People dialogs. The source descriptions and status labels are shared with the originals. Regular clicks still open the dialog. Plain HTML links and each dialog’s “Open as a page” link lead to the individual record.
- Root and prefixed builds passed for 94 public sitemap entries, 46 RSS entries, all 35 direct records, and 2,206 internal links and fragments across 97 HTML files. The regression comparison again matched 552 original image alt attributes.
- A 390px Chrome viewport exposed a 67px overflow in the decorative outline on the High Pass title. Letting its letters wrap with the heading fixed it. High Pass and Greta fit at 320px, 390px, and 1280px. Both legacy hash dialogs opened and closed at all three sizes.

- The final sitemap inventory for this step includes the standalone rights notice, for 95 public URLs. Both host layouts still expose its original text.
- The local browser history test found that opening a modal discarded Astro’s navigation state. Keeping that state repaired Back from a record page. The existing Kai bookmark also now resolves its dialog on a direct visit. High Pass, Kai, and Greta covered actual clicks and Back navigation.
- Checking each direct record’s share-card pixels exposed an empty cached WebP for the Estate approach. Regenerating that one image produced a 276,046-byte file. The static test now rejects empty image files and compares all 35 detail cards and all 44 authored update covers with their visible images.

- `89e3d8b` contains the direct record pages, history and mobile fixes, and expanded sitemap. The root and prefix HTTP previews served robots.txt, llms.txt, sitemap.xml, RSS, the rights notice, and the intentional HTTP 404. High Pass, Kai, and Greta passed modal, bookmark, Back, and JavaScript-disabled navigation on both hosts.
- Superseded the earlier 59-route audit after its first successful batch. The expanded audit uses the generated files and browser checker from `89e3d8b`. It covers 94 navigable routes in each host layout, plus the standalone HTTP notice. Only finished batches count as verified.

- The World and People indexes now expose ordered collection lists that match their visible links. The dates archive uses the same renderer. The list tests cover 19 places, 16 people, and 46 updates on both host layouts.
- Standalone place and character pages give their first image high priority. The same images in closed overview dialogs stay lazy. Checks opened the headers of 1,149 distinct image files in each build and matched every responsive width descriptor to the file it names.
- Browser audit receipt 1 of 38 passed for the expanded candidate. Its five routes included Sal and the Rusted Cog. The browser and preview closed. Removed the superseded root and prefix preview copies and the unused task-local headless shell.

- `d05922c` contains the collection lists and responsive-image checks. The local Google Chrome smoke run passed on both layouts, including World, People, the chapel, Anna, and a dated update. A full browser crawl of this commit is running separately from the timed audit.
- Review identified one remaining public HTML exception. The rights notice was served correctly but its standalone head lacked the canonical and sharing fields. The fix is in progress and will preserve its existing route, wording, and visual design.

- The exact `d05922c` crawl passed 94 root and 94 prefixed page journeys in Chrome. Every journey checked a referring page, browser history, and JavaScript-disabled access. Both temporary browsers and preview listeners closed.
- `0b7df10` fixes the order of records with exactly the same timestamp by using the slug as a tiebreaker. Two existing records share midnight on 22 October. Every record’s Earlier/Later navigation now has a test against the archive order. Two temporary updates inserted in reverse slug order appeared correctly in RSS and the dated navigation; removing them removed both routes and all discovery references.
- Closed the rights-notice exception. All 97 generated HTML files now have checked titles, descriptions, canonical, OG and Twitter tags. The rendered rights body (3,104 bytes) and stylesheet (442 bytes) match the previous file byte for byte. Its existing URL serves HTML on both hosting layouts.
- Each of the 46 articles now links its BlogPosting to its canonical WebPage and breadcrumb. Its visible home and Updates links match the schema. The root and prefix suites passed 2,252 internal links and fragments, and the original metadata comparison still matches all 552 inline image alts. Chrome passed the revised dated article and the Estate approach on both hosts.

- `d6a5108` contains the article breadcrumb and rights notice changes. In a fresh archive of that commit, offline `npm ci` installed the locked packages and all checks passed. The 1,366 build outputs matched the ordinary build byte for byte. The isolated installation was removed.
- The first viewport sweep checked all 95 sitemap URLs at 320, 390, and 768 pixels. It found horizontal overflow in World, People, Mechanics, and one October update’s four-column table. The new browser regression check reproduced World at 422 pixels in a 320-pixel viewport. Fixes are under test.

- Fixed the four overflow cases. Section status headings wrap on small screens, People quotes fit their cards, World depth labels wrap in their own column, and the article table uses less horizontal cell padding on phones. All 285 root page/viewport combinations now fit. The four formerly affected pages plus the rights notice also passed in the prefixed preview. `npm run test:browser -- --all --reflow` runs these width checks alongside real navigation.

- `83ad401` contains the responsive fixes and optional reflow assertions. The session-long browser run is pinned to this commit and uses the new assertions on both layouts. Its first batch verified five page journeys and released its browser and listener at 23:07 CET on 30 November. The earlier `89e3d8b` audit also stopped after its first batch when this candidate superseded it. Both earlier receipts are recorded above.

- Checked the rendered JSON-LD offline against the official Schema.org 30.1 vocabulary. Both host layouts contained 86 graphs with 542 typed objects. Every used class and property exists, and every property applies to its containing class or an ancestor. This check covers vocabulary and domain use. The separate HTML tests check whether the values match the visible record. [Schema.org vocabulary documentation](https://schema.org/docs/developers.html)

- At 23:45 CET, the pinned responsive audit completed batch 2 of 38 (10 of 188 navigable page/host cases). Both temporary Chrome processes and listeners closed.
- Extended the sitemap with the visible primary drawing for each of 16 people, the primary painting or frame for each of 19 places, and the authored covers of 44 dated updates. All 79 references use existing responsive image URLs. The two coverless updates have no image entry. The root output still has 1,149 distinct generated image files. The negative tests rejected a missing portrait, a different person’s valid portrait, and an image attached to a coverless article. The XML follows the [image sitemap specification](https://developers.google.com/search/docs/crawling-indexing/sitemaps/image-sitemaps).

- `0ee35d8` contains the image sitemap. The root and prefix checks agreed on all 79 associations. No additional image transforms were emitted.
- On 1 December at 03:33 CET, the responsive audit had completed 8 of 38 batches, covering 40 unique page/host cases. Each case passed and all eight Chrome processes and listeners had closed. Across all 97 HTML files, share images were 1,200 pixels wide and at most 184,852 bytes.

- The RSS feed now identifies its own absolute address separately from the Updates archive, and every share card declares its actual JPEG media type. All static suites passed at the domain root, under `/records/`, and under the nested `/record/r&d/` mount. The local Chrome preview served the latter’s crawler files and passed history, no-JavaScript and responsive checks. The two-update lifecycle fixture now permanently tests this XML-sensitive path and verifies the decoded RSS self URL.

- `6446861` includes the RSS self link, JPEG media type, shared escaping, and nested-path fixture. At 06:05 CET on 1 December, the independent monitor confirmed 12 passed batches, 60 distinct page/host cases and 12 closed Chrome processes/listeners. The remaining 26 batches were scheduled later that day.
- Added a keyboard skip link across the shared page layout. Chrome verified that the first Tab reveals it above the header, Enter moves focus to the record, and the next Tab reaches a control inside the record. This passed with JavaScript enabled and disabled on root and prefixed hosts. Navigation now distinguishes the current page from its parent section. All 2,348 internal links and fragments passed on both hosts.

- `1935019` contains the keyboard route and current-section fixes. Verified all three generated sitemap XML files offline with the published [Sitemaps schema](https://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd) and [image extension schema](https://www.google.com/schemas/sitemap-image/1.1/sitemap-image.xsd). Root, prefixed and ampersand-containing paths passed both schema definitions.

- Full `--all --reflow` run on `1935019` completed on both hosts at 06:10 CET. Across 188 page/host journeys, Chrome checked client navigation, Back, and plain HTML. Each public page, including the separately served rights notice, also passed at 320, 390, and 768 pixels on both hosts (570 page/width/host combinations). Keyboard skip checks passed on both. Both browsers, temporary profiles and listeners closed.

## Open questions

None currently require Nic’s input.
