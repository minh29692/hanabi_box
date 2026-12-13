# Hanabi box — reinforced long-wall + vaulted-caddy design

Status: draft · Owner: phamminh · Last updated: 2026-12-02

## Purpose

An ultra-compact, support-free 3D-printed box holding a full Hanabi set in
**123.2 × 70.4 × 46.2 mm** (`5.0 mm` shorter than the original single-tier box)
with a **rigid 2.0 mm floor, 3.0 mm reinforced upper long walls, and a sturdy
1.65 mm rim behind all four snap bumps**:

- **Left bay (direct stacked, no card tray):**
  - **Bottom:** 4 disassembled card holders (100 × 66 × 12 mm stacked 2 × 2).
  - **Top:** 1 deck of poker cards (62.5 × 89 × 29 mm) sitting directly on top
    of the card holders (`43.0 mm` combined internal height, `2.0 mm` headroom).
- **Right bay (vaulted two-tier with guided token caddy):**
  - **Bottom:** 20 loose T tokens (`17.0 × 66.4 mm`, `16.3 mm` clear vaulted
    height with R2.5/R5 scoops).
  - **Top:** Removable vaulted token caddy (`28.5 × 63.8 × 30.3 mm`, plus
    `1.0 mm` guide tongues) that self-aligns into snug `1.50 mm` tapered guide
    slots in the 3.0 mm long walls, seats at `Z = 14.5 mm` (`0.5 mm` above the
    holders so no bottom card slides underneath), vaults upward `+3.8 mm` over
    the T-token pocket, and holds 11 round tokens (`Ø25 × 3 mm` each; `34.5 mm`
    horizontal cradle).

## Overview

| | Size (mm) |
|---|---|
| **Box outside** | **123.2 × 70.4 × 45.0** |
| **Closed with lid** | **123.2 × 70.4 × 46.2** |
| **Total internal height (floor → lid underside)** | **43.0** (`Z = 2.0 .. 45.0 mm`, `2.0 mm` floor) |
| Token caddy (outside) | 28.5 × 63.8 × 30.3 (29.9 mm at central card-stop bump; 65.8 mm across guide tongues) |

### Internal compartment dimensions (lid closed)

| Compartment | Internal size (L × W × H, mm) | Fits | Notes |
|---|---|---|---|
| **Card holder pocket** | **101.0 × 66.4 × 12.5** | 4 holders (`100 × 66 × 12`) | `Z = 2.0 .. 14.5 mm` (`R1.5` corners); `66.4 mm` width continues up to `Z = 25.8 mm` |
| **Poker card area** | **89.0 × 64.4 × 31.0** *(above `12 mm` holders)* | 1 poker deck (`88.9 × 62.5 × 29`) | **43.0 mm** combined internal height with holders (`Z = 2.0 .. 45.0 mm`, `2.0 mm` total headroom); `30.5 mm` above `Z = 14.5 mm` divider; tightened from `90.4 → 89.0 mm` via central `1.40 mm` bump on caddy wall |
| **11 round tokens (caddy cradle)** | **Ø25.8 × 34.5 × 25.5** *(cradle bottom → lid)* | 11 round tokens (`Ø25 × 33`) | Semicircular U-trough (`Z = 19.5 .. 45.0 mm`, `0.5 mm` headroom under lid) |
| **T-token area** | **17.0 × 66.4 × 16.3 max** *(12.5 at edges)* | 20 loose T tokens (`~8,100 mm³`) | `Z = 2.0 .. 14.5 mm` pocket + `3.8 mm` caddy underside vault (`~16,317 mm³` usable, `49.6%` fill); `52.4 mm` open between corner posts |

## Box

### Lower tier (`Z = 2.0 .. 14.5 mm`, `2.0 mm` floor)

| Feature | Value | Why |
|---|---|---|
| Base floor | **`2.0 mm` thick** (`0.5 mm` bottom chamfer) | **`4.63×` stiffer** than `1.2 mm` — eliminates base flex and reinforces the finger-notch sills |
| Holder pocket | 101.0 × 66.4 × 12.5 mm, R1.5 corners, sharp floor | tuned from real print to eliminate holder rattle |
| Lower divider | 1.2 mm thick, `Z = 2.0 .. 14.5 mm` | separates T tokens and supports the token caddy at `Z = 14.5 mm` |
| T-token pocket | 17.0 × 66.4 mm, `12.5 mm` box depth + `3.8 mm` chamfered caddy vault (`16.3 mm` clear height), R2.5 divider / R5 far-end scoops | ~16,317 mm³ usable (**`49.6%` fill** for 20 loose T tokens) |
| Far-right caddy support posts | two 2.0 × 7.0 mm vertical corner posts (`Z = 2.0 .. 14.5 mm`, R1.5 rounded inner corners) | reaches under the 63.8 mm caddy's right foot rail while leaving 52.4 mm of open R5 scoop in the middle |

### Upper tier (`Z = 14.5 .. 45.0 mm`) & tapered caddy guide slots

- All four walls stay `2.0 mm` thick (`119.2 × 66.4 mm` inside) up to
  **`Z = 25.8 mm`** (`11.8 mm` of open vertical room above the `12 mm` card
  holders so they lift out without hooking).
- At `Z = 25.8 .. 26.8 mm`, **both full-length long walls** ramp inward at 45°
  from **`2.0 mm → 3.0 mm`** (`119.2 × 64.4 mm` inside), while the two short
  end walls stay `2.0 mm` thick so the box length remains **`123.2 mm`**. This
  gives:
  - **3.38× stiffer** upper long walls from end to end,
  - a sturdy **`1.65 mm` wide rim behind all four snap bumps** (`0.85 mm` on the
    `2.0 mm` short end walls),
  - `0.95 mm`/side alignment around the `62.5 mm` poker deck.
- **Tapered caddy guide slots:** Two `0.80 mm` deep × **`1.50 mm` wide** vertical
  slots are recessed into the front and back `3.0 mm` long walls at
  `x = +30.725 .. +32.225 mm` (`Z = 25.8 .. 45.0 mm`, `0.075 mm`/side snug fit
  for the caddy's `1.35 mm` wall, leaving `2.2 mm` wall / `0.85 mm` rim behind
  them, zero overhang). Over the top `4.0 mm` (`Z = 41.0 .. 45.0 mm`), each slot
  flares outward `+1.0 mm` per side into a `3.50 mm` lead-in funnel so the caddy
  self-centers when dropped in.

### Full-height finger notches

| Feature | Value | Why |
|---|---|---|
| Size | `22.0 mm` inner / `24.0 mm` outer width (`1.0 mm` 45° X–Y bevel at `\|y\| = 33.60 .. 34.60 mm`), `Z = 2.0 .. 45.0 mm`, R4 bottom, R2 top at `Z = 41.0 mm` | lets you grab both the poker deck and the 4 card holders off the floor while interlocking with the lid tabs to block dust |

## Token caddy (`caddy.stl`)

Drops straight through the `119.2 × 64.4 mm` upper opening (`x = +30.8 .. +59.3 mm`,
`28.5 × 63.8 × 30.3 mm`, `0.30 mm` clearance on all 4 sides, resting flat at
`Z = 14.5 mm` and stopping `0.20 mm` below the lid underside).

| Feature | Value | Why |
|---|---|---|
| Zero-gap card-stop base | seats flat at `Z = 14.5 mm` (`0.5 mm` above the `12 mm` holders) | prevents bottom cards of the poker deck from sliding underneath the caddy |
| Chamfered recessed vault | enclosed `3.8 mm` tall underside recess (`x = +41.6 .. +57.95 mm`, `3.0 mm` end walls at `\|y\| = 28.9 .. 31.9 mm`) with `3.4 mm` 45° stress-relief chamfers (`0.4 mm` vertical base, `9.55 mm` flat bridge, `1.2 mm` ceiling) | boosts T-token cavity to ~16,317 mm³ (`49.6%` fill for 20 tokens) while giving wide `3.0 mm` Layer-1 anchor pads at both ends to prevent corner lift, keeping the bridge under 10 mm, and bracing the `1.35 mm` right rail right above Layer 2 |
| Guided left card-stop wall | uniform `1.35 mm` thick × `65.8 mm` across tongues (`+1.00 mm` tongues on each end, `R2.0` top corners, `R0.55` vertical edges) + central **`1.40 × 36.0 mm` card-stop bump** (45° side & top lead-in chamfers) | tightens the poker card bay from `90.4 → 89.0 mm` without changing the box, prints flat on the bed (zero overhang), and engages `0.70 mm` deep into each `0.80 mm` box slot (`0.10 mm`/side Y clearance, `0.075 mm`/side snug X clearance in the `1.50 mm` slot) |
| Compact open-ended cradle | `28.5 × 36.9 × 30.3 mm` outer (`Ø25.8 × 34.5 mm` semicircular U-trough, `R12.9`, `1.35 mm` walls, `R1.0` outer vertical edges) | zero gap to right wall, `0.5 mm` headroom over `Ø25 mm` tokens under lid, open front/back ends with `14 mm` U-cutouts (`Z = 12.5 mm`) |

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
| Position | bottom `0.80 mm` above rim shoulder (`Z = 41.80 .. 43.30 mm`), centred at `x = ±39.1 mm` (`22.5 mm` from each end) | gives the lid's catch lip 4 full layers (`0.80 mm`) while leaving `0.75 mm` clear below the skirt-root fillet and staying clear of notches and guide slots |
| Tuning | adjust `BUMP_PROUD` (`0.40 mm` softer / `0.50 mm` firmer) and keep `RECESS_DEPTH >= BUMP_PROUD - SKIRT_CLEARANCE + 0.05 mm` | tunes click stiffness without changing `SKIRT_CLEARANCE = 0.15 mm` |

## Lid (`lid.stl`)

| Feature | Value | Why |
|---|---|---|
| Plate | `1.2 mm` thick, `123.2 × 70.4 mm`, `R3.5` corners, `0.6 mm` 45° top chamfer | prints flat on the bed with a clean first layer |
| Skirt | **`1.20 × 4.0 mm`** on long walls / **`1.00 × 4.0 mm`** on short ends (`0.15 mm` clearance over rim, `0.5 mm` root fillet) | thicker long-wall skirt holds a firm snap while leaving `0.85 mm` (2+ full lines) behind each `0.35 mm` recess |
| Snap recesses | 4× 45° trapezoid grooves inside long-wall skirt: `0.35 mm` deep, `6.4 mm` long, full depth `1.15 .. 2.40 mm` above skirt edge, `0.80 mm` flat lip below (4 layers @ `0.2 mm`) | leaves closed bumps unloaded (`0.05 mm` gap) with `0.85 mm` (2+ lines) of solid skirt behind each groove and a durable 4-layer catch lip |
| Stepped plug tabs | two full-height tabs (`40.0 mm` hang, `R2` root fillets, `R3` tip corners, `3.0 mm` slit above floor); **`4.0 → 3.0 mm` 60° root bevel** (`1.73 mm` tall at the lid plate) → **`3.0 mm`** upper body → 45° bevel → **`2.0 mm`** tip (`9.5 mm`); **`1.0 mm` 45° X–Y dust-seal bevel** (`23.6 → 23.2 mm` outer / `21.6 → 21.2 mm` inner, `0.20 mm` perpendicular clearance, `0.52 mm` outer / `0.48–1.48 mm` inner flat lands) | eliminates the sharp 90° inner plate-to-tab corner while clearing the `29 mm` poker deck (`0.27 mm` vertical gap), overlaps the chamfered box notch sides by **`0.80 mm`** in the card zone (blocking straight-in dust), self-centers and resists wall splay, matches the box's `R2` shoulders cleanly, prints with zero overhang, and clears the `66 mm` holders |

- **Open / close:** Span the `70.4 mm` box width and push both `3 mm` slits **straight up** together to release all 4 snaps; closes symmetrically either way round (~20.8 g PLA, `46.2 mm` closed height). Elephant's-foot compensation helps first-print fit.

## Printing

All three parts print flat on the bed with **no supports**:

- **`box.stl`:** upright (`Z = 0`). The `2.0 mm` floor, `Z = 25.8 mm` 45° inward
  ramp on both long walls, snug `1.50 mm` tapered guide slots, R2.5/R5 scoops,
  R1.5 corner posts, rim, snap bumps, and full-height notches are support-free.
- **`caddy.stl`:** upright (`Z = 0`). Closed `3.0 mm` vault end pads tie the
  underside into one continuous Layer 1 frame to prevent corner lifting, with
  `3.4 mm` 45° chamfers cutting the flat bridge down to **`9.55 mm`**;
  semicircular cradle and integrated guide tongues print cleanly flat on the bed.
- **`lid.stl`:** upside down (`Z = 0`). Stepped tabs print thick (`4.0 → 3.0 mm`)
  at the bed and bevel inward to thin (`2.0 mm`) at the tip — zero overhang.

## Files

| File | What |
|---|---|
| `box.stl` | ultra-compact outer box (`123.2 × 70.4 × 45.0 mm`, `2.0 mm` floor, `3.0 mm` upper long walls) |
| `caddy.stl` | vaulted token caddy with `1.0 mm` guide tongues & `1.4 mm` card-stop bump (`29.9 × 65.8 × 30.3 mm`) |
| `lid.stl` | snap-fit lid with stepped `4.0 → 3.0 → 2.0 mm` dust-seal plug tabs (`41.2 mm` print height) |
| `box_caddy_lid.stl` | all three parts arranged on one build plate (`159.7 × 148.8 × 45.0 mm`) |
| `box.py` | parametric generator: `.venv/bin/python box.py [out_dir]` |
| `DESIGN_RENDERS.md` | 2D cross-sections and 3D component views (images in `assets/`) |
