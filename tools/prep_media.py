"""Prepare site media from the project's review sheets and paintings.

Run with the chimera-ml venv (has Pillow):
  ~/.venvs/chimera-ml/bin/python tools/prep_media.py
Writes JPEGs into src/assets/media/. Re-run after new review runs.
One section alone:  ... prep_media.py --batch-2-3  (or --batch-4-10, --batch-11-longroad, --longroad-2-6)
"""
from pathlib import Path
from PIL import Image

ROOT = Path.home() / "Desktop/chimera"
FG = ROOT / "fresh-game"
OUT = Path(__file__).resolve().parent.parent / "src/assets/media"
OUT.mkdir(parents=True, exist_ok=True)
MAXW = 2400


def save(img, name, maxw=MAXW, q=86):
    img = img.convert("RGB")
    if img.width > maxw:
        img = img.resize((maxw, round(img.height * maxw / img.width)), Image.LANCZOS)
    img.save(OUT / f"{name}.jpg", quality=q, optimize=True, progressive=True)
    print(f"{name}.jpg {img.width}x{img.height}")


def segments(mask_fn, length, min_len=30, min_gap=4):
    """Runs of indices where mask_fn(i) is true."""
    runs, start = [], None
    for i in range(length):
        on = mask_fn(i)
        if on and start is None:
            start = i
        elif not on and start is not None:
            if i - start >= min_len:
                runs.append((start, i))
            start = None
    if start is not None and length - start >= min_len:
        runs.append((start, length))
    # merge runs separated by tiny gaps
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= min_gap:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(r)
    return merged


def grid_frames(img, dark=60):
    """Find bright frames on a dark sheet. Returns (cols, rows) as pixel runs."""
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    col_bright = [sum(px[x, y] > dark for y in range(0, h, 4)) for x in range(w)]
    row_bright = [sum(px[x, y] > dark for x in range(0, w, 4)) for y in range(h)]
    cols = segments(lambda x: col_bright[x] > (h / 4) * 0.5, w, min_len=100)
    rows = segments(lambda y: row_bright[y] > (w / 4) * 0.5, h, min_len=100)
    return cols, rows


def batch_2_3():
    """Batches 1 to 3 of the scale-up (22 to 24 Oct): lane, harbour, church square,
    hill village, sea walls, and the six residents from the second lineup drawing."""
    R = FG / "review"
    picks = {
        "20261022-152156-lane2": {"01-arrival-from-courtyard": "lane-arrival", "05-looking-back-up": "lane-looking-back", "06-kai-in-lane": "lane-kai"},
        "20261022-151724-harbour2": {"02-quay-along": "harbour-quay", "03-boat": "harbour-boat", "06-kai-on-quay": "harbour-kai"},
        "20261024-043105-church3": {"01-arrival-from-path": "church-arrival", "02-painting": "church-painting", "03-chapel-door": "church-chapel-door", "04-lookout-headland": "church-headland", "06-kai-on-terrace": "church-kai"},
        "20261024-043149-village3": {"01-arrival-from-terrace": "village-stairs", "03-anna-at-the-basin": "village-anna", "04-doorstep": "village-doorstep", "06-kai-in-village": "village-kai"},
        "20261024-043023-walls1": {"01-quay-to-coast-path": "sea-quay-path", "02-bay-to-path-and-terrace": "sea-bay", "04-north-wall-from-sea": "sea-north-wall", "06-village-from-sea": "sea-village"},
    }
    for run, frames in picks.items():
        for src, name in frames.items():
            save(Image.open(R / run / f"{src}.png"), name)
    save(Image.open(R / "batch3-walls/walls-before-after.png"), "sea-walls-before-after", maxw=2000)
    save(Image.open(FG / "briefs/2026-10-22-scale-up/lineup-2/lineup-2-c.png"), "lineup-2-drawing", maxw=2000, q=90)
    # The six new residents side by side, full figure, from the figure run of 22 Oct
    gen6 = R / "20261022-183648-gen6"
    figs = [Image.open(next(gen6.glob(f"*-{k}_gen-full.png"))).convert("RGB") for k in ("sal", "rowan", "frida", "tom", "anna", "edith")]
    # the frames are landscape with the figure in the middle: keep the central 40 %
    figs = [f.crop((round(f.width * .30), 0, round(f.width * .70), f.height)) for f in figs]
    h = 900
    figs = [f.resize((round(f.width * h / f.height), h), Image.LANCZOS) for f in figs]
    gap = 12
    row = Image.new("RGB", (sum(f.width for f in figs) + gap * (len(figs) - 1), h), (18, 15, 22))
    x = 0
    for f in figs:
        row.paste(f, (x, 0)); x += f.width + gap
    save(row, "townsfolk-second-lineup", maxw=2400)
    # One drawing crop, one in-game figure and one face per new resident
    li2 = Image.open(FG / "briefs/2026-10-22-scale-up/lineup-2/lineup-2-c.png").convert("RGB")
    w2, h2 = li2.size
    boxes2 = {"sal": (0.02, 0.205), "rowan": (0.2, 0.365), "frida": (0.36, 0.515), "tom": (0.52, 0.67),
              "anna": (0.665, 0.825), "edith": (0.82, 0.985)}
    for key, (f0, f1) in boxes2.items():
        save(li2.crop((round(w2 * f0), 0, round(w2 * f1), h2)), f"{key}-drawing", maxw=1200, q=90)
        full = Image.open(next(gen6.glob(f"*-{key}_gen-full.png")))
        save(full, f"{key}-full", maxw=1800)
        save(Image.open(next(gen6.glob(f"*-{key}_gen-face.png"))), f"{key}-face", maxw=1800)


def batch_4_10():
    """Batches 4 to 10b (24 to 26 Oct): the chapel and its door, Dyers' Steps, the shop,
    Swaps, the garden, the Rusted Cog, the estate approach, lineup 3 and Greta, Kai's
    movement, and the Opening Desert slice."""
    R = FG / "review"
    B = FG / "briefs/2026-10-22-scale-up"
    picks = {
        "20261024-185310-chapel11": {"01-painting": "chapel-room", "04-benches-side": "chapel-benches", "06-kai-inside": "chapel-kai"},
        "20261024-185641-door8": {"01-outside-prompt": "chapel-door-prompt", "02-mid-fade": "chapel-door-fade", "03-inside": "chapel-door-inside"},
        "20261024-185818-dyers6": {"01-concept-framing": "dyers-court", "04-vats-and-loom": "dyers-vats", "07-from-the-church-terrace": "dyers-from-terrace", "08-kai-in-the-court": "dyers-kai"},
        "20261024-185345-shop8": {"01-painting": "shop-room", "05-outside-door": "shop-door", "06-kai-inside": "shop-kai"},
        "20261024-185435-barter4": {"02-aldric-panel": "swaps-aldric", "04-frida-gift": "swaps-frida", "08-harbour-bottle-prompt": "swaps-bottle"},
        "20261025-092240-garden11": {"01-concept-framing": "garden-fountain", "03-view-out": "garden-view", "06-rooftops": "garden-ladder", "07-street-to-the-rose-door": "garden-rose-door", "08-kai-in-the-garden": "garden-kai"},
        "20261024-223041-cog5greta": {"01-painting": "cog-room", "03-hearth-cog": "cog-hearth", "04-bar": "cog-greta", "07-kai-inside": "cog-kai"},
        "20261025-140251-pkg8-estate": {"01-painting-A": "estate-road", "02-from-the-foot": "estate-foot", "03-painting-B": "estate-view-back", "05-kai-at-the-gate": "estate-gate-kai"},
        "20261025-093606-shut2": {"02-gate-line": "estate-gate-line"},
        "20261025-140158-pkg8-silas": {"01-silas_gen-full": "silas-full", "02-silas_gen-face": "silas-face", "03-silas_gen-with-kai": "silas-with-kai"},
        "20261025-140125-pkg8-figs": {"01-ferris_gen-full": "ferris-full", "02-ferris_gen-face": "ferris-face", "04-stranger_gen-full": "stranger-full", "05-stranger_gen-face": "stranger-face"},
        "20261025-121259-residents-r3": {"23-greta_gen-full": "greta-full", "24-greta_gen-face": "greta-face"},
        "20261026-002154-pkg-batch10b-desert": {"01-painting-view": "desert-arrival", "02b-kai-at-arrival": "desert-kai", "03-rocks": "desert-rocks"},
    }
    for run, frames in picks.items():
        for src, name in frames.items():
            save(Image.open(R / run / f"{src}.png"), name)
    # Paintings and drawings Nic picked or accepted
    save(Image.open(B / "estate/estate-approach-a.png"), "painting-estate-approach", maxw=2000, q=90)
    li3 = Image.open(B / "lineup-3/lineup-3-a.png").convert("RGB")
    save(li3, "lineup-3-drawing", maxw=2000, q=90)
    w3, h3 = li3.size
    for key, (f0, f1) in {"silas": (0.06, 0.34), "ferris": (0.35, 0.665), "stranger": (0.67, 0.95)}.items():
        save(li3.crop((round(w3 * f0), 0, round(w3 * f1), h3)), f"{key}-drawing", maxw=1200, q=90)
    greta = Image.open(B / "greta/greta-draft-a.png").convert("RGB")
    save(greta.crop((round(greta.width * 0.3), 0, round(greta.width * 0.65), greta.height)), "greta-drawing", maxw=1200, q=90)
    # Lineup 3 in the game, side by side, as for the second lineup
    figs = [Image.open(R / run / f"{src}.png").convert("RGB") for run, src in (
        ("20261025-140158-pkg8-silas", "01-silas_gen-full"), ("20261025-140125-pkg8-figs", "01-ferris_gen-full"),
        ("20261025-140125-pkg8-figs", "04-stranger_gen-full"))]
    figs = [f.crop((round(f.width * .30), 0, round(f.width * .70), f.height)) for f in figs]
    h = 900
    figs = [f.resize((round(f.width * h / f.height), h), Image.LANCZOS) for f in figs]
    gap = 12
    row = Image.new("RGB", (sum(f.width for f in figs) + gap * (len(figs) - 1), h), (18, 15, 22))
    x = 0
    for f in figs:
        row.paste(f, (x, 0)); x += f.width + gap
    save(row, "townsfolk-third-lineup", maxw=2400)
    # Kai's movement, batch 9: the walk row and the jump row of the strip board
    board = Image.open(R / "batch9/pkg9-motion.png")
    save(board.crop((0, 473, 1863, 893)), "kai-walk-strip", maxw=2400)
    save(board.crop((0, 2256, 2330, 2676)), "kai-jump-strip", maxw=2400)


def batch_11_longroad():
    """26 Oct: packaged batch 11b and the accepted Long Road blockout.

    Gates: BATCH-11-REPORT.md 06:53; Long Road MILESTONE-2.md accepted
    baseline and 17:40 performance sample. No milestone 2 scenery frames.
    """
    import os
    R = FG / "review"
    picks = {
        "20261026-065217-pkg-batch11b-stranger": {
            "04-stranger_gen-full": "stranger-b11-full",
            "05-stranger_gen-face": "stranger-b11-face",
            "06-stranger_gen-with-kai": "stranger-b11-kai",
        },
        "20261026-065053-pkg-batch11b-motion": {
            "06-kai-in-street": "kai-b11-street",
        },
    }
    # The first Long Road package review is retained with its handoff evidence,
    # outside the timestamped review tree. Require that source explicitly.
    longroad = Path(os.environ["LONGROAD_REVIEW_SOURCE"])
    for run, frames in picks.items():
        for src, name in frames.items():
            save(Image.open(R / run / f"{src}.png"), name)
    save(Image.open(longroad / "01-arrival-road-and-arc.png"), "longroad1-arrival")


def longroad_2_6():
    """27 Oct: Long Road 2–6, using only the final packaged game frames.

    Gate: design-parity REPORT.md, Coordinator 02:16 on 27 Oct, with clean
    launch and complete packaged sheets. Human acceptance remains pending.
    These named package-check runs are game captures, not Blender mock-ups.
    """
    run = FG / "review/longroad/package-check-longroad6/parity"
    picks = {
        "P1-arrival-master": "longroad6-arrival",
        "P2-river-crossing": "longroad6-river",
        "P3-hidden-hollow": "longroad6-hollow",
        "P5-roadside-repair": "longroad6-repair",
    }
    for src, name in picks.items():
        save(Image.open(run / f"{src}.png"), name)


def originals():
    """The first concepts, from Nic's Drive (May 2025), the first 3D Kai (30 May 2025)
    and the browser game's art (February 2026), for the timeline page."""
    drive = next(Path.home().glob("Library/CloudStorage/GoogleDrive-*/My Drive/Chimera/Visuals & Assets"))
    cast = {"kai": ("kai-illustration", "kai-sprite"), "rex": ("rex-illustration", "rex-sprite"),
            "seraph": ("seraph-illustration", "seraph-sprite-2"), "zenith": ("zenith-illustration", "zenith-sprite"),
            "valerian": ("valarien-illustration", "valarien-sprite-2"), "lyra": ("lyra-illustration", "lyra-sprite"),
            "cora": ("cora-illustration", "cora-sprite"), "kaelen": ("kaelen-illustration", "kaelen-sprite"),
            "aris": ("Aris-illustration", "aris-sprite"), "valerius": ("valerius-illustration", "valerius-sprite"),
            "king-greyon": ("king-greyon-illustration", "king-greyon-sprite")}
    for key, (ill, spr) in cast.items():
        save(Image.open(drive / f"{ill}.jpeg"), f"orig-{key}-illustration", maxw=900, q=84)
        save(Image.open(drive / f"{spr}.jpeg"), f"orig-{key}-sprite", maxw=900, q=84)
    save(Image.open(drive / "chimera-world-map.jpeg"), "orig-world-map", maxw=2000, q=88)
    tpose = Image.open(ROOT / "source-assets (from Documents)/Kai-t-pose.jpeg")
    save(tpose.crop((round(tpose.width * .18), 0, round(tpose.width * .82), tpose.height)), "orig-kai-t-pose", maxw=900, q=86)
    ch = ROOT / "characters"
    save(Image.open(ch / "kai_sprite_sheet.png").crop((190, 190, 540, 670)), "orig-browser-kai", maxw=900, q=90)
    save(Image.open(ch / "kai_passed_out.png"), "orig-browser-kai-fainted", maxw=1200, q=86)
    save(Image.open(ch / "desert_plateau.png"), "orig-browser-desert", maxw=900, q=84)
    save(Image.open(ch / "hooded_stranger_walk.png"), "orig-browser-strangers", maxw=900, q=84)


def timeline_kai():
    # Kai in the engine for the timeline scrubber: batch 11b packaged build, cropped 4:5 to the stage.
    im = Image.open(FG / "review/20261026-065053-pkg-batch11b-motion/06-kai-in-street.png")
    save(im.crop((948, 550, 1948, 1800)), "kai-engine", maxw=1000, q=88)


def world1():
    # Open-world blockout (package world1, 27 Oct): two vista frames and the v3 paintings they aim at.
    canon = ROOT / "canon"
    save(Image.open(canon / "long-road/ingame/world1-V2-road-valley.png"), "world1-road-valley", maxw=1672, q=88)
    save(Image.open(canon / "havenwood-town/ingame/world1-V1-town-east.png"), "world1-town-east", maxw=1672, q=88)
    save(Image.open(canon / "long-road/art/long-road-v3.png"), "painting-long-road-v3", maxw=1280, q=88)
    save(Image.open(canon / "havenwood-town/art/havenwood-town-v3.png"), "painting-havenwood-v3", maxw=1280, q=88)


def regions():
    # World page: the v3 paintings of the six far regions (town and Long Road come from world1()).
    canon = ROOT / "canon"
    for rid in ("high-pass", "shadow-country", "salt-road", "archive-forest", "hanging-sea", "weeping-colossus"):
        save(Image.open(canon / rid / "art" / f"{rid}-v3.png"), f"painting-{rid}-v3", maxw=1280, q=88)


def b1_normal_play():
    """27 Oct: B1 packaged proof, public-demo REPORT.md Coordinator 12:58.

    A Development launch capture, not a public demo or a coast-road frame.
    The signed Shipping test has no matching gameplay capture here.
    """
    run = FG / "review/longroad/package-check-b1dev"
    save(Image.open(run / "launch-longroad.png"), "b1-longroad-arrival")


def coast_par2():
    """28 Oct: packaged par2 walk and jetty frames, Coordinator gate 04:09.

    These are package proof captures, not the later editor sea/door candidates.
    L1 coast-road gate: public-demo REPORT.md, 27 Oct 18:40.
    """
    run = FG / "tools/diag/coordinator/par2/package"
    picks = {
        "proofs/walk/W02-leg1-end-to-leg2-end.png": "par2-causeway",
        "proofs/walk/W07-landing-to-the.png": "par2-road-stance",
        "gapwalk/GAP-walk-east-through-the-gap-05.png": "par2-settlement-jetty",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def weather_par7():
    """28 Oct: par7 packaged proof frames; Coordinator gate 14:41.

    Sea and settlement look remain candidates for Nic, as the post states.
    No later par8 project candidates are included.
    """
    run = FG / "tools/diag/coordinator/par7/package"
    picks = {
        "proofs/continue-quay.png": "par7-harbour-sea",
        "proofs/walk/W08-the-to-upper-03.png": "par7-longroad-trees",
        "gapwalk/GAP-walk-east-through-the-gap-05.png": "par7-settlement-shore",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def hall_par9():
    """29 Oct: par8/par9 gates; par9 close 03:45, reviewer 03:42.

    Hall and river are package captures. S2 is the integrated par9 review
    suite, manually checked by the reviewer; no par10 candidates included.
    """
    run = FG / "tools/diag/coordinator/par9"
    picks = {
        "package/inside/E-enter-12.png": "par9-hall-inside",
        "package/water/P2-strip-08.png": "par9-river-wind",
        "suites/parity-fixed/S2-ridge-over-town.png": "par9-settlement-paths",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def household_par10():
    """29 Oct par10 package, clean launch gate 06:54 CDT; reviewer 06:57.

    Both frames come from the packaged household proof, exit 0. Nic has not
    accepted par10. Keepers' Cove is Nic's 30 Oct name, not this build's label.
    """
    run = FG / "tools/diag/coordinator/par10/package/household"
    picks = {
        "E-enter-facing-in.png": "par10-household-inside",
        "K-back-at-the-door.png": "par10-household-door",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def regions_par12():
    """30 Oct par11/par12 gates, including the 23:46 CET picker follow-up.

    All four picks are par12 packaged captures. High Pass and desert sheets
    are complete with exit 0; picker PASS 6/6. Nic's acceptance remains open.
    No later editor work or concept art is included.
    """
    run = FG / "tools/diag/coordinator/par12/package"
    picks = {
        "highpass/C0-painting.png": "par12-highpass-terrace",
        "highpass/D2-the-room.png": "par12-highpass-refuge",
        "desert/02b-kai-at-arrival.png": "par12-desert-arrival",
        "picker/shots/HighresScreenshot03780.png": "par12-highpass-picker",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def highpass_par13():
    """31 Oct par13 gate 04:58 CET, reviewer 05:13 and corrections 05:20.

    All picks are package captures: High Pass sheet exit 0 and picker PASS
    6/6. Wedge reduced, not removed; human acceptance remains open.
    """
    run = FG / "tools/diag/coordinator/par13/package"
    picks = {
        "highpass/W1-stair-and-arm.png": "par13-highpass-flowers",
        "highpass/C0-painting.png": "par13-highpass-terrace",
        "picker/shots/HighresScreenshot03974.png": "par13-highpass-arrival",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def par13_playtest():
    """Nic's 31 Oct par13 playtest, adopted by Coordinator at 16:43 CET.

    These are Nic's screenshots of the already gated par13 package, not
    par14 candidate frames. Preserve their framing and show the defects.
    """
    run = FG / "briefs/2026-10-27-parallel-world/nic-par13-picks"
    picks = {
        "01-highpass-arrival-lavender-slab.jpg": "par13-playtest-cliff",
        "03-highpass-flowers-chips.jpg": "par13-playtest-flowers",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def par14_package():
    """1 Nov: exact par14 Development package, clean launches/exits reviewed.

    Combined verdict at 02:33 CET retains the 1280 timing exception. Nic's
    later notes keep the flowers, not the whole vista. No par15 media.
    """
    run = FG / "tools/diag/coordinator/par14/package"
    picks = {
        "highpass/N1-walk-to-refuge.png": "par14-refuge-approach",
        "highpass/C0-painting.png": "par14-highpass-lake",
        "highpass/F2-petal-player-close.png": "par14-highpass-flowers",
        "systems-a1/lantern-on/H-inside-warm-pool.png": "par14-household-lantern",
        "par14-pkg-town-fixed-a1/C1-painting4.png": "par14-church-square",
    }
    for src, name in picks.items():
        save(Image.open(run / src), name)


def rex_par15():
    """Par15 A1 package, A2 independent review and bounded Root acceptance.

    Default spawn is ordinary startup. Catch-up follows diagnostic Kai relocation
    with Kai Ghost mode; these frames do not establish normal traversal or final art.
    Only remove the 32px OS title bar from the inspected 1280x752 captures.
    """
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex/package-runtime-a2")
    picks = {
        "default-spawn/frame-0020.jpg": "par15-rex-spawn",
        "clear-run-catch-up/frame-0020.jpg": "par15-rex-approach",
        "clear-run-catch-up/frame-0055.jpg": "par15-rex-near",
    }
    for src, name in picks.items():
        img = Image.open(run / src)
        assert img.size == (1280, 752), (src, img.size)
        save(img.crop((0, 32, img.width, img.height)), name)


def rex_returns_par15():
    """2 Nov packaged Rex checkpoints, reviewed A2 and Nic's later look verdict.

    A4-v21-a2 has separate clean launch/exit evidence; the a6 picture belongs
    to an interrupted, fully restored session, not a passed traversal case.
    A2 door and battle returns have their own bounded independent reviews.
    Crop only the OS title bar from each inspected original.
    """
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex")
    picks = {
        "rexcheck-town-stairs-slopes-a2-a6/09-south-approach.png": "par15-rex-church",
        "rexcheck-battle-a1/08-post-victory-rex.png": "par15-rex-battle-return",
        "rexcheck-camera-town-a1/leave-refuge/frame-0036.jpg": "par15-rex-refuge-return",
    }
    for src, name in picks.items():
        img = Image.open(run / src)
        assert img.size == (1280, 752), (src, img.size)
        save(img.crop((0, 32, img.width, img.height)), name)


def rex_wake_v22():
    """2 Nov Game22 package: mechanical wake passes, visual blackout stays open.

    Battle22 A2 review supports returned pair and flat-road resumption only.
    Retain the visible transition and failed town stairs; crop OS title bar only.
    No private face trials or prospective Source23 material is included.
    """
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex")
    picks = {
        "rexcheck-battle-v22-a2/ops-0420-battle-waking.jpg": "par15-v22-wake-return",
        "rexcheck-battle-v22-a2/ops-0417-battle-waking.jpg": "par15-v22-wake-transition",
        "rexcheck-town-v22-a1/20-upper-lookback.jpg": "par15-v22-stairs-lookback",
    }
    for src, name in picks.items():
        img = Image.open(run / src)
        assert img.size == (1280, 752), (src, img.size)
        save(img.crop((0, 32, img.width, img.height)), name)


def rex_high_pass_v23():
    """3 Nov clean Game23 High Pass pilot; no full-route acceptance.

    Two inspected originals from the independently reviewed A3 pilot.
    Remove only the 32px OS title bar; preserve the Development label.
    """
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex/rexcheck-high-pass-v23-a3")
    picks = {
        "ops-0032-hp-approach-00.jpg": "par15-v23-high-pass-approach",
        "ops-0101-hp-approach-02-lookback.jpg": "par15-v23-high-pass-lookback",
    }
    for src, name in picks.items():
        img = Image.open(run / src)
        assert img.size == (1280, 752), (src, img.size)
        save(img.crop((0, 32, img.width, img.height)), name)


def par16_battle_life_b2():
    """3 Nov packaged par16: B1 battle and B2 resident preview.

    Original PNG hashes match combined-screenshot-manifest.json.
    Both source sessions have reviewed normal exits and restored user state.
    Preserve the full game image and HUD; do not imply visible cleaning.
    """
    import hashlib
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex/Par16")
    picks = [
        ("combined-b1-runtime-a1/evidence/ScreenShot00005.png",
         "par16-b1-battle-ready", "266a673a63a8303f71fe9e618aee6b6c09fb7cd0b874fc1b3539ee9f50ff20cd"),
        ("combined-b2-runtime-a1/evidence/ScreenShot00014.png",
         "par16-b2-edith-and-tom", "8f1d2e76ecd6fb74433649b9dfd312d9a0faff516ebe908bc96ece83fa0636b8"),
    ]
    for src, name, digest in picks:
        original = run / src
        assert hashlib.sha256(original.read_bytes()).hexdigest() == digest
        img = Image.open(original)
        assert img.size == (1280, 720), (src, img.size)
        save(img, name)


def par16_evening_b5():
    """4 Nov gated B3/B4/B5 package originals, full frame and HUD retained.

    B3 lowered pose has obscured legs; B4 battle/street and B5 mending/return
    carry their own evidence limits. Verify every original against its manifest.
    """
    import hashlib
    import json
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex/Par16")
    picks = [
        ("b3-life-a2-packaged-runtime-a2", "ScreenShot00100.png", "par16-b3-kneeling"),
        ("b4-life-a2-packaged-runtime-a1", "ScreenShot00008.png", "par16-b4-dissolving"),
        ("b4-life-a2-packaged-runtime-a1", "ScreenShot00013.png", "par16-b4-street-conversation"),
        ("b5-life-a3-packaged-runtime-a1", "ScreenShot00003.png", "par16-b5-evening-mending"),
        ("b5-life-a3-packaged-runtime-a1", "ScreenShot00006.png", "par16-b5-well-return"),
    ]
    for folder, filename, name in picks:
        manifest = json.loads((run / folder / "screenshot-manifest.json").read_text())
        if "files" in manifest:
            records = {Path(row.get("file", row.get("retained", ""))).name: row for row in manifest["files"]}
        else:
            records = manifest
        original = run / folder / "evidence" / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == records[filename]["sha256"]
        img = Image.open(original)
        assert img.size == (1280, 720), (filename, img.size)
        save(img, name)



def par16_close_b8():
    """Reviewed B6-B8 originals, complete frames and HUD retained.

    B6 A1 pictures remain valid visual evidence despite its isolation failure;
    clean exit/save checks belong to the separate A3 run. B7 A1 watchdog exit
    is not a normal menu quit. The post preserves both limits.
    """
    import hashlib
    import json
    run = Path("/Volumes/Agent Workspace/Chimera/ModelWork/Rex/Par16")
    picks = [
        ("b6-life-a4-packaged-runtime-a1", "evidence", "screenshot-manifest.json", None, "ScreenShot00024.png", "par16-b6-remaining-dirt", (1600, 900)),
        ("b6-life-a4-packaged-runtime-a1", "evidence", "screenshot-manifest.json", None, "ScreenShot00025.png", "par16-b6-swept", (1600, 900)),
        ("b7-life-a5-packaged-runtime-a1", "screenshots", "ROOT-CHECKS.json", "screenshots", "ScreenShot00011.png", "par16-b7-reed-net", (1280, 720)),
        ("b8-life-a5-packaged-runtime-a3", "screenshots", "ROOT-CHECKS.json", "native_screenshots", "ScreenShot00001.png", "par16-b8-charge", (1280, 720)),
        ("b8-life-a5-packaged-runtime-a3", "screenshots", "ROOT-CHECKS.json", "native_screenshots", "ScreenShot00002.png", "par16-b8-heavy-strike", (1280, 720)),
    ]
    for folder, subdir, manifest_name, key, filename, name, size in picks:
        manifest = json.loads((run / folder / manifest_name).read_text())
        rows = manifest[key] if key else manifest
        records = {Path(row.get("name", row.get("file", ""))).name: row for row in rows}
        original = run / folder / subdir / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == records[filename]["sha256"]
        img = Image.open(original)
        assert img.size == size, (filename, img.size)
        save(img, name)


def salt_road_checkpoint1():
    """Nic: looks good for now, REPORT 5 Nov 21:20; CP1 only.

    Read the retained CP1 package outputs, not the changing CP2 package folder.
    Pin inspected originals; retain the full frame, including composition gaps.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round2/prev/2228"
    picks = [
        ("package-salt", "C1-kai-eye.png", "salt-road-cp1-arrival", "3d88ef0bc6b11f3d3518addfd2b79246f9a19a446ee3435e6218600844df50bd"),
        ("package-salt", "KP-mid.png", "salt-road-cp1-kesler-pi", "d0089fadef152734385528fe0218a518e5efb14014f2a060ffc02d7c87a31937"),
        ("package-walk", "W04-to-x+0.png", "salt-road-cp1-corridor", "287ba57487e71ed2ab7a077b6e1d8e2866370c524f2c637bc804e143263719e1"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        manifest = json.loads((evidence / "manifest.json").read_text())
        assert result["complete"] and result["exit_code"] == 0
        assert result["original_user_files_equal"]
        assert manifest["complete"] and any(row["frame"] == filename for row in manifest["shots"])
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)


def salt_road_checkpoint2():
    """CP2 packaged checks complete; reviewer PASS-with-findings, Nic on hold.

    Full frames preserve the unfinished mouth and spur composition. Pin the
    inspected bytes because the coordinator package directory can later rotate.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round2/package"
    picks = [
        ("salt", "C1-kai-eye.png", "salt-road-cp2-arrival", "43f547c1e6af75f7370f9293455a117f76312702862f5e99f671697dd9bc4762"),
        ("salt", "KP-E3-threshold.png", "salt-road-cp2-threshold", "a1888d0818c9aaa7d084d52c53f719920fd222e9f81c796929e77e5d63333da6"),
        ("walk", "09-threshold-push-07.png", "salt-road-cp2-mouth", "a6d06f3e2203bd1e7d6e52ff768343f071196c39e2ac0fea4810816d7ff56fed"),
        ("walk", "10-threshold-end-back-view.png", "salt-road-cp2-spurs", "d0ae359fd78c14dee1acde6287f578fc1d41695382c270f7e6fe1b167febbccf"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        manifest = json.loads((evidence / "manifest.json").read_text())
        assert result["complete"] and result["exit_code"] == 0
        assert result["original_user_files_equal"]
        frames = {row["frame"] for row in manifest["shots"]}
        frames.update(Path(f["file"]).name for row in manifest["shots"] for f in row.get("frames", []))
        assert manifest["complete"] and filename in frames
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)


def high_pass_hp1():
    """HP-1, 6 November: clean packaged launch; full walk review FAIL.

    REPORT 23:52 and reviewer 23:54:35 authorize only a limited terrace/art
    preview. Capture completion is not walk acceptance. Full frames retain the
    stair escape and obstructed lookout return; no crop hides either defect.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round3/package"
    picker = json.loads((run / "picker/RESULT.json").read_text())
    assert picker["exit_code"] == 0 and picker["original_user_files_equal"]
    picks = [
        ("hp", "C0-painting.png", "hp1-terrace", "c12d65f45a81644b8d1ed3c56dff2c9d8d70e32f666ad7271e484025177cbd1b"),
        ("walk", "32-stair-end-push-20s-04.png", "hp1-stair-escape", "0fddc3efda898a1dcc9de5d65a8fcb916028d016c0865b6f73a7179cf2101e8f"),
        ("walk", "21-lookout-push-20s-04.png", "hp1-lookout-drop", "9487f04647ad4fa8625bcb0c46b86c41202ee4764fa4946e11595476350e540a"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        manifest = json.loads((evidence / "manifest.json").read_text())
        assert result["complete"] and result["exit_code"] == 0
        assert result["original_user_files_equal"]
        frames = {row["frame"] for row in manifest["shots"]}
        frames.update(Path(f["file"]).name for row in manifest["shots"] for f in row.get("frames", []))
        assert manifest["complete"] and filename in frames
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)


def hp1b_b9_rex_w1():
    """7 Nov: Nic accepted HP-1b/B9; W1 has a clean packaged launch.

    Gates: round-3 REPORT 08:58 and round-4 REPORT 11:32. HP frames are
    from the continuous 29-target walk, not the independently seeded sheet.
    B9 uses fixed-step scripted input; W1 does not prove Rex visible on return.
    Pin inspected bytes because coordinator directories can rotate.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator"
    picks = [
        ("round3/package/walk", "04-door-in-02.png", "hp1b-refuge-entry", "35a53ae9ca2dbf578c156de77c62e8f7e7377eadccc323f2c9b42d777a87d20a"),
        ("round3/package/walk", "21-lookout-push-20s-04.png", "hp1b-lookout-stop", "103446b264bdc81fcdb020dd13bfd3c57a6e1b63e862b2d39b05e841be17a4c3"),
        ("round3/package/walk", "32-stair-end-push-20s-02.png", "hp1b-stair-stop", "87c86810ef485ca9a6e54fd0f872d2a9f4635e0e196619fa71e6e5c2f6bcf21b"),
        ("round3/package-b9/normal-dense", "HighresScreenshot00212.png", "b9-next-kai-defend", "16f658a384c2309463e318a925329bf725f517a705f59a16f31558463051301a"),
        ("round4/package-w1/b9", "HighresScreenshot00000.png", "w1-rex-river", "5776de6f180a63ccc87d2327af3821374643c79c0a4c462e1e6738781f5f319b"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        assert result["exit_code"] == 0 and result["original_user_files_equal"]
        if folder.endswith("/walk"):
            manifest = json.loads((evidence / "manifest.json").read_text())
            frames = {row["frame"] for row in manifest["shots"]}
            frames.update(Path(f["file"]).name for row in manifest["shots"] for f in row.get("frames", []))
            assert result["complete"] and manifest["complete"] and filename in frames
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)


def a2_withdrawn_run8():
    """7 Nov A2 run 8: packaged clean launches, then withdrawn, NOT accepted.

    COMMON.md coordinator 21:32:16 records the place circle claiming Havenwood
    and restoration of the previous project state. Publication gate is the
    retained clean package launch, not acceptance of the road or save labels.
    These are archived package-walk frames, never replacement-run evidence.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round4/prev-w2/run8-placecircle/package-w2"
    for folder in ("walk", "picker-High-Pass-road-1", "picker-High-Pass"):
        result = json.loads((run / folder / "RESULT.json").read_text())
        assert result["exit_code"] == 0 and result["original_user_files_equal"]
    evidence = run / "walk"
    manifest = json.loads((evidence / "manifest.json").read_text())
    assert manifest["complete"]
    frames = {row["frame"] for row in manifest["shots"]}
    picks = [
        ("020-out.png", "a2-run8-road", "a52e164d9a5ad07bffa37011783ebaf2e7cfd1d9aad0d3c064ae818f071eeeff"),
        ("038-out.png", "a2-run8-end", "d96afa7c51873c7a82e04df39aabb20afeb0546efd031f67db3d435a1ee25529"),
        ("076-return.png", "a2-run8-cove-return", "f343e0eb6082fd88ce6a4bbf8b60333be63a114fd5e8c33e81219adb51109bc2"),
    ]
    for filename, name, expected in picks:
        original = evidence / filename
        assert filename in frames
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)



def shadow_country_w4():
    """8 Nov W4 B4a: clean packaged walk/ferry checks, Nic acceptance unrecorded.

    REPORT 09:46; retained W4 RESULTs exit 0 and originals unchanged.
    These frames do not illustrate the separate W3 campaign Continue test.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round4/package-w4"
    picks = [
        ("ferry", "F00-outside-stand.png", "sc-w4-ferry-outside", "a408b4f952b52429cc6ffbbe9ba2a18fd14cd755e6c73fbd1644817887a07b8f"),
        ("reveal", "V-hint-pocket-eye.png", "sc-w4-water-hint", "4acc7999d6b00dc36c4f676eb2fc7867245a2b16c293d201e6a62e9bd3da7daf"),
        ("reveal", "V-wide-square-eye.png", "sc-w4-wide-water", "fb6713a7611523e919425368f67a1379283f888c57c0d805ef46912d0d8e9a33"),
        ("ferry", "F02-inside-settled.png", "sc-w4-ferry-across", "435510451f3515984e365bc3a5c855479459d436eb50ede40f53e9b4f58cc314"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        manifest = json.loads((evidence / "manifest.json").read_text())
        assert result["exit_code"] == 0 and result["original_user_files_equal"]
        assert manifest["complete"]
        assert filename in {shot["frame"] for shot in manifest["shots"]}
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)



def a3_rex_passage():
    """8 Nov W5 run 2: packaged road 2 and real close passage, not following.

    REPORT 15:13. The friendly body overlap is an explicit visible tradeoff.
    Only retained W5 frames; no road-3 or uninstalled sky trial images.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round4/package-w5"
    picks = [
        ("pilot", "005a-passage-return-08.png", "a3-rex-overlap", "82d151e8f4efc8ef3f10a092e54b2582e4cf6c4095ae21a9ade9a6db22b5773a"),
        ("pilot", "005a-passage-return-16.png", "a3-rex-passed", "1450d57f70cb31127dacf2a4e61ac425ada2d0acb239d4439d84661b214f0583"),
        ("walk", "028-out.png", "a3-road-end", "b1ac6e68a85385cf4218bcf00e5228ad9c91a4a902cda20674144eb2fac4621a"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        manifest = json.loads((evidence / "manifest.json").read_text())
        assert result["exit_code"] == 0 and result["original_user_files_equal"]
        assert manifest["complete"]
        frames = {shot.get("frame") for shot in manifest["shots"]}
        frames.update(Path(f["file"]).name for shot in manifest["shots"] for f in shot.get("frames", []))
        assert filename in frames
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)



def map_m1():
    """9 Nov M1 packaged map preview; function checks pass, cost gate fails.

    COMMON 10:01 and REPORT Systems 10:12 retain the performance limitation.
    Only completed F2 Courtyard / F3 Salt Road frames, never staged M r2 art.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round5/package-m1"
    picks = [
        ("f2-courtyard", "HighresScreenshot00010.png", "m1-full-map", "1987c387a166758e75838328143cf9239fdb765356aa6d8a3ffde4dac19856f1"),
        ("f2-courtyard", "HighresScreenshot00002.png", "m1-courtyard-mini", "507c4570a4bf92b5a15a63bc0c4cf078a950c4a54705378ca1e8e8e573b27c1e"),
        ("f3-Salt-Road", "HighresScreenshot00018.png", "m1-salt-mini", "ed0cbd5227d6ef7303a4085d62aa6cdb134a0fd6a7603880853bc9c78d430ca1"),
    ]
    for folder, filename, name, expected in picks:
        evidence = run / folder
        result = json.loads((evidence / "RESULT.json").read_text())
        assert result["exit_code"] == 0 and result["original_user_files_equal"]
        assert filename in result["shots"]
        original = evidence / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900), (filename, img.size)
        save(img, name)



def approach_run18():
    """12 Nov run18: clean packaged picker; editor walk passed, packaged walk unrun.

    COMMON 10:30 retains tool failure and documented camera05 exception.
    Editor frames are from this packaged checkpoint, labelled as editor proof.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round5/a2/runs/20261112-065628"
    receipt = json.loads((run / "package/picker/RESULT.json").read_text())
    assert receipt["exit_code"] == 0 and receipt["original_user_files_equal"]
    assert "HighresScreenshot00000.png" in receipt["shots"]
    picks = [
        ("evidence/spec-pilot-shore/00-shore-first80-return.png", "a2r18-shore", "224b56e5e554fc28415bc5d1419d45b1a0037b7ecf9ae1beb4b898a58d221e6b"),
        ("evidence/spec-pilot-stair/03-stair-cut-part-01-of-02.png", "a2r18-stair", "b545c7a9150d828b2d9a8eda54b7c9b180d0dfcff7e6b0bb491f5b04740fcaf8"),
        ("package/picker/HighresScreenshot00000.png", "a2r18-arrival", "a8647ba7ab791d53a0c6136707499599be1a54f67a5b8aef02872f14b2006779"),
    ]
    for relative, name, expected in picks:
        original = run / relative
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def mainland_r2():
    """R2 clean packaged launch, 13 Nov; Coordinator look FAIL, Nic art pending.
    Same-checkpoint editor harbour captures, not packaged harbour-walk proof.
    """
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round5/r2s/runs/20261112-234731"
    receipt = json.loads((run / "package/picker/RESULT.json").read_text())
    assert receipt["exit_code"] == 0 and receipt["original_user_files_equal"]
    for filename, name, expected in [
        ("02-quay-along.png", "r2s-quay", "516d5cd44ed01f812d4bf6567eccda8e2036f18cbc92c78ca00de4096ad88b0c"),
        ("04-water-wide.png", "r2s-water", "1ed580e3a5cc02b647632f219edcd1546ec19b2a95acdfbe23d8319fdc341e6e"),
    ]:
        original = run / "evidence/harbour" / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def approach_r2m():
    """13 Nov technical-green package; painting match and Nic acceptance open."""
    import hashlib
    import json
    run = FG / "tools/diag/coordinator/round5/a2/runs/20261113-091247-r2m"
    for group in ("picker", "walk", "art"):
        receipt = json.loads((run / "package" / group / "RESULT.json").read_text())
        assert receipt["exit_code"] == 0 and receipt["original_user_files_equal"]
    for filename, name, expected in [
        ("art/S3-painting.png", "a2m-shore", "e7ec07a29b06e6b614e258c44777dc10b7f2e763fbf1043a899f234922ee051a"),
        ("art/S4-winding.png", "a2m-winding", "7a8092e111bd0a9977d21c7a7f28ab6a30365356d24359037ae8fd58d48cba2c"),
        ("walk/73-arrival-shore-return.png", "a2m-walk", "4c5b4ec1394f92460ff1f202c2cbf33d5bd57650a2fe56406ab02c2ce29b08ec"),
    ]:
        original = run / "package" / filename
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def proceed_nov15():
    """Nic's 15 Nov 10:28 proceed verdict: r8 run6 and G1 run10 game views.
    These are restored art probes, not a combined packaged walking proof.
    """
    import hashlib
    import json
    evidence = Path('/Volumes/Agent Workspace/Chimera/evidence/round5')
    shore = evidence / 'a2/runs/20261115-022644-r8-art-probe'
    ground = evidence / 'g1r3-art/runs/20261114-202722-g1r3-art'
    for run in (shore, ground):
        receipt = json.loads((run / 'RESULT.json').read_text())
        assert receipt['status'] == 'ART_CAPTURE_AND_RESTORE_PASS_NOT_ART_ACCEPTANCE'
        assert receipt['exit_code'] == 0 and receipt['restore_exit_code'] == 0
    for original, name, expected in [
        (shore / 'evidence/views/S4-close.png', 'r8-stair-close', '878d82a03a485d9dbdb7d2016eec41b2a51830c1cf704c4d4ba3a0838915b349'),
        (shore / 'evidence/views/S3-painting.png', 'r8-shore', '9864647b462bb1c69e67bb53fc30db1b7b862d268237187d761f6aec04962e50'),
        (ground / 'evidence/G1/fixed/P1-open-uplands/P1-open-uplands.png', 'g1-uplands', '20fe80d377daed8ca02e0b7074129cfe4743aa28b69817c9aa322ff658d163c2'),
    ]:
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def r8_kept_nov17():
    """Trial3 frames bound to the exact r8 content Nic chose to retain on 17 Nov.
    Internal editor captures, not a new public package or finished-art claim.
    """
    import hashlib
    import json
    runs = Path('/Volumes/Agent Workspace/Chimera/evidence/round5/a2/runs')
    trial = runs / '20261115-184818-r8-land-trial'
    landed = json.loads((runs / '20261117-230836-r8-land-trial/RESULT.json').read_text())
    assert landed['status'] == 'R8_LANDED_EXACT_RUN6_CONTENT'
    assert landed['trial'] == str(trial) and landed['save_comparison_equal']
    assert hashlib.sha256((trial / 'RESULT.json').read_bytes()).hexdigest() == landed['trial_result_sha256']
    decision_path = FG / 'tools/diag/coordinator/round5/r8c/DECISION-r8-commit.json'
    assert hashlib.sha256(decision_path.read_bytes()).hexdigest() == landed['manual_decision_sha256']
    decision = json.loads(decision_path.read_text())
    assert decision['painting_views_match_run6_content'] and decision['frame_time_acceptable']
    assert decision['ABA']['performance_acceptable'] and decision['ABA']['offscreen_regime_comparable']
    auto = json.loads((trial / 'TRIAL-AUTO.json').read_text())
    assert hashlib.sha256((trial / 'TRIAL-AUTO.json').read_bytes()).hexdigest() == decision['trial_auto_sha256']
    for relative, name, expected in [
        ('spec-pilot-stair/S4L-stair-000.png', 'r8-kept-stair', '24dd04590569245730d6d2c2150e4a84f1899a893c08132a66595c7692b5758e'),
        ('spec-pilot-shore/01-shore-first80-return.png', 'r8-kept-shore', 'cac3b38d152e3c28bdfc89178fcc06b2aea6c2a36a4d65590afe7e466fd7f915'),
    ]:
        original = trial / 'evidence' / relative
        manifest = original.parent / 'manifest.json'
        key = str(manifest.relative_to(trial / 'evidence'))
        assert hashlib.sha256(manifest.read_bytes()).hexdigest() == auto['evidence'][key]
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def kai_package_nov22():
    """First 22 Nov K package: clean launch checks, NOT Nic acceptance/landing.

    COMMON 22 Nov 03:17 records the later interaction-checker failure and restore;
    06:42 records a startup crash in the separate successor package.
    """
    import hashlib
    import json
    run = Path('/Volumes/Agent Workspace/Chimera/evidence/round5/kai-move/runs/20261122-002115-land-r3-r8')
    result = json.loads((run / 'RESULT.json').read_text())
    assert result['status'] == 'PREVIEW_TECHNICAL_STEPS_PASSED_NOT_NIC_ACCEPTANCE'
    closure = json.loads((run / 'CLOSURE.json').read_text())
    assert all(closure[k] for k in ('restored', 'protected_scopes_equal', 'original_user_files_equal', 'owned_gone'))
    binary = json.loads((run / 'PACKAGED-BINARY.json').read_text())
    assert binary['sha256'] == '6f2bc208a42ec3e2dbe2466f07cb1204cda4917993172890e56deb5fe7248903'
    executable = Path(binary['app']) / 'Contents/MacOS/ChimeraKai'
    assert hashlib.sha256(executable.read_bytes()).hexdigest() == binary['sha256']
    events = [json.loads(line) for line in (run / 'state.jsonl').read_text().splitlines()]
    for step in ('packaged-flat', 'packaged-door-regression', 'battle-packaged'):
        closed = [e for e in events if e.get('event') == 'CLOSED' and e.get('output') == str(run / 'evidence' / step)]
        assert len(closed) == 1
        assert closed[0]['exit_code'] == 0 and closed[0]['issue'] is None
        assert closed[0]['original_user_files_equal'] and closed[0]['owned_gone']
    for relative, name, expected in [
        ('packaged-flat/02-run-start-stop.png', 'kai-nov22-courtyard', 'c45eaafc2e41546e25bb511787d94caf5fc59abee010a8f740eff52b8bbbfe31'),
        ('packaged-door-regression/02-after-real-door-use.png', 'kai-nov22-shop', 'af93d7889db956880b31220c59ece890c47a75765260c21c3bd97cdd9bd6c117'),
    ]:
        original = run / 'evidence' / relative
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def olive_clearance_nov22():
    """Nic-approved olive r3: original trial views, landed internally 22 Nov.

    COMMON 20:45 records Nic's decision; 22:02 records the exact landing.
    The clearance decision does not accept the wider High Pass art.
    """
    import hashlib
    import json
    runs = Path('/Volumes/Agent Workspace/Chimera/evidence/round5/a2/runs')
    trial = runs / '20261122-031804-r8-land-trial'
    land = runs / '20261122-215331-r8-land-trial'
    result_path = land / 'RESULT.json'
    assert hashlib.sha256(result_path.read_bytes()).hexdigest() == '90bfd90d852d1f10dc5d1b4dea355dab463c1eb71b9e876ebf47474663e093b2'
    result = json.loads(result_path.read_text())
    assert result['status'] == 'OLIVE_LANDED_SOURCE_BOUND'
    assert result['phase_error'] is None and result['restore_error'] is None
    receipt_path = land / 'evidence/LAND-DECISION.json'
    assert hashlib.sha256(receipt_path.read_bytes()).hexdigest() == result['evidence']['evidence/LAND-DECISION.json']
    decision = json.loads(receipt_path.read_text())['decision']
    assert decision['accept_local_tree_change'] is True
    assert decision['packet_sha256'] == result['packet']
    assert decision['trial_case'] == str(trial)
    assert all(decision['camera_clear'][k] for k in ('pop053', 'edge-pole'))
    assert all(decision['painting_composition_preserved'][k] for k in ('S3-painting', 'S4-painting', 'S4-close', 'S4-winding'))
    assert hashlib.sha256((trial / 'RESULT.json').read_bytes()).hexdigest() == decision['trial_result_sha256']
    trial_result = json.loads((trial / 'RESULT.json').read_text())
    assert trial_result['restored'] and trial_result['phase_error'] is None
    assert trial_result['restore_error'] is None
    for relative, name, expected in [
        ('identity-edge-pole/edge-pole-exact-retained-pov.png', 'olive-nov22-clear-stair', '30db130b8475efc1869ba6b3af83f4e1aec22d24e7ca0fab1a18e4bf31e0e2a8'),
        ('identity-pop053/pop053-exact-retained-pov.png', 'olive-nov22-clear-lake', '067d75faeca3d507e7ef5940e4f95b13dc385d25bc2c8e35abe6e6f9e4af8dc0'),
    ]:
        original = trial / 'evidence' / relative
        manifest = original.parent / 'manifest.json'
        key = str(manifest.relative_to(trial))
        assert hashlib.sha256(manifest.read_bytes()).hexdigest() == trial_result['evidence'][key]
        assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def morning_directions_nov23():
    """Nic's 23 Nov 06:37 direction approvals, recorded in round5 COMMON.

    Exact distant r3 and near r3b trials only. Both restored; approval to
    proceed is not final painting acceptance, integration or a public release.
    """
    import hashlib
    import json
    root = Path('/Volumes/Agent Workspace/Chimera/evidence/round5')
    distant = root / 'landscape-next/distant-r3-post-olive-r3/runs/20261123-000923-hp-distant-r3-post-olive-r3'
    near = root / 'a2/runs/20261123-050812-r8-land-trial'
    for case, digest in [
        (distant, '4189637cec98628e8f5af564b9107cbca60c482f0b429f29a30744b65162858d'),
        (near, '67d9416d42a9c6ba8115c34d9aadeae4cc42e18efee6624319ffd0296d83ac88'),
    ]:
        assert hashlib.sha256((case / 'RESULT.json').read_bytes()).hexdigest() == digest
    far_result = json.loads((distant / 'RESULT.json').read_text())
    assert far_result['exact_restored'] and far_result['phase_exit_code'] == 0
    assert not far_result['live_keep_step']
    near_result = json.loads((near / 'RESULT.json').read_text())
    assert near_result['restored'] and near_result['phase_error'] is None
    assert near_result['restore_error'] is None
    acquisition = distant / 'evidence/candidate/painting/ACQUISITION.json'
    assert hashlib.sha256(acquisition.read_bytes()).hexdigest() == '67efd3bdac334ae3f8391bef5d5f892b587ea2e81d095c7be5124d562954c001'
    records = {r['name']: r for r in json.loads(acquisition.read_text())}
    for shot, name in [('S4-painting', 'distance-nov23-stair'), ('S3-painting', 'distance-nov23-lake')]:
        original = distant / 'evidence/candidate/painting' / f'{shot}.png'
        assert hashlib.sha256(original.read_bytes()).hexdigest() == records[shot]['sha256']
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)
    original = near / 'evidence/after-art/S3-close/S3-close.png'
    assert hashlib.sha256(original.read_bytes()).hexdigest() == near_result['captures']['after-art']['images']['S3-close']
    img = Image.open(original)
    assert img.size == (1600, 900)
    save(img, 'shore-nov23-tufts')


def g1_playable_dec6():
    """Combined packaged checkpoint, sealed review 6 December 08:08 CET.

    Original GPU captures are from the identical compiled private clone;
    the packaged app itself received an offscreen smoke check.
    """
    import hashlib
    import json
    case = Path('/Volumes/Agent Workspace/Chimera/evidence/round5/g1-playable-build-20261206/20261206-g1-build-r1')
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round5/g1-playable-build-review-20261206-r1/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == 'cb570fd52f628c98cd63614afbc9fca1e4c48df694247821c0caea47e703c474'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_COMBINED_G1_PLAYABLE_BUILD'
    assert hashlib.sha256((case / 'RESULT.json').read_bytes()).hexdigest() == review['build']['result_json_sha256']
    manifest = json.loads((case / 'shots/manifest.json').read_text())
    assert manifest['complete']
    shots = {shot['name']: Path(shot['file']) for shot in manifest['shots']}
    for shot, name in [('Cove-water-crossing-eye', 'g1-dec6-crossing'),
                       ('P1-open-uplands', 'g1-dec6-uplands'),
                       ('P2-foothill-valley', 'g1-dec6-valley')]:
        img = Image.open(shots[shot])
        assert img.size == (1600, 900)
        save(img, name)


def final_approach_dec7():
    """7 December sealed combined package; original matching-clone GPU frames."""
    import hashlib
    import json
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round5/g1-final-approach-build-review-20261207-r1/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == 'ebd54be1c232cd509301ad61ddf6bdeb74b22696ab9d77ee007ca09896b7c7cd'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_COMBINED_R5_G1_FINAL_APPROACH_PLAYABLE_BUILD'
    packet = Path(review['target_packet']['path'])
    assert hashlib.sha256(packet.read_bytes()).hexdigest() == review['target_packet']['sha256']
    case = Path(review['target_packet']['evidence_dir'])
    for group, shot, name in [
        ('shots-g1', 'S1-cove-hamlet-close', 'route-dec7-cove-dock'),
        ('shots-g1', 'S2-ridge-foot', 'route-dec7-ridge-foot'),
        ('shots-hp', 'S3-dock-caravan-close', 'route-dec7-lakeshore'),
        ('shots-hp', 'S4-painting', 'route-dec7-climb'),
    ]:
        manifest = json.loads((case / group / 'manifest.json').read_text())
        assert manifest['complete']
        original = Path(next(row['file'] for row in manifest['shots'] if row['name'] == shot))
        assert original.read_bytes() == (case / group / (shot + '.png')).read_bytes()
        img = Image.open(original)
        assert img.size == (1600, 900)
        save(img, name)


def act1_dec8():
    """Sealed 8 December integration checkpoint; atlas and diagnostic board only."""
    import hashlib
    import json
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round6/m1-act1-slice-build-review-20261208-r1/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == '92c5b1bb1de6537703413db01ad5dc084858a3e4fcdc286cb69e29444264511b'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_R6_M1_ACT1_SLICE_INTEGRATION_MILESTONE_WITH_EXPLICIT_OPEN_GATES'
    case = Path(review['evidence_dir'])
    assert hashlib.sha256((case / 'RESULT.json').read_bytes()).hexdigest() == review['verified_pins']['RESULT.json']
    for source, name in [
        (case.parent / 'm1-world-map-59reg-r1/ACT1-WORLD-MAP-ATLAS-PREVIEW.png', 'act1-dec8-map'),
        (case / 'boards/STEEP-SWITCHBACK-LANEK-AB-BOARD.png', 'act1-dec8-movement'),
    ]:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == review['verified_pins'][source.name]
        save(Image.open(source), name)


def act1_dec9():
    """9 December reviewed private-clone frames; packaged launch checked separately."""
    import hashlib
    import json
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round6/m1-act1-slice-final-review-20261209-r3/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == 'e52e8cae8184f9145245020a719f233a6217443f53c26c5ef7147924cd136c94'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_FINAL_R6_M1_ACT1_SLICE_RELEASE_CANDIDATE_FOR_NIC_PLAYTEST'
    case = Path(review['evidence_dir'])
    board = case / 'boards/FINAL-M1-LIVE-ENEMIES-AND-REX-BOARD-r3.png'
    assert hashlib.sha256(board.read_bytes()).hexdigest() == review['verified_pins'][board.name]
    # Exact unlabelled panels from the hash-pinned six-panel review board.
    source = Image.open(board)
    for box, name in [
        ((1322, 94, 1962, 454), 'act1-dec9-ridge-hound'),
        ((668, 94, 1308, 454), 'act1-dec9-rex'),
        ((668, 496, 1308, 856), 'act1-dec9-silent-guard'),
    ]:
        save(source.crop(box), name)


def world_dec10():
    """Only spoiler-safe game panels from the sealed 10 December checkpoint."""
    import hashlib
    import json
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round6/colossus-hound-v2-review-20261210/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == '908b4cfed16c3828c2d6af6820b8a051b8b027b20f17e98e59843d919847283b'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_R6_COLOSSUS_V2_VISTA_GROUNDING_AND_RIDGE_HOUND_V2_PROMOTION'
    board = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/colossus-hound-v2-20261210/run-r5/boards/LIVE-COLOSSUS-V2-AND-HOUND-V2-PROOF-BOARD.png')
    assert hashlib.sha256(board.read_bytes()).hexdigest() == 'c962a617c7245af5b98381dd213b934907ec033db3490cb373069b0a1c37c15d'
    source = Image.open(board)
    assert source.size == (1648, 1566)
    # Left panels only: default shrouded Long Road view and the hound close-up.
    # Exclude labels and every late-game reveal panel.
    save(source.crop((16, 104, 816, 554)), 'world-dec10-shrouded-colossus')
    save(source.crop((16, 1100, 816, 1550)), 'world-dec10-ridge-hound')


def world_dec11():
    """Spoiler-safe crops from the sealed overnight sky/population checkpoint."""
    import hashlib
    import json
    receipt = Path('/Volumes/Agent Workspace/Chimera/diag/reviewer/round6/openworld-sky-wave1-review-20261211/RECEIPT.json')
    assert hashlib.sha256(receipt.read_bytes()).hexdigest() == '0b36182dc29a725f819f7cecd8b868a8fda6dc439bf499ff4f3e458ae34eac26'
    review = json.loads(receipt.read_text())
    assert review['verdict'] == 'ACCEPT_R6_OVERNIGHT_WAVE1_OPENWORLD_SKY_AND_POP_PROMOTION'
    board = Path(review['visual_inspection']['board_path'])
    assert hashlib.sha256(board.read_bytes()).hexdigest() == review['visual_inspection']['board_sha256']
    source = Image.open(board)
    assert source.size == (1562, 1956)
    # Unlabelled panels 5, 3 and 7 only; no Colossus reveal or concept panels.
    for box, name in [
        ((14, 1042, 774, 1470), 'world-dec11-homestead'),
        ((14, 570, 774, 998), 'world-dec11-ridge-foot'),
        ((14, 1514, 774, 1942), 'world-dec11-horizon'),
    ]:
        save(source.crop(box), name)


def cities_dec11():
    """Only live game panels from the sealed Kesler Pi checkpoint."""
    import hashlib
    board = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/kesler-pi-20261211/run-r2/boards/LIVE-KESLER-PI-6PANEL-BOARD.png')
    assert hashlib.sha256(board.read_bytes()).hexdigest() == 'da853b113f7983ee62a8954f0d887f19d39f8104cd4ae8701403f2d735ad3c88'
    source = Image.open(board)
    assert source.size == (1562, 1484)
    for box, name in [
        ((788, 98, 1548, 526), 'cities-dec11-kesler'),
        ((14, 1042, 774, 1470), 'cities-dec11-tables'),
        ((788, 1042, 1548, 1470), 'cities-dec11-aethelburg'),
    ]:
        save(source.crop(box), name)


def cove_dec12():
    """r8 technical package checkpoint; visual and play acceptance remain open."""
    import hashlib
    root = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/m2ws-citizens-20261211/run-r8/shots-user/Saved/Screenshots/MacEditor')
    for number, pin, name in [
        (3, 'dc0fd380e071e5b5314ab6b46fe607c15c6cc2c2ac5d6d38e677d811f3496175', 'cove-dec12-square'),
        (1, 'af12e35704458c195ea5dc8a5469692e2dcb29d52adaeaa2f0b42e98e4f3a4a2', 'cove-dec12-causeway'),
    ]:
        frame = root / f'HighresScreenshot{number:05}.png'
        if hashlib.sha256(frame.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Checkpoint frame changed: {name}')
        save(Image.open(frame), name)



def combined_dec14():
    """Approved r9 village and reviewed battle-v2 views, packaged in r10."""
    import hashlib
    root = Path('/Volumes/Agent Workspace/Chimera/evidence/round6')
    frames = [
        ('systems/m2-battle-v2-20261213/run-r4/private-user/Saved/Screenshots/MacEditor/HighresScreenshot00016.png',
         'fb4b36c34ff773bc2aef8a37b1429d3b8c5b2d3ccec3231d0714634703238f4d', 'combined-dec14-battle'),
        ('systems/ws-r9-combined-20261213/run-r2/shots-user/Saved/Screenshots/MacEditor/HighresScreenshot00008.png',
         'ab8d74a1abd7c7d7aa1bc7ef043eb8a8c5c37765f76ead8fd475b82ae1d2a10e', 'combined-dec14-cove'),
        ('systems/ws-r9-combined-20261213/run-r2/shots-user/Saved/Screenshots/MacEditor/HighresScreenshot00015.png',
         '90519c3733783c2a10f41d1527f5954ed402258b570567c404ca50fcd43d828b', 'combined-dec14-laundry'),
    ]
    for relative, pin, name in frames:
        frame = root / relative
        if hashlib.sha256(frame.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Checkpoint frame changed: {name}')
        save(Image.open(frame), name)


def veranda_dec14():
    """Two inspected editor-game views from the packaged r11 checkpoint."""
    import hashlib
    root = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/r11-polish-20261214/run-final-r11/world-user/Saved/Screenshots/MacEditor')
    for number, pin, name in [
        (1, 'a41987dfc66af985094b525dbd4e9588030c4e941d3cdc013e6216f93da08f7b', 'veranda-dec14-stairs'),
        (0, 'a7ec1ae736cb5140bb271d46c97936104e7b09708d593e362c7c1a696bbbd019', 'veranda-dec14-valley'),
    ]:
        frame = root / f'HighresScreenshot{number:05}.png'
        if hashlib.sha256(frame.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Checkpoint frame changed: {name}')
        save(Image.open(frame), name)


def world_dec20():
    """Local Dec 20 draft. Full-resolution sources behind BOARD-R34/R35 and r29–33.

    The manifest records sources and captions. Never crops a proof board or
    changes source art. This flag does not run other historical media batches.
    """
    import json
    volume = Path('/Volumes/Agent Workspace')
    if not volume.is_dir() or volume.stat().st_dev == Path('/Volumes').stat().st_dev:
        raise RuntimeError('Agent Workspace must be mounted')
    manifest = json.loads((Path(__file__).parent / 'dec20-media.json').read_text())
    for item in manifest['images']:
        source = Path(manifest['root']) / item['source']
        with Image.open(source) as image:
            if image.size != (1600, 900):
                raise ValueError(f'Unexpected capture size: {source}')
            target = OUT / (item['name'] + '.jpg')
            if target.exists():
                # Art safety: repeated runs may reproduce this generated copy,
                # but never overwrite unrelated art.
                from io import BytesIO
                buffer = BytesIO()
                image.convert('RGB').save(buffer, format='JPEG', quality=86, optimize=True, progressive=True)
                if target.read_bytes() != buffer.getvalue():
                    raise RuntimeError(f'Existing copy differs; use a new name: {target.name}')
            else:
                save(image, item['name'])



def preview_r90_dec28():
    """r90 editor-game pixels retained in its board; originals were cleaned up.

    Extract exact image rectangles from board90.py, excluding board annotations.
    The r90 release package and its 27 Dec clean launch qualify this checkpoint.
    No enhancement, repainting or later-run images are used.
    """
    import hashlib
    source = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/r90-kesler-pi-interior-residents-20261227/BOARD-R90.png')
    if hashlib.sha256(source.read_bytes()).hexdigest() != 'ceaf90bd4a8f0392e9d51ad18d8de0e9b803de8f6f2a29b72b3108328829ac58':
        raise ValueError('r90 board changed')
    with Image.open(source) as board:
        if board.size != (2644, 2372):
            raise ValueError('Unexpected r90 board size')
        for column, row, name in [
            (2, 1, 'preview-r90-footbridge'),
            (1, 2, 'preview-r90-high-bridge'),
        ]:
            x, y = 16 + column * 876, 196 + row * 540
            if (OUT / (name + '.jpg')).exists():
                raise ValueError('Use a new name instead of overwriting media')
            save(board.crop((x, y, x + 860, y + 484)), name)


import sys
if '--preview-r90-dec28' in sys.argv:
    preview_r90_dec28()
    sys.exit(0)
if '--world-dec20' in sys.argv:
    world_dec20()
    sys.exit(0)
def r12_dec17():
    """Hash-pinned, inspected editor-game frames from the gated r12 run."""
    import hashlib
    root = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/r12-highpass-veranda-20261217/run-r12c')
    picks = [
        ('world', 0, '655d3b8ae03311e2e5fc0e8554bcdc30419909bf75e1a2756f3a15a247577144', 'r12-dec17-gate'),
        ('world', 1, '0608330567e4bcc88a9e366ae120b640913b05f882b86c70e308940df5a406dc', 'r12-dec17-camp'),
        ('world', 2, '0e20ef0d704e5546f4ba12189317659377b5914ad4252764400691987665b184', 'r12-dec17-climb'),
        ('battle', 15, 'b829ef295e2b51b48281c741b662a0e00e33069447477f23138c8f772deb1bec', 'r12-dec17-battle'),
    ]
    for folder, number, pin, name in picks:
        frame = root / f'{folder}-user/Saved/Screenshots/MacEditor/HighresScreenshot{number:05}.png'
        if hashlib.sha256(frame.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Checkpoint frame changed: {name}')
        save(Image.open(frame), name)


def weather_dec17():
    """Inspected, hash-pinned frames from the packaged r13 and r14b checkpoints."""
    import hashlib
    import json
    base = Path('/Volumes/Agent Workspace/Chimera/evidence/round6')
    runs = {
        'r13': ('r13-weather-daynight-20261217/run-r13b', 'shots-daynight'),
        'r14': ('r14-morrowind-rain-road-20261217/run-r14b', 'shots-r14'),
    }
    for key, index, pin, name in [
        ('r13', 1, 'a09bb183beb2bcf2783fb1f83f22f792476ed42b6763cf229099a66b26701cd9', 'weather-dec17-sunset'),
        ('r13', 2, 'bba2aec575ee7af420743552e844e667d88bb4791585ed87ed38c3f944d0f47d', 'weather-dec17-night'),
        ('r14', 2, '9294dab6d910da7210486573f9b0c317663e2510fced3e41f1f33c70cbdd1e71', 'weather-dec17-stairs'),
    ]:
        folder, shots = runs[key]
        run = base / folder
        receipt = json.loads((run / 'RESULT.json').read_text())
        assert receipt['status'].endswith('PROMOTION_AND_VISUAL_PASS')
        assert any(step['step'].startswith('0' + ('4' if key == 'r13' else '5') + '-packaged-smoke') and step['returncode'] == 0 for step in receipt['steps'])
        manifest = json.loads((run / shots / 'manifest.json').read_text())
        assert manifest['complete'] and len(manifest['shots']) == 6
        frame = Path(manifest['shots'][index]['file'])
        if hashlib.sha256(frame.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Checkpoint frame changed: {name}')
        img = Image.open(frame)
        assert img.size == (1280, 720)
        save(img, name)


def weather_followup_dec17():
    """Two inspected editor-game frames; r14c package/launch checked separately."""
    import hashlib
    import json
    run = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/r14-morrowind-rain-road-20261217/run-r14c')
    def pinned(path, digest):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Checkpoint input changed: {path.name}')
        return data
    receipt = json.loads(pinned(run / 'RESULT.json', '19e194eb7f70c17a63d3055369748623094de946e28ec4181d0f83e96267ed72'))
    assert receipt['status'] == 'R6_MORROWIND_RAIN_ROAD_R14C_PROMOTION_AND_VISUAL_PASS'
    assert receipt['codesign_strict'] == 'PASS' and receipt['original_user_equal'] is True
    manifest = json.loads(pinned(run / 'shots-r14c/manifest.json', '4ba13d74100f52e1a4021c0f9c5f72abdc89d1b875b5a06097daa17b3bd48f92'))
    assert manifest['complete'] and len(manifest['shots']) == 6
    for index, digest, name in [
        (0, '8da903cc98ce00ca3d690281188126f1e9a0c11a009af2c4a865dd4455d7ee9b', 'weather-dec17-r14c-rain'),
        (3, 'a93312b2bf2e7b84e1b6d850449c4f31f87cf5815663975dae4619145d8cbbcb', 'weather-dec17-r14c-entry'),
    ]:
        frame = Path(manifest['shots'][index]['file'])
        pinned(frame, digest)
        img = Image.open(frame)
        assert img.size == (1280, 720)
        save(img, name)


def rest_and_roads_dec18():
    """Inspected editor-game views; r15d/r16a packages launched separately."""
    import hashlib
    import json
    base = Path('/Volumes/Agent Workspace/Chimera/evidence/round6')
    runs = {
        'r15': ('r15-world-pop-20261217/run-r15d', 'shots-r15d',
                'ee0620d5208c60ed0e0a6de58087c02b1bc97140aef24b8dbc1125c9b40831bd',
                'ed03adc23481e68f9515067ecea9ccc3017c36227cc711c692afd9b723d98776'),
        'r16': ('r16-world-polish-20261217/run-r16a', 'shots-r16',
                '13c133693307661c0e38646e2fbbfb40e0b083e6fbca07c5a51ae2ab6ce1bca9',
                'b4641fd74dcccfe30a4637ae7c7f5223963ae693e83839feeb6f2e753225e193'),
    }
    def pinned(path, digest):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Checkpoint input changed: {path.name}')
        return data
    for key, index, digest, name in [
        ('r15', 5, '6968ddd58dbaa532f28dc7bdd7d42b41cd3a072b40b38d9e281493413386d373', 'rest-dec18-veranda'),
        ('r16', 4, '798c9faa90db2247112db834913625624806127993e2eab9d72f4ab2efe5f09c', 'rest-dec18-merchant'),
        ('r16', 0, 'c9dfaefffdc2791938d96d678d55887ece1b868a6857610edb64c57dfc91caa3', 'rest-dec18-night'),
        ('r16', 2, '72b8b210b46aa98a598109ec28010d4a7b0c3e9be6b26946908212e7c1367b9e', 'rest-dec18-lake'),
    ]:
        folder, shots, receipt_pin, manifest_pin = runs[key]
        run = base / folder
        receipt = json.loads(pinned(run / 'RESULT.json', receipt_pin))
        assert receipt['status'] == ('R6_WORLD_POP_R15D_PASS' if key == 'r15' else 'R6_WORLD_POLISH_R16_PASS')
        assert receipt['codesign_strict'] == 'PASS' and receipt['original_user_equal'] is True
        assert all(step['returncode'] == 0 for step in receipt['steps'])
        assert any('packaged-smoke' in step['step'] for step in receipt['steps'])
        manifest = json.loads(pinned(run / shots / 'manifest.json', manifest_pin))
        assert manifest['complete'] and len(manifest['shots']) == 6
        frame = Path(manifest['shots'][index]['file'])
        pinned(frame, digest)
        img = Image.open(frame)
        assert img.size == (1280, 720)
        save(img, name)


def viaduct_dec19():
    """Pinned r17c editor-game views; retained package launched separately."""
    import hashlib
    import json
    run = Path('/Volumes/Agent Workspace/Chimera/evidence/round6/r17-rain-viaduct-20261218/run-r17c')
    def pinned(path, digest):
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, path.name
        return data
    receipt = json.loads(pinned(run / 'RESULT.json', '409c5aec8922d3909c9dd702f5ea437763639d865ab2cb3bf1eb12e59a9fc74b'))
    assert receipt['status'] == 'R6_RAIN_VIADUCT_R17_PASS'
    assert receipt['codesign_strict'] == 'PASS' and receipt['original_user_equal'] is True
    assert all(step['returncode'] == 0 for step in receipt['steps'])
    assert any(step['step'] == '06-packaged-smoke-try1' for step in receipt['steps'])
    manifest = json.loads(pinned(run / 'shots-r17/manifest.json', 'de7990a78fa8b261579595e6a6cda2cc09b49fa0dea95813e4eaf3dea0c84d73'))
    assert manifest['complete'] and len(manifest['shots']) == 6
    for index, digest, name in [
        (3, 'b116ee9847618270ffcc058b41a7cf18cfeeb0e0cbafeb781db2e28b9e66f2fa', 'viaduct-dec19-road'),
        (4, '96f3df8bc171aef3f805e140a9b2fbdcbea0bd5af96d1279bf52ffdcd36aa7f7', 'viaduct-dec19-scrub'),
        (5, 'd6834d66064410d4503db669602fd8bedafb51a518f192d35e4d6102ce442348', 'viaduct-dec19-mist'),
    ]:
        frame = Path(manifest['shots'][index]['file'])
        pinned(frame, digest)
        img = Image.open(frame)
        assert img.size == (1280, 720)
        save(img, name)


if '--viaduct-dec19' in sys.argv:
    viaduct_dec19()
    sys.exit(0)

if '--rest-and-roads-dec18' in sys.argv:
    rest_and_roads_dec18()
    sys.exit(0)

if '--weather-followup-dec17' in sys.argv:
    weather_followup_dec17()
    sys.exit(0)
if '--weather-dec17' in sys.argv:
    weather_dec17()
    sys.exit(0)
if '--r12-dec17' in sys.argv:
    r12_dec17()
    sys.exit(0)
if "--veranda-dec14" in sys.argv:
    veranda_dec14()
    sys.exit(0)
if "--combined-dec14" in sys.argv:
    combined_dec14()
    sys.exit(0)
if "--cove-dec12" in sys.argv:
    cove_dec12()
    sys.exit(0)
if "--cities-dec11" in sys.argv:
    cities_dec11()
    sys.exit(0)
if "--world-dec11" in sys.argv:
    world_dec11()
    sys.exit(0)
if "--world-dec10" in sys.argv:
    world_dec10()
    sys.exit(0)
if "--act1-dec9" in sys.argv:
    act1_dec9()
    sys.exit(0)
if "--act1-dec8" in sys.argv:
    act1_dec8()
    sys.exit(0)
if "--final-approach-dec7" in sys.argv:
    final_approach_dec7()
    sys.exit(0)
if "--g1-playable-dec6" in sys.argv:
    g1_playable_dec6()
    sys.exit(0)
if "--morning-directions-nov23" in sys.argv:
    morning_directions_nov23()
    sys.exit(0)
if "--olive-clearance-nov22" in sys.argv:
    olive_clearance_nov22()
    sys.exit(0)
if "--kai-package-nov22" in sys.argv:
    kai_package_nov22()
    sys.exit(0)
if "--r8-kept-nov17" in sys.argv:
    r8_kept_nov17()
    sys.exit(0)
if "--proceed-nov15" in sys.argv:
    proceed_nov15()
    sys.exit(0)
if "--approach-r2m" in sys.argv:
    approach_r2m()
    sys.exit(0)
if "--mainland-r2" in sys.argv:
    mainland_r2()
    sys.exit(0)
if "--approach-run18" in sys.argv:
    approach_run18()
    sys.exit(0)
if "--map-m1" in sys.argv:
    map_m1()
    sys.exit(0)
if "--a3-rex-passage" in sys.argv:
    a3_rex_passage()
    sys.exit(0)
if "--shadow-country-w4" in sys.argv:
    shadow_country_w4()
    sys.exit(0)
if "--a2-withdrawn-run8" in sys.argv:
    a2_withdrawn_run8()
    sys.exit(0)
if "--hp1b-b9-rex-w1" in sys.argv:
    hp1b_b9_rex_w1()
    sys.exit(0)
if "--high-pass-hp1" in sys.argv:
    high_pass_hp1()
    sys.exit(0)
if "--salt-road-checkpoint2" in sys.argv:
    salt_road_checkpoint2()
    sys.exit(0)
if "--salt-road-checkpoint1" in sys.argv:
    salt_road_checkpoint1()
    sys.exit(0)
if "--par16-close-b8" in sys.argv:
    par16_close_b8()
    sys.exit(0)
if "--par16-evening-b5" in sys.argv:
    par16_evening_b5()
    sys.exit(0)
if "--par16-battle-life-b2" in sys.argv:
    par16_battle_life_b2()
    sys.exit(0)
if "--rex-high-pass-v23" in sys.argv:
    rex_high_pass_v23()
    sys.exit(0)
if "--rex-wake-v22" in sys.argv:
    rex_wake_v22()
    sys.exit(0)
if "--rex-returns-par15" in sys.argv:
    rex_returns_par15()
    sys.exit(0)
if "--rex-par15" in sys.argv:
    rex_par15()
    sys.exit(0)
if "--par14-package" in sys.argv:
    par14_package()
    sys.exit(0)
if "--par13-playtest" in sys.argv:
    par13_playtest()
    sys.exit(0)
if "--highpass-par13" in sys.argv:
    highpass_par13()
    sys.exit(0)
if "--regions-par12" in sys.argv:
    regions_par12()
    sys.exit(0)
if "--household-par10" in sys.argv:
    household_par10()
    sys.exit(0)
if "--hall-par9" in sys.argv:
    hall_par9()
    sys.exit(0)
if "--weather-par7" in sys.argv:
    weather_par7()
    sys.exit(0)
if "--coast-par2" in sys.argv:
    coast_par2()
    sys.exit(0)
if "--b1-normal-play" in sys.argv:
    b1_normal_play()
    sys.exit(0)
if "--regions" in sys.argv:
    regions()
    sys.exit(0)
if "--longroad-2-6" in sys.argv:
    longroad_2_6()
    sys.exit(0)
if "--batch-11-longroad" in sys.argv:
    batch_11_longroad()
    sys.exit(0)
if "--batch-2-3" in sys.argv:
    batch_2_3()
    sys.exit(0)
if "--world1" in sys.argv:
    world1()
    sys.exit(0)
if "--timeline-kai" in sys.argv:
    timeline_kai()
    sys.exit(0)
if "--originals" in sys.argv:
    originals()
    sys.exit(0)
if "--batch-4-10" in sys.argv:
    batch_4_10()
    sys.exit(0)

# 1. Frames from the Unreal build (street run of 22 Oct, figure run of 22 Oct)
street = FG / "review/20261022-091756-street2"
save(Image.open(street / "01-arrival.png"), "street-arrival")
save(Image.open(street / "02-gate-from-plaza.png"), "street-gate")
save(Image.open(street / "04-street-centre.png"), "street-centre")
save(Image.open(street / "03-lane-into-street.png"), "street-lane")
save(Image.open(street / "05-street-looking-back.png"), "street-looking-back")
gen5 = FG / "review/20261022-072048-gen5"
save(Image.open(gen5 / "05-courtyard.png"), "courtyard-kai-cape")

# 2. Character frames from the figure run of 22 Oct (full resolution), plus the before/after composite
names = {"shopkeeper": "shopkeeper", "old-man": "old_man", "child": "child", "fisherman": "fisherman", "well-woman": "well_woman"}
for name, key in names.items():
    for label in ("full", "face", "with-kai"):
        f = next(gen5.glob(f"*-{key}_gen-{label}.png"))
        save(Image.open(f), f"{name}-{label}", maxw=1800)
save(Image.open(gen5 / "today-vs-drawn-five.png"), "townsfolk-today-vs-drawn", maxw=2400)
save(Image.open(gen5 / "06-kai-hero.png"), "kai-hero")
save(Image.open(gen5 / "02-shop-corner.png"), "shop-corner")
save(Image.open(gen5 / "07-shop-front-wide.png"), "shop-front-wide")

# 3. Lineup drawing: whole, then one crop per figure (light background)
lineup = ROOT / "studies/painted-slice/art/townsfolk/kaiba/lineup-b.png"
li = Image.open(lineup).convert("RGB")
save(li, "lineup-drawing", maxw=2000, q=90)
w, h = li.size
# Hand-placed boxes (fractions of width); the figures overlap in a column scan because of Kai's cape.
boxes = {"kai": (0.0, 0.30), "well-woman": (0.268, 0.435), "shopkeeper": (0.42, 0.575),
         "old-man": (0.57, 0.725), "child": (0.73, 0.84), "fisherman": (0.835, 1.0)}
for name, (f0, f1) in boxes.items():
    save(li.crop((round(w * f0), 0, round(w * f1), h)), f"{name}-drawing", maxw=1200, q=90)

# 4. Kai: in-game frame and hair turnaround from the reference sheet
kr = Image.open(ROOT / "studies/painted-slice/world-design/cast/images/kai-current-reference.png").convert("RGB")
kw, kh = kr.size
save(kr.crop((round(kw * .207), round(kh * .33), round(kw * .793), kh)), "kai-in-game", maxw=1400)
save(kr.crop((0, round(kh * .025), kw, round(kh * .30))), "kai-hair-turnaround", maxw=1800)

# 5. Paintings and concept art (the places the town will grow into)
PS = ROOT / "studies/painted-slice"
save(Image.open(PS / "art/townsfolk/kaiba/courtyard-b.png"), "painting-courtyard-concept", q=90)
save(Image.open(ROOT / "studies/kai-b-playable/art/background.png"), "painting-courtyard", q=90)
save(Image.open(PS / "art/scene2/painting.png"), "painting-seaside-lane", q=90)
save(Image.open(PS / "art/scene3/painting.png"), "painting-harbour", q=90)
save(Image.open(PS / "art/scene4/painting.png"), "painting-church-square", q=90)
save(Image.open(PS / "art/scene5/painting.png"), "painting-shop", q=90)
save(Image.open(PS / "art/scene6/painting.png"), "painting-hill-village", q=90)
save(Image.open(PS / "art/scene7/painting.png"), "painting-chapel", q=90)
save(Image.open(PS / "world-design/town/rusted-cog.png"), "painting-rusted-cog", q=90)
save(Image.open(PS / "world-design/town/dyers-steps.png"), "painting-dyers-steps", q=90)
save(Image.open(PS / "world-design/town/lumina-garden.png"), "painting-lumina-garden", q=90)

# 6. Look bake-off: the sheet, and the three looks of the shop corner cropped from it
bo = FG / "review/bakeoff-20261020"
sheet = Image.open(bo / "sheet.png")
save(sheet, "bakeoff-sheet", maxw=2000, q=84)
cols, rows = grid_frames(sheet)
print("bakeoff grid", len(cols), len(rows))
if len(cols) == 3 and len(rows) >= 2:
    y0, y1 = rows[1]  # 02-shop-corner
    for label, ci in (("baseline", 0), ("ink", 1), ("painted", 2)):
        x0, x1 = cols[ci]
        save(sheet.crop((x0, y0, x1, y1)), f"bakeoff-{label}", maxw=1600)
    y0, y1 = rows[5]  # 06-kai-hero
    for label, ci in (("baseline", 0), ("painted", 2)):
        x0, x1 = cols[ci]
        save(sheet.crop((x0, y0, x1, y1)), f"bakeoff-kai-{label}", maxw=1600)

# 7. Lineage: the browser game (2025) and the Godot 3D attempt (Sept 2026)
old = Path("/tmp/pc-inspect/site/site/assets/images/backgrounds/havenwood_square.png")
if old.exists():
    save(Image.open(old), "lineage-browser-2025", maxw=1600)
godot = Path.home() / "Desktop/projects/perfect-portfolio/content/newsletter/2026-W36/img/chimera-havenwood.png"
if godot.exists():
    save(Image.open(godot), "lineage-godot-2026", maxw=1600)

# 8. Walkers and menu
wk = FG / "review/20261021-095308-walkers1"
save(Image.open(wk / "04-fisherman-close.png"), "walker-fisherman")
save(Image.open(wk / "05-child-close.png"), "walker-child")
