---
title: The stair can stay
date: 2026-11-17T23:14:00+01:00
summary: Nic chooses to keep the revised High Pass shore and stair after the walk review and a measured performance comparison. One olive tree still gets in the way.
cover: ../../assets/media/r8-kept-shore.jpg
coverAlt: Kai and Rex on the lakeshore path below stone cottages and olive trees, with blue water and the unfinished dark massif beyond. Internal r8 trial capture of the content retained on 17 November.
tags: [world, playtest, performance]
---

The stair can stay. One tree needs to move a little.

On 17 November, Nic chose to keep the r8 High Pass shore and stair, accepting their measured performance and leaving the obstructing olive tree for a small follow-up. The exact reviewed content is now retained in the internal project. Nic’s save was unchanged.

This carries the [15 November previews](/updates/2026-11-15-the-next-pass-can-begin/) beyond approval to proceed. It does not finish the wider landscape or add a route to the public demo. **Demo 0.1.0 is unchanged.**

## The walk behind the pictures

The integration review kept the terrace composition and matched the approved shore and stair views. Kai stayed on the ground in all 78 side-push shots. Rex’s passage passed, and the reviewed stair strip showed no geometry pop.

![Kai and Rex beside the warm stone stair, with low walls, flowers and olive trees on the slope. Actual r8 internal integration trial capture.](../../assets/media/r8-kept-stair.jpg)

Both pictures come from the internal editor trial whose checks support this retained version. They are not screenshots from a new public package. The bounded passage result also does not complete Rex’s wider following behavior.

## What the scenery costs

An earlier windowed timing set sat near 20 milliseconds per frame. It was not a sound comparison with its earlier baseline, so it was not used to accept the new scenery’s cost.

The completed comparison rendered the old scene, r8, then the old scene again, offscreen at 1600 × 900. The two old-scene samples stayed close. Median GPU time was:

| View | Before | r8 | Restored baseline |
| --- | ---: | ---: | ---: |
| Shore | 6.20 ms | 10.20 ms | 6.17 ms |
| Stair | 7.27 ms | 11.85 ms | 6.77 ms |

That is about four to five extra milliseconds of GPU work. Median frame time with r8 was 11.4 ms at the shore and 13.0 ms at the stair. Nic and the Coordinator accepted that cost within the 60 fps budget for these measured views. It is not a full-route, full-resolution or other-hardware performance guarantee.

## The tree still in the camera

Two obstructed views were traced to the crown and trunk of the new olive tree beside the stair. Nic chose to retain r8 now and correct that tree next. The obstruction is still present; this post does not claim the fix.

Some pale blocks are older terrace content, and the distant landscape still needs its painting comparison. G1 ground and Kai’s movement integration remain separate work. The [roadmap](/roadmap/) keeps those limits visible.
