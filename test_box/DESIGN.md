# Hanabi Test Box — Dice Compartment & Telescoping Snap-Lid Verification

Status: ready · Owner: phamminh · Last updated: 2026-12-19

## Purpose

An ultra-compact, fast-printing 1:1 mechanical test box (**`32.5 × 74.7 ×
27.7 mm`**, **`31.9 g`** PLA total vs `~160.6 g` for the full box) containing
**only the 20-dice cavity** and a shortened symmetric telescoping lid with
**4× snap detents** — verifying all critical print tolerances in ~45–60 minutes
before printing the full 4-part box:

1. **20× `12 mm` d6 dice compartment (`2 × 5 × 2`)** — exact `24.8 × 61.2 ×
   24.4 mm` pocket clearances, zero-rattle fit (including direct lid-closed Z
   rattle check at `0.7 mm` clearance), `1.2 mm` floor rigidity, `2.9 mm`
   front/back ledges, and anti-fallout retention on the `11.0 mm` front/back
   cutouts.
2. **Full-cover symmetric telescoping lid & 4× snap detents** — exact `0.25 mm`
   sliding clearance, `4.5 mm` plinth seating, `180°` symmetry, 4-point snap
   click feel (`0.50 mm` bump / `0.35 mm` groove at `y = ±18.0 mm`, `Z = 8.5 ..
   10.6 mm` / `4.0 mm` above the skirt, offset away from the centered `y = 0`
   thumb cutouts), `14.0 × 4.5 mm` bottom thumb cutouts, and `1.8 mm` top-plate
   stiffness.

## Size & Filament Comparison

| | Full Box ([`../BOX_DESIGN.md`](../BOX_DESIGN.md)) | Test Box (`test_box/`) |
|---|---|---|
| **Closed outer size (L × W × H)** | `134.5 × 74.7 × 47.5 mm` | **`32.5 × 74.7 × 27.7 mm`** (`-76%` L, `-42%` H, 1:1 W) |
| Inner cavity (`X × Y × H`) | `126.8 × 67.0 × 45.4 mm` | **`24.8 × 61.2 × 24.4 mm`** dice pocket (`25.6 mm` rim) |
| Parts printed | 4 parts (`box`, `card_caddy`, `caddy`, `lid`) | **2 parts** (`test_box`, `test_lid`) |
| Snap detents | 4× (`x = ±36.0 mm` on `134.5 mm` walls) | **4×** (`y = ±18.0 mm` on solid `74.7 mm` walls) |
| Est. PLA / print time | `~160.6 g` (~6–8 hr) | **`31.9 g`** (`18.2 g` box + `13.7 g` lid, ~45–60 min) |

## 2D Cross-Sections

### Top-Down Plan Section (`Z = 9.55 mm`)

![Test Box Top-Down 2D Cross-Section](sec_top_down.png)

### Side Cutaway & Right-Wall Snap / Plinth Zoom (`Y = 18.0 mm`)

![Test Box Side 2D Cross-Section](sec_side.png)

## Layout

```text
Top-down (Z = 9.55 mm, X = -12.4 .. +12.4 mm, Y = -33.5 .. +33.5 mm):

                      [11 mm cut: x=-5.5..+5.5]
               x=-12.4                         x=+12.4
                 |                               |
  y=+33.5       +--------+               +--------+  <- 2.9 mm front/back ledge
                |   2.9  |               |  2.9   |     (full height Z=1.2..25.6)
                |        +---------------+        |
    Snap #1 --->|                                 |<--- Snap #2 (y = +18.0 mm,
  (y=+13..+23)  |          20x 12 mm d6           |     4.2 mm clear of thumb cut)
                |          (2 x 5 x 2)            |
  Thumb notch ->|        24.8 x 61.2 mm           |<- Thumb notch (y = -7..+7,
  (Z=4.5..9.0)  |         (1.2 mm floor)          |   solid ±X walls, no right cut)
                |                                 |
    Snap #3 --->|                                 |<--- Snap #4 (y = -18.0 mm)
  (y=-23..-13)  |        +---------------+        |
                |   2.9  |               |  2.9   |
  y=-33.5       +--------+               +--------+  <- 2.9 mm front/back ledge
                      [11 mm cut: x=-5.5..+5.5]
```

- **Why the twin right cutouts are omitted and 4× snaps sit at `y = ±18.0 mm`:**
  - Removing the twin `11.0 mm` right cutouts leaves **both `±X` walls (`74.7 mm`)
    100% solid**, allowing all **4× symmetric snap detents** (`y = ±18.0 mm`,
    spanning `±13.0 .. ±23.0 mm`) to sit cleanly **offset from the centered
    `y = 0` bottom thumb cutouts** (`y = -8.5 .. +8.5 mm` mouth → `4.2 mm` clear
    horizontally from the snap grooves and `10.05 mm` clear of the `R4.0`
    corners).
  - Keeps **100% `180°` lid symmetry** (closes either way round).
  - Shortening `BOX_HEIGHT` from `45.4 mm` to `25.6 mm` (flush with `DICE_TOP_Z`)
    eliminates `19.8 mm` of empty headroom above the dice (`31.9 g` total PLA)
    and lets the lid ceiling sit `0.7 mm` above the 2-high dice for direct
    closed-box rattle testing.

## `test_box.stl` (1:1 Dice & Tolerance Geometry)

| Feature | Value | Production Match |
|---|---|---|
| Outer plinth (`Z = 0 .. 4.5 mm`) | `32.5 × 74.7 mm`, uniform `R4.0` corners, `0.5 mm` bed chamfer | 1:1 W, H, corners, step |
| Inner box body (`Z = 4.5 .. 25.6 mm`) | `28.8 × 71.0 mm`, `2.0 mm` `±X` walls, `4.9 mm` `±Y` walls (`2.0 + 2.9` ledge), `R2.15` corners, `0.6 mm` top lead-in | 1:1 wall & chamfer, shortened H |
| Dice pocket floor | **`1.2 mm`** flat floor (`Z = 0.0 .. 1.2 mm`) | 1:1 dice floor |
| 20-dice pocket (`Z = 1.2 .. 25.6 mm`) | **`24.8 × 61.2 × 24.4 mm`**, `R1.2` corners, full-height **`2.9 mm`** front/back ledges | 1:1 exact pocket |
| Dice finger cutouts | **Front/back (`±Y`):** `11.0 mm` wide (`x = -5.5 .. +5.5 mm`, `Z = 5.0 .. 25.6 mm`, `14.0 mm` mouth)<br>**Right end (`+X`):** solid wall (omitted to host clean 4-snap layout) | 1:1 `±Y` anti-fallout cutout |
| Snap detents (4×) | `10.0 mm` long at `y = ±18.0 mm` (`±13.0 .. ±23.0 mm`) on solid `±X` walls, `0.50 mm` proud (`45°` flanks), `2.10 mm` tall (`Z = 8.5 .. 10.6 mm`, `4.0 mm` above skirt) | 1:1 bump profile & 4-snap count |

## `test_lid.stl` (Compact Symmetric Telescoping Hood)

| Feature | Value | Production Match |
|---|---|---|
| Outer hood (print upside down, `Z = 0`) | `32.5 × 74.7 × 23.2 mm`, uniform `R4.0` corners, `0.6 mm` top chamfer | 1:1 W, corners, shortened H |
| Wall & top plate | `1.6 mm` walls, **`1.8 mm`** flat top plate, `0.5 mm` root fillet, `0.4 mm` mouth lead-in | 1:1 exact shell |
| Sliding clearance | `0.25 mm`/side (`29.3 × 71.5 mm` inner hood over `28.8 × 71.0 mm` box body) | 1:1 exact gap |
| Top rim gap | `0.30 mm` above `Z = 25.6 mm` box rim (`LID_CEIL_Z = 25.9 mm`, `0.7 mm` over 2-high dice) | 1:1 exact seating |
| Snap grooves (4×) | `10.6 mm` long at `y = ±18.0 mm` (`±12.7 .. ±23.3 mm`) on `±X` inner walls, `0.35 mm` deep (`1.25 mm` solid behind, `0.10 mm` seated radial clearance), `0.25 mm` Z play | 1:1 exact groove & 4-snap count |
| Bottom thumb cutouts (2×) | `14.0 × 4.5 mm` arched cutouts (`R3.5` arch, `R1.5` mouth) centered at `y = 0.0 mm` on `±X` walls (`0.0°` overhang, `4.2 mm` clear of snap grooves) | 1:1 exact cutout |

## Snap Force Scaling & Tolerance Tuning Guide

Note that on this shorter **`23.2 mm`** lid, the `1.8 mm` top plate sits
`16.4 mm` above the `Z = 9.55 mm` snaps (vs `36.2 mm` on the full `43.0 mm`
lid), and the `71.5 mm` wall is shorter than the full box's `131.3 mm` wall — so
the test lid's **4 snaps will feel somewhat firmer** than the full box's 4
snaps (good conservative test: if this test lid opens comfortably, the full box
will feel smoothly crisp, never too tight):

| Test print observation | Parameter to tune in [`../box.py`](../box.py) | Adjustment |
|---|---|---|
| Lid slides too tight / binds before snap | `LID_CLEARANCE` (currently `0.25 mm`) | Bump to `0.30 mm` (and bump `SNAP_PROUD` `+0.05 mm` to keep `0.25 mm` interference) |
| Lid feels sloppy / wobbles laterally | `LID_CLEARANCE` (currently `0.25 mm`) | Tighten to `0.20 mm` (and reduce `SNAP_PROUD` to `0.45 mm`) |
| Snap click too weak (would open in a bag) | `SNAP_PROUD` (currently `0.50 mm`, `0.25 mm` interference) | Increase to `0.55 mm` (`0.30 mm` interference; set `RECESS_DEPTH = 0.40 mm`) |
| Snap click painfully tight on test box | `SNAP_PROUD` (currently `0.50 mm`) | Remember the full `43 mm` lid is noticeably flexier; reduce to `0.45 mm` if test lid is very hard to separate |
| 20 dice bind in X or Y | `DICE_POCKET_LEN` (`24.8`) / `DICE_LEDGE_Y` (`2.9`) | Add `+0.4 mm` to `DICE_POCKET_LEN` or reduce `DICE_LEDGE_Y` by `0.2 mm` |

## Physical Verification Checklist (After Printing)

1. **20-dice fit:** Drop all 20× `12 mm` d6 dice (`2 × 5 × 2`) into the pocket —
   should seat flat without forcing, with top layer `0.4 mm` below the `Z = 25.6 mm`
   rim.
2. **Closed rattle test:** Snap `test_lid` shut and shake in X, Y, and Z — dice
   should stay quiet (`0.8 mm` X, `1.2 mm` Y, `0.7 mm` Z play under the lid
   ceiling).
3. **Anti-fallout tilt test:** Tilt open `test_box` forward and backward —
   confirm no die slips through the `11.0 mm` `±Y` cutouts, even with 1 lone die.
4. **Finger removal feel:** Pull dice out via the `11.0 mm` front/back cutouts
   (`Z = 5.0 .. 25.6 mm`).
5. **Telescoping slide & plinth seat:** Slide `test_lid` straight down onto
   `test_box` and confirm it glides smoothly and bottoms flush on the `4.5 mm`
   plinth in **both `0°` and `180°` orientations**.
6. **4-snap & thumb-notch ergonomics:** Confirm a crisp 4-point click over the
   last `~6 mm` (`3.0 mm` drag), shake closed box upside down (stays shut), and
   pull open via the centered `14 × 4.5 mm` bottom thumb notches + plinth.

## Printing & Generated Files

Print both parts flat on the bed with **no supports** and **no brim** (`0.4 mm`
nozzle, `0.2 mm` layer height, PLA, `45.0°` max overhang):

| File | Description |
|---|---|
| `test_box/DESIGN.md` | this specification |
| `test_box/test_box.py` | parametric generator & 2D section renderer importing shared tolerances from `../box.py` |
| `test_box/test_box.stl` | dice-only test inner box (`32.5 × 74.7 × 25.6 mm`, upright, `18.2 g` PLA, `45.0°` max ovh) |
| `test_box/test_lid.stl` | symmetric test telescoping lid (`32.5 × 74.7 × 23.2 mm`, upside down, `13.7 g` PLA, `45.0°` max ovh) |
| `test_box/test_plate.stl` | both test parts on one tiny `73.0 × 74.7 × 25.6 mm` build plate (`31.9 g` PLA total) |
| `test_box/sec_top_down.png` | 2D top-down cross-section at `Z = 9.55 mm` |
| `test_box/sec_side.png` | 2D side cross-section at `Y = 18.0 mm` + `1 mm` snap/plinth zoom |

Regenerate all STLs and 2D cross-section images with:

```bash
.venv/bin/python test_box/test_box.py
```
