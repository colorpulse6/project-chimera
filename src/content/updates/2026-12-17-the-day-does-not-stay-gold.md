---
title: The day does not stay gold
date: 2026-12-17T14:43:04+01:00
summary: Internal builds add a painted day and night, changing weather and a longer veranda stair. The public preview remains at r12.
cover: ../../assets/media/weather-dec17-sunset.jpg
coverAlt: Amber sunset falls across the veranda walls, with Aethelburg’s spire and lavender mountains beyond.
tags: [world, playtest]
---

The afternoon was beginning to look permanent.

Internal r13 gives the world a twenty-four-minute day. Dawn, morning, afternoon, sunset, twilight and moonlit night change the sun, sky, fog and exposure together. Town shutters and bells follow the clock. The familiar golden afternoon still has its place.

![Kai stands beside the Havenwood trail arch under an indigo sky scattered with stars. The lanterns remain dim.](../../assets/media/weather-dec17-night.jpg)

Weather changes by region: clear skies, wind, overcast, rain and mist. The desert stays out of the rain and mist; High Pass favours alpine mist. Rain and wind have looping ambience, muffled indoors. These are recorded implementation and visual checks, not listening acceptance or a full weather journey. Internal playtest controls use T for time and Y for weather.

The next packaged checkpoint, r14b, replaces the screen rain streaks with rain geometry around the player and adds lightning and thunder. Fixed pictures do not establish how the rain moves or how the thunder sounds. The night views still show dim lanterns despite the new lantern material. Brightness needs more work.

![Kai stands below the longer limestone stair leading up to the veranda, with dark cypresses behind it.](../../assets/media/weather-dec17-stairs.jpg)

The veranda’s valley stair extends to twenty-four steps, with embedded ramps on both staircases. A new coastal viaduct joins the Havenwood trail arch to the caravan yard. The recorded road view is steep and bare, with long exposed supports. Packaged geometry is not proof of a comfortable walk or a finished painting match.

**Built and packaged; not accepted until Nic has played it.** Nic tested r13 before directing the r14 follow-up; no final acceptance verdict is recorded here.

The r13 and r14b executables matched their checkpoint receipts when first recorded. r13’s packaged launch exits cleanly. r14’s first visual attempt failed and was restored; its next checkpoint has a startup crash followed by a clean packaged launch on retry. Both successful launches load sixty-one regions and thirty audio clips. The pictures here are editor-game captures; packaged launch checks were separate. The launch logs also retain a fallback to SM5 rendering and an audio-device sample-rate warning. No new full-route performance result is recorded.

Later on 17 December, r14c completed its package and clean launch check. Its retained executable matches the receipt. This supersedes the earlier hold on that revision; it does not erase r14b’s crash history.

![Long pale rain streaks fall across the veranda balustrade, with Aethelburg and dark mountain slopes beyond.](../../assets/media/weather-dec17-r14c-rain.jpg)

The new fixed view shows rain across the veranda. A second view places Kai at the trail arch beside the coastal road. These are r14c editor-game captures made before packaging; the packaged launch was checked separately. Neither still picture proves rain movement, thunder sound or an uninterrupted walk.

![Kai stands at the limestone trail arch beside blue water, with a steep pale viaduct crossing behind it.](../../assets/media/weather-dec17-r14c-entry.jpg)

The road is still steep and bare in these views, and the night board still leaves the lanterns dim. Systems owns further lighting and road work. Nic owns ordinary walking, companion travel, weather and lighting judgment, and final painting acceptance. **Built and packaged; not accepted until Nic has played it.**

[Chimera Preview 0.2.0](/download/) remains the signed and notarized **r12 Development preview**. These internal weather and road changes are not in that download. Demo 0.1.0 remains available separately.
