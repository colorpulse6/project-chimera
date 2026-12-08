---
title: The map takes a southwest turn
date: 2026-12-08T16:50:30+01:00
summary: A southwest terrain branch, a wider map and Kai’s movement checks share an internal build. Enemies and the full playable journey still have gates to pass.
cover: ../../assets/media/act1-dec8-map.jpg
coverAlt: Two atlas preview panels show a pale southwest route joining the blue-water basin, with a closer view of the Cove and Havenwood to the right.
tags: [world, movement, playtest]
---

The map has another arm.

From Keepers’ Cove, a new southwest terrain branch runs towards the opening desert and the Salt Road near Kesler Pi. Twenty-five terrain tiles join that side of the compass. The High Pass remains to the northwest, Havenwood to the east. The cover is the reviewed atlas preview, not a picture of the map controls in play. Its blocky basin and sharp sheet borders still need a gentler hand.

**Built and packaged; not accepted until Nic has played it.** The 8 December internal Mac Development build passed its packaged offscreen launch check and sealed integration review. **Demo 0.1.0 is unchanged. There is no new public download.** This is an integration checkpoint, not a finished Act I slice.

## Ground under the boots

The package loads fifty-nine regions and a map with forty-three points of interest across six territories. Five sampled southwest terrain joins were physically crossed in the earlier landscape test. Those checks do not prove a continuous journey through the packaged world. The new branch still needs painting-matched dressing. Overlapping older scenery leaves a floating wedge and a large dome or cliff shape on two distant views; those findings remain open.

Kai’s revised movement is in this private integration build. Flat-ground walking and turning checks passed. A separate comparison on the steep High Pass switchback found planted feet close to the ground in both the old and new movement. The stair cameras were partly hidden behind the bank. This does not settle movement feel, camera clearance or a full companion walk.

![Two rows compare Kai’s old and revised movement on the High Pass. The first views show his feet on the slope; later views are partly hidden by the cut-bank.](../../assets/media/act1-dec8-movement.jpg)

These are diagnostic GPU frames from the compiled private clone. The packaged app was checked separately, offscreen.

## What still refuses to start

The new battle data loads, but the enemies refuse to appear while their selected art and compatible meshes are missing. Rex’s new meeting and recruitment still need a visible, interactive check. The offscreen launch could not place him with a valid local view. Loading the data is not proof of a playable encounter.

Continue with an older save, the carry menu, companion lines, discoveries and battle in place still need live checks. The packaged smoke exposed the new save fields but did not write the external test save because of the app sandbox. Save persistence is not verified by that run.

Performance is also open. The separate landscape sample reported a 73.3 FPS median, but its slowest five per cent of frame times reached about 51.6 milliseconds, around 19 FPS. That is not a smooth-play claim or a packaged performance result.

Nic selects the enemy designs and plays the checkpoint. The build lanes must supply the enemy meshes, prove recruitment and the live systems, and resolve the terrain and performance findings before final playable sign-off. The review accepts the integration milestone with those gates still open.
