# Hanabi box — Compact 4-part symmetric telescoping box (20 dice + card & token caddies)

Status: draft · Owner: phamminh · Last updated: 2026-12-22

## Purpose

An ultra-compact, support-free 3D-printed 4-part box holding a full Hanabi set
**plus up to 20× 12 mm d6 dice** in **134.5 × 74.7 × 47.5 mm** (`2.3 mm` shorter
in length and only `+1.3 mm` taller than the earlier non-telescoping 18-dice box)
with a **100% symmetric full-cover telescoping lid** that closes either way round,
wraps down to a `2.5 mm` bottom plinth to seal every finger cutout, and uses
**two removable flat-base caddies**:

- **Left bay (4 card holders + removable card caddy):**
  - **Bottom:** 4 disassembled card holders (`100 × 66 × 12 mm` stacked 2 × 2) on
    a rigid `2.0 mm` base floor.
  - **Top:** Flat-base **card caddy** (`92.5 mm` deck tray + `4.6 mm` flush corner
    bumpers = `97.1 × 66.4 × 30.8 mm`, `1.2 mm` floor) holding 1 poker deck
    (`88.9 × 62.5 × 29.0 mm`, `R3`) — lifts out in one grab as a tabletop
    draw-pile tray and exposes all 4 card holders underneath.
- **Right bay (2-high 20-dice pocket + minimal flat-base token caddy):**
  - **Bottom:** **20× `12 mm` d6 dice** stacked **`2 × 5 × 2`** (`24.0 × 60.0 ×
    24.0 mm` inside a snug `24.8 × 60.8 × 24.4 mm` pocket on a `1.2 mm` floor)
    with **finger cutouts**: `12.5 mm` on front & back (`15.5 mm` top mouths)
    and twin `11.0 mm` at `y = ±18.0 mm` on the right end (from `Z = 7.0 mm`,
    flaring smoothly via a `45°` S-curve from `Z = 25.6 .. 29.2 mm` to `14.0 mm` at token level).
  - **Top:** Minimal-height flat-base **token caddy** (`28.8 × 66.4 × 19.4 mm`,
    `1.2 mm` floor) resting full-width on the `Z = 25.6 mm` divider (overhanging
    `3.1 mm` left) and holding **11 round tokens** (`Ø25 × 3 mm`) in **two
    identical flat circular stacks (`6 + 5`, `18.0 mm` tall)**.

## Overview

| | Size (mm) |
|---|---|
| **Inner box (plinth / body)** | **134.5 × 74.7 × 45.4** (`130.8 × 71.0 mm` body above `2.5 mm` plinth) |
| **Closed with symmetric lid** | **134.5 × 74.7 × 47.5** (smooth pocketable sides, `1.8 mm` rigid lid plate, closes either way round) |
| **Total internal height (floor → lid ceiling)** | **43.7** over card bay (`2.0 mm` floor) / **44.5** over dice pocket (`1.2 mm` floor) |
| Flat-base card caddy (outside) | **97.1 × 66.4 × 30.8** (`Z = 14.0 .. 44.8 mm`, `0.9 mm` under lid) |
| Twin-stack token caddy (outside) | **28.8 × 66.4 × 19.4** (`Z = 25.6 .. 45.0 mm`, `0.7 mm` under lid) |

### Internal compartment dimensions (lid closed)

| Compartment | Internal size (L × W × H, mm) | Fits | Notes |
|---|---|---|---|
| **Card holder pocket** | **100.8 × 67.0 × 12.0** | 4 holders (`100 × 66 × 12`) | `Z = 2.0 .. 14.0 mm` (`2.0 mm` rigid floor, `R1.5` corners); lift card caddy out first |
| **Poker card caddy well** | **89.5 × 63.8 × 29.6** | 1 poker deck (`88.9 × 62.5 × 29`, `R3`) | `1.2 mm` flat floor (`Z = 15.2 .. 44.8 mm`, **`1.5 mm` deck-to-lid headroom**); `24 mm` front/back cutouts w/ `9 mm` floor through-notches + **`50 mm` right thumb-push slot** |
| **20× 12 mm d6 dice (lower right)** | **24.8 × 60.8 × 24.4** *(full `3.1 mm` front/back ledges)* | **20 dice** (`2 × 5 × 2 = 24 × 60 × 24`) | Snug on all 3 axes (`+0.8 mm` X, **`+0.8 mm` Y**, `+0.4 mm` Z — whisper-quiet!), `1.2 mm` floor; **`12.5 mm` front/back + twin `11.0 mm` right-end cutouts at `y = ±18.0 mm`** |
| **11 round tokens (token caddy)** | **2× Ø25.8 × 18.2** *(identical flat circular wells)* | **11 round tokens** (`6 + 5` flat, up to 12 max) | `1.2 mm` flat floor (`Z = 26.8 .. 45.0 mm`, **`0.9 mm` headroom over 6-stack**); `14.0 mm` `-X/+X` floor-through U-slots (`6 mm` floor relief) |

## Box (`box.stl`)

| Feature | Value | Why |
|---|---|---|
| Stepped base floor & plinth | **`2.0 mm` rigid floor** under the `100.8 mm` card bay, **`1.2 mm` floor** under the compact `24.8 mm` dice pocket, **`2.5 mm` outer plinth** (`134.5 × 74.7 mm`, `R4.0` corners) | Keeps the wide card span flex-free while dropping the dice + token stack by `0.8 mm` inside the rigid plinth-boxed pocket |
| Inner box walls | uniform **`2.0 mm`** (`130.8 × 71.0 mm` body, `Z = 2.5 .. 45.4 mm`, `0.6 mm` top outer lead-in chamfer) | 100% smooth straight inner walls — card holders and both caddies lift straight up with zero hooking (`0.25 mm`/side lid gap) |
| Lower divider | `1.2 mm` divider (`Z = 1.2 .. 25.6 mm`) | Separates holders from the 2-high dice pocket and supports the token caddy full-width while overhanging `3.1 mm` left |
| Lower dice side ledges | full-depth **`3.1 mm` front & back ledges** inside the lower dice pocket (`Z = 1.2 .. 25.6 mm`, `R1.2` corners, sliced cleanly by the `12.5 mm` front/back cutouts) | Narrows the 20-dice pocket to `24.8 × 60.8 mm` (eliminating Y rattle across both rows) and supports the token caddy along its full front & back edges |
| Side finger cutouts | **Card front/back:** `22.0 mm` wide (`x = -17.85`, shifted `1.0 mm` left for dust seal, to `Z = 2.5 mm` (flush with plinth))<br>**Dice/caddy front & back:** **`12.5 mm`** wide (`x = +51.00`, to `Z = 2.5 mm` (flush with plinth), `15.5 mm` mouth)<br>**Token & dice right end:** **twin `11.0 → 14.0 mm`** cutouts at **`y = ±18.0 mm`** (`11.0 mm` from `Z = 7.0 .. 25.6 mm`, smooth `C¹` `45°` `R2.56` S-curve `Z = 25.6 .. 29.2 mm`, full `14.0 mm` from `Z = 29.2 .. 43.9 mm`) | Widths and sill heights tuned on the printed [test box](test_box/DESIGN.md) for easier dice removal (front/back `11.0 → 12.5 mm`, right sills `Z = 10.0 → 7.0 mm`). The `12.5 mm` front/back cutouts are wider than a die, so a lone loose die can slip out when the open box is tilted (a full pocket can't). Right-end cutouts flare smoothly with zero sharp corners and `0.0°` overhang right above the `Z = 25.2 mm` top dice layer to a longer `14.0 mm` straight slot matching both token caddy `+X` U-slots dead-flush while all dice stay behind `11.0 mm`; all 6 cutouts 100% covered when closed |

> **Previous `4.5 mm` plinth variant:** Earlier prints (commit `8562144`) used a taller `4.5 mm` plinth (`PLINTH_H = 4.5`, `CUTOUT_BOT_Z = 5.0`, `SNAP_Z_BOT = 8.5`, `LID_NOTCH_W = 14.0`, `LID_NOTCH_H = 4.5`, lid height `43.0 mm`). Change those 5 constants in `box.py` and re-run `.venv/bin/python box.py` to reproduce a lid or box compatible with the `4.5 mm` plinth version.

## Card caddy (`card_caddy.stl`)

Rests directly on top of the 4 card holders (`97.1 × 66.4 × 30.8 mm`,
`0.30 mm` clearance on all sides, `0.9 mm` below lid ceiling).

| Feature | Value | Why |
|---|---|---|
| Flat solid Layer-1 base | `92.5 mm` deck tray + two `4.6 × 8.2 mm` flush right corner bumpers, **`1.2 mm` flat floor** (`0.0°` max overhang) | Prints dead-flat on the bed, kisses the token caddy at `0.30 mm` clearance (zero rattle when closed), and meets the `50.0 mm` right slot flush at `y = ±25.0 mm` with zero step |
| Snug poker deck well | `89.5 × 63.8 × 29.6 mm` (`R3.0` corners, `1.3 mm` side walls, `1.5 mm` end walls) | Holds the `88.9 × 62.5 × 29.0 mm` deck snugly without any lid baffle (`1.5 mm` headroom to lid) |
| Dual `24 mm` front/back cutouts + `50 mm` right slot | Front/back cutouts drop straight through the `1.2 mm` floor with `9.0 mm`-deep rounded finger notches (leaving a `45.8 mm` central spine), centered on the box's `22 mm` card cutouts (`x = -17.85`) and `1 mm` wider per side; **`50 mm` right U-slot** (`y = ±25.0 mm`, `Z = 8.0 mm`) cuts straight through the flush corner bumpers | Completely aligns with both token caddy `-X` U-slots (`y = ±11 .. ±25 mm`) with zero step while leaving sturdy `6.1 × 8.2 mm` corner columns retaining the cards |

## Token caddy (`caddy.stl`)

Drops cleanly into the right bay (`28.8 × 66.4 × 19.4 mm`, `0.30 mm` clearance),
resting flat at `Z = 25.6 mm` (`0.4 mm` above the 2-high dice) and stopping
`0.7 mm` below the lid ceiling.

| Feature | Value | Why |
|---|---|---|
| Flat solid Layer-1 base | `28.8 × 66.4 × 1.2 mm` (`0.0°` max overhang) | Minimal height (`19.4 mm` total) allows 2-high dice underneath and prints dead-flat on the bed |
| Two identical circular wells | 2× **`Ø25.8 × 18.2 mm`** centered at **`y = ±18.0 mm`** (`2.3 mm` solid outer ends, `10.2 mm` center spine with `23.0 × 6.2 mm` grip/relief pocket) | Aligns both `6 + 5` flat token stacks directly with the box's twin `y = ±18.0 mm` right-end cutouts and adds a center finger-hook pocket |
| Dual-side `14.0 mm` U-slots | Cut through both `-X` and `+X` walls straight into `6.0 mm`-deep rounded floor through-notches (`4.5 mm` inside each well, `16.8 mm` center bridge, `R1.5` top) | Pinch or peel both token stacks right through the twin right-end box cutouts (and from the open card bay) without removing the caddy |

## Snap detents

| Feature | Value | Why |
|---|---|---|
| Profile | 4× symmetric 45° trapezoid bumps on front & back box walls: `0.50 mm` proud (`0.25 mm` net interference across `0.25 mm` gap), `2.10 mm` tall, `10.0 mm` long | Smooth telescoping slide over the first `35 mm`, only `3.0 mm` full-interference drag, and a crisp bag-safe click (`~18–23 N`) over the final `5.8 mm` |
| Symmetric position | `x = ±36.0 mm`, `Z = 6.5 .. 8.6 mm` (`4.0 mm` above lid skirt edge) | Strictly symmetric so the lid closes either way round, releases cleanly inside the `9.0 mm` thumb-notch stroke, leaves a sturdy `3.4 mm` solid lower skirt band, and stays `>= 2.15 mm` clear of every cutout |
| Lid recesses | 4× `0.35 mm` deep × `10.6 mm` long grooves inside the `1.6 mm` lid walls | Leaves `1.25 mm` (3+ perimeters) solid lid wall behind each groove with `0.10 mm` seated radial clearance (zero preload/creep when closed) |

## Lid (`lid.stl`)

| Feature | Value | Why |
|---|---|---|
| 100% symmetric full-cover hood | `134.5 × 74.7 × 45.0 mm` (**`1.8 mm` rigid flat plate**, `1.6 mm` walls, uniform `R4.0` corners, `0.25 mm` sliding gap, `0.6 mm` top chamfer, `0.5 mm` root fillet, `0.4 mm` mouth lead-in) | Closes either way round (`180°` verified `0.000000` overlap), `2.1×` stiffer top plate than `1.4 mm`, completely dust-seals all 6 box cutouts, and eliminates cantilevered tabs and hanging baffles |
| Bottom thumb cutouts | two shallow **`12.0 × 6.5 mm`** arched cutouts (`R3.5` concave arch, `R1.5` mouth) centered at `x = 0` on the front & back bottom edges | Exposes `9.0 mm` total thumb grip (`2.5 mm` plinth + `6.5 mm` notch) strictly over solid inner box wall (`>= 0.65 mm` dust-seal overlap everywhere) with flush pocketable outer walls and `0.0°` overhang upside down |
| Two-colour "Hanabi" + firework inlay | **`115.0 × 53.8 mm`** artwork (Kalam Bold brush wordmark + curved launch arc off the `i` + 8-ray/8-dot firework + 2 stars, all features `>= 1.4 mm`), **`0.6 mm`** deep (3 layers); `lid.stl` carries the recess, `lid_text.stl` the matching inlay | Printed face-down, so the text forms the glass-smooth first layers and needs only 3 layers of colour swaps. Leaves `1.2 mm` of lid plate behind the text and `> 5 mm` to the edge chamfer. Printed in one colour, `lid.stl` alone gives a debossed engraving. When the lid goes on the other way round, the text reads upside down |

## Printing

All four parts print flat on the bed with **no supports** (verified max overhang
**`45.0°`** on `box.stl` and `lid.stl`, **`0.0°`** on `card_caddy.stl` and
`caddy.stl`):

- **`box.stl`:** upright (`Z = 0`, `~61.3 g`).
- **`card_caddy.stl`:** upright (`Z = 0`, `~23.0 g`, `0.0°` overhang).
- **`caddy.stl`:** upright (`Z = 0`, `~16.0 g`, `0.0°` overhang).
- **`lid.stl`:** upside down (`Z = 0`, `~56.1 g`, `1.8 mm` flat top plate on bed). For two colours, load
  `lid_text.stl` (`~0.7 g`) with it as one multi-part object and give the inlay part the 2nd filament (or print `lid.stl` alone in one colour for a debossed engraving).

## Files

| File | What |
|---|---|
| `box.stl` | compact inner box with `2.5 mm` plinth, smooth walls, `2.0 / 1.2 mm` floor, snug `24.8 × 60.8 mm` 20-dice pocket & `12.5 mm` front/back + `11 → 14 mm` right-end dice/token cutouts (`134.5 × 74.7 × 45.4 mm`, `~61.3 g`) |
| `card_caddy.stl` | flat-base poker deck caddy (`1.2 mm` floor) w/ flush `50 mm` right slot (`97.1 × 66.4 × 30.8 mm`, `~23.0 g`) |
| `caddy.stl` | minimal-height flat-base `6 + 5` token caddy (`1.2 mm` floor, `y = ±18 mm` wells, `28.8 × 66.4 × 19.4 mm`, `~16.0 g`) |
| `lid.stl` | 100% symmetric full-cover telescoping lid (`1.8 mm` plate) with bottom `12 × 6.5 mm` thumb cutouts and a `0.6 mm` "Hanabi" + firework recess (`134.5 × 74.7 × 45.0 mm`, `~56.1 g`) |
| `lid_text.stl` | flush "Hanabi" + firework inlay body for the 2nd filament (`115.0 × 53.8 × 0.6 mm`, `~0.7 g`) |
| `box_caddy_lid.stl` | all four parts arranged on one build plate (`208.9 × 157.4 × 45.4 mm`, `~156.3 g`) |
| `box_caddy_lid_text.stl` | the "Hanabi" + firework inlay positioned for `box_caddy_lid.stl` |
| `fonts/Kalam-Bold.ttf` | lid brush font (Kalam Bold, SIL OFL 1.1 — see `fonts/OFL.txt`) |
| `box.py` | parametric generator & assembly verifier: `.venv/bin/python box.py [out_dir]` |
| `render_box.py` | regenerates the box & card caddy cross-sections and 3D views in `assets/`: `.venv/bin/python render_box.py` |
| `DESIGN_RENDERS.md` | 2D cross-sections and 3D component views (images in `assets/`) |
