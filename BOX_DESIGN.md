# Hanabi box — 18-dice two-tier + flat-base caddy design

Status: draft · Owner: phamminh · Last updated: 2026-12-13

## Purpose

A compact, support-free 3D-printed box holding a full Hanabi set **plus 18× 12 mm
d6 dice** in **136.8 × 70.4 × 46.2 mm** with a **rigid 2.0 mm floor, 3.0 mm
reinforced upper long walls, 1.65 mm snap rims, and a 100% flat-base removable
caddy**:

- **Left bay (direct stacked, no card tray):**
  - **Bottom:** 4 disassembled card holders (100 × 66 × 12 mm stacked 2 × 2).
  - **Top:** 1 deck of poker cards (88.9 × 62.5 × 29 mm) sitting directly on top
    of the card holders (`89.0 mm` snug bay, `43.0 mm` combined internal height,
    `2.0 mm` headroom).
- **Right bay (split two-tier with flat-base token & dice caddy):**
  - **Bottom:** 10× `12 mm` d6 dice laid flat `2 × 5` (`30.6 × 66.4 × 12.5 mm`
    pocket with `25.6 mm` flat floor and `R5.0` far-end scoop).
  - **Top:** Flat-base removable token & dice caddy (`43.5 × 63.8 × 30.3 mm`,
    plus `1.0 mm` guide tongues) holding **11 round tokens** (`Ø25 × 3 mm` each;
    centered `Ø25.8 × 34.5 mm` horizontal cradle) flanked by **4 corner
    `1 × 1 × 2` dice towers** (`8` dice) with **two open `14.0 mm` central
    finger lanes** so you can pinch out the round tokens without removing any
    dice.

## Overview

| | Size (mm) |
|---|---|
| **Box outside** | **136.8 × 70.4 × 45.0** |
| **Closed with lid** | **136.8 × 70.4 × 46.2** |
| **Total internal height (floor → lid underside)** | **43.0** (`Z = 2.0 .. 45.0 mm`, `2.0 mm` floor) |
| Token & dice caddy (outside) | 43.5 × 63.8 × 30.3 (65.8 mm across guide tongues) |

### Internal compartment dimensions (lid closed)

| Compartment | Internal size (L × W × H, mm) | Fits | Notes |
|---|---|---|---|
| **Card holder pocket** | **101.0 × 66.4 × 12.5** | 4 holders (`100 × 66 × 12`) | `Z = 2.0 .. 14.5 mm` (`R1.5` corners); `66.4 mm` width continues up to `Z = 25.8 mm` |
| **Poker card area** | **89.0 × 64.4 × 31.0** *(above `12 mm` holders)* | 1 poker deck (`88.9 × 62.5 × 29`) | **43.0 mm** combined internal height with holders (`Z = 2.0 .. 45.0 mm`, `2.0 mm` headroom); flush against caddy's flat left card-stop wall |
| **11 round tokens (caddy cradle)** | **Ø25.8 × 34.5 × 25.5** *(cradle bottom → lid)* | 11 round tokens (`Ø25 × 33`) | Centered semicircular U-trough (`Z = 19.5 .. 45.0 mm`, `0.5 mm` headroom); dual `14.0 mm` open finger lanes reach both U-cutouts without removing dice |
| **18× 12 mm d6 dice** | **Lower:** `30.6 × 66.4 × 12.5`<br>**Upper (4× corners):** `12.4 × 12.45 × 28.5` each | **10 lower** (`2 × 5 × 1`) + **8 upper** (`4 × 1 × 1 × 2`) = **18 dice** | Lower pocket has `25.6 mm` flat floor + `R5.0` scoop (`0.5 mm` clear under flat caddy); upper corner towers have full `26 mm` retaining walls with `8 mm` inner push-up U-slots facing the `14 mm` token lanes (`4.5 mm` headroom under lid) |

## Box

### Lower tier (`Z = 2.0 .. 14.5 mm`, `2.0 mm` floor)

| Feature | Value | Why |
|---|---|---|
| Base floor | **`2.0 mm` thick** (`0.5 mm` bottom chamfer) | **`4.63×` stiffer** than `1.2 mm` — eliminates base flex and reinforces the finger-notch sills |
| Holder pocket | 101.0 × 66.4 × 12.5 mm, R1.5 corners, sharp floor | tuned from real print to eliminate holder rattle |
| Lower divider | 1.2 mm thick, `Z = 2.0 .. 14.5 mm` | separates lower dice and supports the caddy at `Z = 14.5 mm` |
| Lower 10-dice pocket | `30.6 × 66.4 × 12.5 mm`, sharp divider wall + `R5.0` far-end scoop | `25.6 mm` flat floor holds `2 × 5 = 10` dice dead-flat (`0.5 mm` below flat caddy) with a smooth `R5` scoop to slide them out |
| Far-right caddy support posts | two compact `2.0 × 3.0 mm` vertical corner posts (`Z = 2.0 .. 14.5 mm`, `R1.5` inner corners) | sits strictly in the `3.2 mm` margins outside the `60 mm` 5-die row (`\|y\| = 30.2 .. 33.2 mm`) while supporting the caddy's right corners |

### Upper tier (`Z = 14.5 .. 45.0 mm`) & tapered caddy guide slots

- All four walls stay `2.0 mm` thick (`132.8 × 66.4 mm` inside) up to
  **`Z = 25.8 mm`** (`11.8 mm` of open vertical room above the `12 mm` card
  holders so they lift out without hooking).
- At `Z = 25.8 .. 26.8 mm`, **both full-length long walls** ramp inward at 45°
  from **`2.0 mm → 3.0 mm`** (`132.8 × 64.4 mm` inside), while the two short
  end walls stay `2.0 mm` thick so the box length remains **`136.8 mm`**. This
  gives **3.38× stiffer** upper long walls, a sturdy **`1.65 mm` wide rim behind
  all four snap bumps** (`0.85 mm` on the `2.0 mm` short end walls), and
  `0.95 mm`/side alignment around the `62.5 mm` poker deck.
- **Tapered caddy guide slots:** Two `0.80 mm` deep × **`1.50 mm` wide** vertical
  slots are recessed into the front and back `3.0 mm` long walls at
  `x = +22.525 .. +24.025 mm` (`Z = 25.8 .. 45.0 mm`, `0.075 mm`/side snug fit
  for the caddy's `1.35 mm` wall, leaving `2.2 mm` wall / `0.85 mm` rim behind
  them, zero overhang). Over the top `4.0 mm` (`Z = 41.0 .. 45.0 mm`), each slot
  flares outward `+1.0 mm` per side into a `3.50 mm` lead-in funnel so the caddy
  self-centers on drop-in.

### Full-height finger notches

| Feature | Value | Why |
|---|---|---|
| Size | `22.0 mm` inner / `24.0 mm` outer width (`1.0 mm` 45° X–Y bevel at `\|y\| = 33.60 .. 34.60 mm`), `Z = 2.0 .. 45.0 mm`, R4 bottom, R2 top at `Z = 41.0 mm` | lets you grab both the poker deck and the 4 card holders off the floor while interlocking with the lid tabs to block dust |

## Token caddy (`caddy.stl`)

Drops straight through the `132.8 × 64.4 mm` upper opening (`x = +22.60 .. +66.10 mm`,
`43.5 × 63.8 × 30.3 mm`, `0.30 mm` clearance on right/front/back, resting flat at
`Z = 14.5 mm` and stopping `0.20 mm` below the lid underside).

| Feature | Value | Why |
|---|---|---|
| Flat solid Layer-1 base | `43.5 × 63.8 × 2.0 mm` solid flat floor (no vault, no bridge) | seats flat at `Z = 14.5 mm` (`0.5 mm` above holders & lower dice) and prints dead-flat on the bed with zero warping or bridging |
| Guided left card-stop wall | uniform `1.35 mm` thick × `65.8 mm` across tongues (`+1.00 mm` tongues on each end, `R2.0` top corners, `R0.55` vertical edges) | bounds the exact `89.0 mm` poker card bay with a clean flat wall and engages `0.70 mm` deep into each `0.80 mm` box slot (`0.10 mm`/side Y, `0.075 mm`/side X) |
| Centered round-token cradle | `Ø25.8 × 34.5 mm` semicircular U-trough (`R12.9`, `5.0 mm` pedestal bottom, `1.2 mm` end-stops with `14.0 mm` U-cutouts down to `Z = 12.5 mm`), flanked by two hollowed `6.15 × 34.5 mm` weight-saving truss chambers | centers `Ø25 mm` tokens with `0.5 mm` headroom under the lid while keeping the caddy light and rigid |
| Four corner dice towers + `14.0 mm` finger lanes | 4× `12.40 × 12.45 × 28.5 mm` corner pockets (`2` stacked dice each = `8` dice), full-height `1.0 × 26.0 mm` inner dividers with **`8.0 mm` push-up U-slots down to `Z = 4.0 mm` facing the `14.0 mm` token lanes**, and solid `1.0 × 26.0 mm` outer retaining walls | holds both stacked dice (`Z = 2 .. 26 mm`) firmly on all four sides with full-height braced `2.2 mm` corner ears so top dice never tip or spill when lifting the caddy, while the `8 mm` inner U-slots let you slide **both top and bottom dice straight up without moving the caddy** |

## Rim

| Feature | Value | Why |
|---|---|---|
| Height & step | top `4.0 mm` (`Z = 41.0 .. 45.0 mm`), stepped in `1.35 mm` on long walls (`1.20 mm` skirt + `0.15 mm` clearance) and `1.15 mm` on short ends (`1.00 mm` skirt + `0.15 mm` clearance) | gives deep lateral grip, tighter `0.15 mm` lid fit, and keeps closed height flush at `46.2 mm` |
| Rim width | **`1.65 mm`** on both `3.0 mm` long walls (`0.85 mm` behind guide slots), **`0.85 mm`** (2+ full lines) on the `2.0 mm` short ends | keeps the rim rigid behind all 4 snap bumps while keeping 2+ full lines on short ends and guide slots |
| Top outer chamfer | `0.6 mm` 45° | clears the lid's `0.5 mm` skirt-root fillet cleanly |

## Snap bumps

| Feature | Value | Why |
|---|---|---|
| Profile | 4× 45° trapezoid ridges on the long-wall rim: `0.45 mm` proud, `1.50 mm` tall (`0.60 mm` flat + two `0.45 mm` 45° flanks), `6.0 mm` long | `0.30 mm` interference (`0.45 - 0.15`) doubles engagement for a crisp, bag-safe `~18–26 N` (`~1.8–2.6 kg`) 4-snap retention force |
| Position | bottom `0.80 mm` above rim shoulder (`Z = 41.80 .. 43.30 mm`), centred at `x = ±45.9 mm` (`22.5 mm` from each end) | gives the lid's catch lip 4 full layers (`0.80 mm`) while leaving `0.75 mm` clear below the skirt-root fillet and staying clear of notches and guide slots |
| Tuning | adjust `BUMP_PROUD` (`0.40 mm` softer / `0.50 mm` firmer) and keep `RECESS_DEPTH >= BUMP_PROUD - SKIRT_CLEARANCE + 0.05 mm` | tunes click stiffness without changing `SKIRT_CLEARANCE = 0.15 mm` |

## Lid (`lid.stl`)

| Feature | Value | Why |
|---|---|---|
| Plate | `1.2 mm` thick, `136.8 × 70.4 mm`, `R3.5` corners, `0.6 mm` 45° top chamfer | prints flat on the bed with a clean first layer |
| Skirt | **`1.20 × 4.0 mm`** on long walls / **`1.00 × 4.0 mm`** on short ends (`0.15 mm` clearance over rim, `0.5 mm` root fillet) | thicker long-wall skirt holds a firm snap while leaving `0.85 mm` (2+ full lines) behind each `0.35 mm` recess |
| Snap recesses | 4× 45° trapezoid grooves inside long-wall skirt: `0.35 mm` deep, `6.4 mm` long, full depth `1.15 .. 2.40 mm` above skirt edge, `0.80 mm` flat lip below (4 layers @ `0.2 mm`) | leaves closed bumps unloaded (`0.05 mm` gap) with `0.85 mm` (2+ lines) of solid skirt behind each groove and a durable 4-layer catch lip |
| Stepped plug tabs | two full-height tabs (`40.0 mm` hang, `R2` root fillets, `R3` tip corners, `3.0 mm` slit above floor); **`4.0 → 3.0 mm` 60° root bevel** (`1.73 mm` tall at the lid plate) → **`3.0 mm`** upper body → 45° bevel → **`2.0 mm`** tip (`9.5 mm`); **`1.0 mm` 45° X–Y dust-seal bevel** (`23.6 → 23.2 mm` outer / `21.6 → 21.2 mm` inner, `0.20 mm` perpendicular clearance, `0.52 mm` outer / `0.48–1.48 mm` inner flat lands) | eliminates the sharp 90° inner plate-to-tab corner while clearing the `29 mm` poker deck (`0.27 mm` vertical gap), overlaps the chamfered box notch sides by **`0.80 mm`** in the card zone (blocking straight-in dust), self-centers and resists wall splay, matches the box's `R2` shoulders cleanly, prints with zero overhang, and clears the `66 mm` holders |

- **Open / close:** Span the `70.4 mm` box width and push both `3 mm` slits **straight up** together to release all 4 snaps; closes symmetrically either way round (~22.4 g PLA, `46.2 mm` closed height). Elephant's-foot compensation helps first-print fit.

## Printing

All three parts print flat on the bed with **no supports**:

- **`box.stl`:** upright (`Z = 0`). The `2.0 mm` floor, `Z = 25.8 mm` 45° inward
  ramp on both long walls, snug `1.50 mm` tapered guide slots, `R5.0` lower dice
  scoop, `2 × 3 mm` corner posts, rim, snap bumps, and full-height notches are
  100% support-free.
- **`caddy.stl`:** upright (`Z = 0`). **100% flat solid `2.0 mm` baseplate**
  (zero vault, zero bridging, zero corner lift — no brim needed); semicircular
  cradle, 4 corner dice towers, `14.0 mm` finger channels, and guide tongues
  print cleanly flat on the bed.
- **`lid.stl`:** upside down (`Z = 0`). Stepped tabs print thick (`4.0 → 3.0 mm`)
  at the bed and bevel inward to thin (`2.0 mm`) at the tip — zero overhang.

## Files

| File | What |
|---|---|
| `box.stl` | outer box (`136.8 × 70.4 × 45.0 mm`, `2.0 mm` floor, `3.0 mm` upper long walls, `~66.3 g`) |
| `caddy.stl` | flat-base token & dice caddy (`43.5 × 65.8 × 30.3 mm`, `14 mm` finger lanes, `26 mm` dice towers w/ `8 mm` inner U-slots, `~27.6 g`) |
| `lid.stl` | snap-fit lid with stepped `4.0 → 3.0 → 2.0 mm` dust-seal plug tabs (`41.2 mm` print height, `~22.4 g`) |
| `box_caddy_lid.stl` | all three parts arranged on one build plate (`188.3 × 148.8 × 45.0 mm`, `~116.3 g` total) |
| `box.py` | parametric generator: `.venv/bin/python box.py [out_dir]` |
| `DESIGN_RENDERS.md` | 2D cross-sections and 3D component views (images in `assets/`) |
