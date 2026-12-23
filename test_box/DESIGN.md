# Hanabi Test Box — Dice Compartment, Finger Cutouts & Telescoping Lid Verification

Status: ready · Owner: phamminh · Last updated: 2026-12-22

## Purpose

An ultra-compact, fast-printing 1:1 test box (**`32.5 × 74.7 × 27.7 mm`**,
**`30.5 g`** PLA total vs `~160.6 g` for the full box) containing **only the
20-dice cavity** and a shortened symmetric telescoping lid — verifying the
critical print tolerances in ~45–60 minutes before printing the full box:

1. **20× `12 mm` d6 dice compartment (`2 × 5 × 2`)** — exact `24.8 × 61.2 ×
   24.4 mm` pocket clearances, zero-rattle fit (including the lid-closed Z
   rattle check at `0.7 mm` clearance), `1.2 mm` floor rigidity and `2.9 mm`
   front/back ledges.
2. **Finger cutouts** — **`12.5 mm` front/back cutouts** and **twin `11.0 mm`
   right-end cutouts** at `y = ±18.0 mm` from `Z = 7.0 mm`, for dice-removal
   feel (tuned here from `11.0 mm` / `Z = 10.0 mm`, now 1:1 with the full box).
3. **Full-cover symmetric telescoping lid** — exact `0.25 mm` sliding clearance,
   `4.5 mm` plinth seating, `180°` symmetry, `14.0 × 4.5 mm` bottom thumb
   cutouts and `1.8 mm` top-plate stiffness. **No snap detents** (already
   tested): the lid is a plain slip fit.

## Size & Filament Comparison

| | Full Box ([`../BOX_DESIGN.md`](../BOX_DESIGN.md)) | Test Box (`test_box/`) |
|---|---|---|
| **Closed outer size (L × W × H)** | `134.5 × 74.7 × 47.5 mm` | **`32.5 × 74.7 × 27.7 mm`** (`-76%` L, `-42%` H, 1:1 W) |
| Inner cavity (`X × Y × H`) | `126.8 × 67.0 × 45.4 mm` | **`24.8 × 61.2 × 24.4 mm`** dice pocket (`25.6 mm` rim) |
| Parts printed | 4 parts (`box`, `card_caddy`, `caddy`, `lid`) | **2 parts** (`test_box`, `test_lid`) |
| Front/back dice cutouts | `12.5 mm` (`15.5 mm` mouth) | **same (1:1)** |
| Right-end cutouts | twin `11.0 mm` at `y = ±18.0 mm`, from `Z = 7.0 mm` | **same (1:1)** |
| Snap detents | 4× (`x = ±36.0 mm`) | **none** |
| Est. PLA / print time | `~160.6 g` (~6–8 hr) | **`30.5 g`** (`16.8 g` box + `13.7 g` lid, ~45–60 min) |

## 2D Cross-Sections

### Top-Down Plan Section (`Z = 15.0 mm`)

![Test Box Top-Down 2D Cross-Section](sec_top_down.png)

### Side Cutaway & Right-Wall Zoom (`Y = 18.0 mm`, through a right-end cutout)

![Test Box Side 2D Cross-Section](sec_side.png)

## Layout

```text
Top-down (Z = 15.0 mm, X = -12.4 .. +12.4 mm, Y = -33.5 .. +33.5 mm):

                    [12.5 mm cut: x=-6.25..+6.25]
               x=-12.4                         x=+12.4
                 |                               |
  y=+33.5       +--------+               +--------+  <- 2.9 mm front/back ledge
                |   2.9  |               |  2.9   |     (full height Z=1.2..25.6)
                |        +---------------+        |
                |                                 |
                |          20x 12 mm d6           |  <- +X end cutout #1
   Solid -X --->|          (2 x 5 x 2)            |     (y = +18.0, 11 mm, Z >= 7)
   wall         |        24.8 x 61.2 mm           |
  Thumb notch ->|         (1.2 mm floor)          |<- Thumb notch (y = -7..+7,
  (Z=4.5..9.0)  |                                 |   Z = 4.5..9.0, in lid)
                |                                 |  <- +X end cutout #2
                |                                 |     (y = -18.0, 11 mm, Z >= 7)
                |        +---------------+        |
                |   2.9  |               |  2.9   |
  y=-33.5       +--------+               +--------+  <- 2.9 mm front/back ledge
                    [12.5 mm cut: x=-6.25..+6.25]
```

- **Lid stays `180°` symmetric** (closes either way round): the box changes are
  all covered by the lid walls, and the lid's `y = 0` thumb notches sit between
  the twin right-end cutouts.
- Shortening `BOX_HEIGHT` from `45.4 mm` to `25.6 mm` (flush with `DICE_TOP_Z`)
  eliminates `19.8 mm` of empty headroom above the dice and lets the lid ceiling
  sit `0.7 mm` above the 2-high dice for direct closed-box rattle testing.

## `test_box.stl` (1:1 Dice & Tolerance Geometry)

| Feature | Value | Production Match |
|---|---|---|
| Outer plinth (`Z = 0 .. 4.5 mm`) | `32.5 × 74.7 mm`, uniform `R4.0` corners, `0.5 mm` bed chamfer | 1:1 W, H, corners, step |
| Inner box body (`Z = 4.5 .. 25.6 mm`) | `28.8 × 71.0 mm`, `2.0 mm` `±X` walls, `4.9 mm` `±Y` walls (`2.0 + 2.9` ledge), `R2.15` corners, `0.6 mm` top lead-in | 1:1 wall & chamfer, shortened H |
| Dice pocket floor | **`1.2 mm`** flat floor (`Z = 0.0 .. 1.2 mm`) | 1:1 dice floor |
| 20-dice pocket (`Z = 1.2 .. 25.6 mm`) | **`24.8 × 61.2 × 24.4 mm`**, `R1.2` corners, full-height **`2.9 mm`** front/back ledges | 1:1 exact pocket |
| Front/back finger cutouts (`±Y`) | **`12.5 mm`** wide (`x = -6.25 .. +6.25 mm`, `Z = 5.0 .. 25.6 mm`, `R3` bottom, `15.5 mm` mouth) — `DICE_SIDE_CUTOUT_W` | 1:1 (widened from `11.0 mm` after test print) |
| Right-end finger cutouts (`+X`) | **twin `11.0 mm`** at `y = ±18.0 mm` (**`Z = 7.0 .. 25.6 mm`**, `R3` bottom, `14.0 mm` mouth) — `DICE_END_CUTOUT_BOT_Z` | 1:1 (sill lowered from `Z = 10.0 mm` after test print) |
| `-X` wall | solid (stands in for the card-bay divider side) | — |

> [!WARNING]
> At `12.5 mm` the front/back cutouts are wider than a `12 mm` die, so they are
> **no longer anti-fallout**: a lone loose die can slip out when the open box is
> tilted. A full pocket of 20 dice still locks itself in place.

## `test_lid.stl` (Compact Symmetric Telescoping Hood)

| Feature | Value | Production Match |
|---|---|---|
| Outer hood (print upside down, `Z = 0`) | `32.5 × 74.7 × 23.2 mm`, uniform `R4.0` corners, `0.6 mm` top chamfer | 1:1 W, corners, shortened H |
| Wall & top plate | `1.6 mm` walls, **`1.8 mm`** flat top plate, `0.5 mm` root fillet, `0.4 mm` mouth lead-in | 1:1 exact shell |
| Sliding clearance | `0.25 mm`/side (`29.3 × 71.5 mm` inner hood over `28.8 × 71.0 mm` box body) | 1:1 exact gap |
| Top rim gap | `0.30 mm` above `Z = 25.6 mm` box rim (`LID_CEIL_Z = 25.9 mm`, `0.7 mm` over 2-high dice) | 1:1 exact seating |
| Bottom thumb cutouts (2×) | `14.0 × 4.5 mm` arched cutouts (`R3.5` arch, `R1.5` mouth) centered at `y = 0.0 mm` on `±X` walls (`0.0°` overhang) | 1:1 exact cutout |
| Snap grooves | none (plain slip fit) | Removed |

## Tolerance Tuning Guide

| Test print observation | Parameter to tune | Adjustment |
|---|---|---|
| Lid slides too tight / binds | `LID_CLEARANCE` in [`../box.py`](../box.py) (currently `0.25 mm`) | Bump to `0.30 mm` |
| Lid feels sloppy / wobbles laterally | `LID_CLEARANCE` (currently `0.25 mm`) | Tighten to `0.20 mm` |
| 20 dice bind in X or Y | `DICE_POCKET_LEN` (`24.8`) / `DICE_LEDGE_Y` (`2.9`) in `../box.py` | Add `+0.4 mm` to `DICE_POCKET_LEN` or reduce `DICE_LEDGE_Y` by `0.2 mm` |
| Right-end cutouts too shallow / deep | `DICE_END_CUTOUT_BOT_Z` in `../box.py` (currently `7.0 mm`) | Adjust, regenerate both `box.py` and `test_box.py` |
| Front/back cutouts too tight / loose for fingers | `DICE_SIDE_CUTOUT_W` in `../box.py` (currently `12.5 mm`) | Adjust, regenerate both `box.py` and `test_box.py` |

## Physical Verification Checklist (After Printing)

1. **20-dice fit:** Drop all 20× `12 mm` d6 dice (`2 × 5 × 2`) into the pocket —
   should seat flat without forcing, with top layer `0.4 mm` below the
   `Z = 25.6 mm` rim.
2. **Closed rattle test:** Close `test_lid` and shake in X, Y, and Z — dice
   should stay quiet (`0.8 mm` X, `1.2 mm` Y, `0.7 mm` Z play under the lid
   ceiling).
3. **Finger removal feel:** Pull dice out via the `12.5 mm` front/back cutouts
   (`Z = 5.0 .. 25.6 mm`) and push/pinch through the twin `+X` end cutouts
   (`Z = 7.0 .. 25.6 mm`).
4. **Tilt test:** Tilt the open box with a few loose dice — note whether a die
   slips through the widened `12.5 mm` cutouts (expected possible).
5. **Telescoping slide & plinth seat:** Slide `test_lid` straight down onto
   `test_box` and confirm it glides smoothly and bottoms flush on the `4.5 mm`
   plinth in **both `0°` and `180°` orientations**; open via the centered
   `14 × 4.5 mm` bottom thumb notches + plinth.

## Printing & Generated Files

Print both parts flat on the bed with **no supports** and **no brim** (`0.4 mm`
nozzle, `0.2 mm` layer height, PLA):

| File | Description |
|---|---|
| `test_box/DESIGN.md` | this specification |
| `test_box/test_box.py` | parametric generator & 2D section renderer importing shared tolerances from `../box.py` |
| `test_box/test_box.stl` | dice-only test inner box (`32.5 × 74.7 × 25.6 mm`, upright, `16.8 g` PLA) |
| `test_box/test_lid.stl` | symmetric test telescoping lid (`32.5 × 74.7 × 23.2 mm`, upside down, `13.7 g` PLA) |
| `test_box/test_plate.stl` | both test parts on one `73.0 × 74.7 × 25.6 mm` build plate (`30.5 g` PLA total) |
| `test_box/sec_top_down.png` | 2D top-down cross-section at `Z = 15.0 mm` |
| `test_box/sec_side.png` | 2D side cross-section at `Y = 18.0 mm` + `1 mm` wall/plinth zoom |

Regenerate all STLs and 2D cross-section images with:

```bash
.venv/bin/python test_box/test_box.py
```
