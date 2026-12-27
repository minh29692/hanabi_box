# Hanabi card holder — design

Status: draft · Owner: phamminh · Last updated: 2026-12-18

## Purpose

Hold one Hanabi hand (4–5 cards, 63 × 88 mm) upright, with the faces toward
the other players and the backs toward the owner.

## Overview

![Cross-section through a die pocket](die_pocket_section.png)

Three 3D-printed pieces: a base with a 16.17 mm solid rear foot, a 1 mm
backdrop, and a 1 mm front guard. The backdrop and guard each slide into the
base along a single tapered wedge joint whose base overhang sits at 45° (the
guard's tail uses a tilt-compensated 56.7° wedge face so its tilted slot still
prints at 45°). The cards stand in a channel between them and lean back against
the backdrop's top edge. The guard leans back ~11.7° so its top just touches
the front card, holding the hand in place. Windows in
the guard show the bottom of the cards. Four 12 mm d6 sit in pockets in the
rear foot as clue markers.

| Part | Size (mm) | Notes |
|------|-----------|-------|
| Base | 100 L × 33 D × 4 | solid 16.17 mm rear foot, two 45° slots (guard slot tilted) |
| Backdrop | 100 L × 27 H, 1 mm plate | 45° wedge tail along the bottom edge |
| Front guard | 100 L × 26.45 H, 1 mm plate, leaning back ~11.7° to touch the cards | tilt-compensated 56.7° wedge tail (45° in base); 4 windows |
| Joints | sliding 45° wedge, tapered, end stop | both slide in from the same end |
| Card channel | 4 mm | 5-card unsleeved stack leans ~7.8° (single card ~10.9°); ~2.5 mm spare |
| Hand layout | cards overlap 85% horizontally | the hand may overhang the holder's ends |

## Backdrop

| Feature | Value |
|---------|-------|
| Plate | **1 mm** thick, 27 mm tall including the tail (top 28.5 mm above the table) |
| Tail | wedge: 0.4 mm vertical tip, then **one 45° face** up to the plate; 4.0 mm wide at the bottom at the open end, narrowing to 3.7 mm at the end stop (the toe follows the taper) |
| Plate starts at | where the 45° face meets the plate: 4.9 mm above the table at the open end, 4.6 mm at the end stop |
| Plate → wedge corner | 135° inside corner, 0.5 mm fillet |
| Front face | flat from the tail bottom to the top; the cards lean on its top edge |
| Rounding | R0.45 on both top edges; R3 top corners seen from the front |
| Weight | ~4.0 g |

**Strength:** the cards load the top with about 7 gf, so the bending where the
plate meets the wedge is about 0.1 MPa, against about 50 MPa for PLA. Top
deflection is about 0.015 mm. A 1 mm plate feels flimsy in the hand and can
snap if forced; the generator can also make 1.5 mm (`V3_PLATE = 1.5`).

## Joint

The tail's rear is one 45° face from its tip up to the plate. The slot's rear
face follows the same line, cut into the solid foot, so tail and slot meet
along one long sloped surface.

| Feature | Value | Why |
|---------|-------|-----|
| Load face | one 45° face, 3.0 mm long inside the base (1.9 → 4.0 mm above the table) | large bearing area |
| Tail tip | 0.4 mm vertical at the rear-bottom corner | never a knife edge |
| Behind the slot | the solid 4 mm foot (≥ 1.0 mm at the slot bottom) | no thin wall to flex; the 45° overhang prints without supports |
| Slot opening at the base top | 2.0 mm at the open end, 1.7 mm at the end stop (follows the taper; tail bottom is 4.0 → 3.7 mm) | 2.0 mm of overlap all along holds the tail in |
| Sideways push on the slot face per 1 g of pull-out | ~1.0 g | a 45° face doesn't pry the slot open the way a shallow dovetail does |
| Taper | the tail's toe and 45° face **and** the slot's 45° face and rear wall all move 0.3 mm forward (horizontal) from the open end to the end stop | loose while sliding, line-to-line along the whole length once seated |
| End stop | slot closed at one end by a 2 mm wall | the backdrop slides in from the open end only |
| Lead-in | 0.3 mm chamfer at the slot entrance and the tail's leading end | eases starting the slide |

### Clearances (seated)

| Face | Clearance | Parameter |
|------|-----------|-----------|
| 45° face (load face) | **0** (line-to-line) | `V3_SEATED_CLEAR` |
| Front face | **0.1 mm** | `V3_FRONT_CLEAR` |
| Tail bottom | **0.05 mm** | `V3_BOTTOM_CLEAR` |
| Vertical rear tip | 0.2 mm (never bears) | `V3_TIP_CLEAR` |

- **Wobble:** ~1.8° toward the owner and ~1.4° toward the players,
  about 1.45 mm total at the backdrop top. The play scales with
  (front + bottom + 1.4 × 45°-face clearance) ÷ tail depth, so the front and
  bottom gaps matter as much as the 45° face.
- **In use:** the cards keep the backdrop at its backward limit, about 1.8°
  behind design (top ~0.75 mm back).
- **Insertion:** the taper keeps the 45° face looser while sliding in: slid
  back by `dx` mm, the 45° face opens by about 0.3·`dx`/98 mm horizontally
  (roughly 0.1 mm halfway), closing to the seated clearance only when fully
  home. The seated clearances above hold along the whole length (the generator
  checks for contact in four windows along X).
- **Tuning:** 0.05–0.1 mm is at the edge of what FDM reproduces, so check the
  fit after the first print. Too tight: raise `V3_FRONT_CLEAR` or
  `V3_SEATED_CLEAR` by 0.05. Still loose: set `V3_SEATED_CLEAR` to about −0.05
  (slight interference along the whole length when seated).

## Base

| y (mm, 0 = slot rear) | Feature |
|---|---|
| −16.17 – 0 | rear foot, **solid 4 mm** |
| 0 – 1.2 | solid behind the slot at the bottom; the 45° slot face cuts back into it |
| 1.2 – 5.2 | backdrop tail (open end: 4.0 mm wide at the bottom, 1.9 mm at the base top; end stop: 3.7 / 1.6 mm, toe at 1.5) |
| 5.2 – 5.3 | front clearance (0.1 mm) |
| 5.3 – 6.4 | slot wall (1.1 mm), channel rear wall |
| 6.4 – 10.4 | **4 mm card channel**, 1 mm floor (flat 3.4 mm between 0.3 mm fillets) |
| 10.4 – ~11.5 | guard slot wall, channel front wall (1.1 mm at the top, ~1.71 mm at the bottom: the slot leans back) |
| ~11.5 – ~15.8 | tilted guard slot (rotated 11.7° back about the guard's card-side face at the base top; wedge face compensated to 45° in the base; floor ≥ 1.04 mm) |
| ~15.8 – 16.83 | solid in front of the guard slot (≥ 1.0 mm) |

- **Cards:** 5 unsleeved cards (~1.5 mm) leave ~2.5 mm of spare room; five
  sleeved cards (~3 mm) leave ~1 mm. The bottoms settle against the channel's
  front wall.
- **Lean:** 5-card unsleeved stack leans about 7.8° (a single card from the
  front wall leans ~10.9°), plus ~1.6° from backdrop joint play under card load
  (≈ 9.4° for the 5-card stack). For 20° on the front card the channel would be
  ~9.5 mm (~8.5 mm counting joint play). About 60 mm of each card stands above
  the backdrop.
- **Forward fall / loose cards:** the tilted guard's top rests against the
  front card (5 unsleeved cards), so the hand can't flop forward or rattle.
- **Channel walls:** both 3 mm above the floor (top at 4 mm, level with the
  base top).
- **Weight:** ~10.4 g.
- **Depth:** 33 mm (−16.17 to +16.83).

## Front guard

A 1 mm windowed plate on a tapered sliding wedge joint in front of the card
channel. The guard's flat face faces the cards; its wedge face is on the front,
backed by the base.

**Tilt ("just touch") and overhang compensation:** the guard leans back so its
top rests on the front of a 5-card unsleeved stack. The generator solves for
the angle (currently **11.7°**, `GUARD_TOUCH_STACK = 1.5`; or set
`GUARD_TILT_DEG`). Rather than tilting a 45° mirrored tail—which would flatten
the base slot's overhang to 33.3° from horizontal (a 56.7° overhang from
vertical) and chop off the upper lip—the guard tail uses a **56.7°** (`45° + tilt`)
wedge face and sits **0.45 mm deeper** (`GUARD_TAIL_DROP = 0.45`, `GUARD_TAIL_W = 3.5`
narrowing to `3.2 mm` at the end stop). The guard still prints flat with zero
overhang (the wedge face slopes upward on the bed), while in the base the
tilted slot face sits at an exact **45° overhang** with a **≥ 1.04 mm** floor
and ~1.8 mm of vertical lip. Because the narrower tail sits closer to the
channel, the rear foot grows to 16.17 mm within the 33 mm `V3_BASE_DEPTH`.

- With 5 unsleeved cards the guard top just touches (no preload). With fewer
  cards there's a small gap (~0.6 mm for 3 cards); sleeved cards (~3 mm stack)
  would press it forward ~1.5 mm (the guard bends at ~0.8 N/mm, so ~120 gf):
  set `GUARD_TOUCH_STACK = 3.0` for sleeves.
- Under card load the backdrop leans ~1.8° back in its joint (~0.75 mm at the
  top). With the 45° compensated slot and line-to-line `GUARD_SEATED_CLEAR = 0`,
  the guard rocks **~1.4° toward the cards and ~2.1° toward the players (~3.5° /
  ~1.5 mm total at the top)**, matching the backdrop; gravity and the tilt keep
  it resting back against the cards. Tighten `V3_FRONT_CLEAR` to `0.05` (~1.0 mm
  total play) if you want an even snugger fit.

| Feature | Value | Parameter |
|---------|-------|-----------|
| Height | 26.45 mm part height including the deeper tail: top 27.5 mm above the table, 1 mm below the backdrop top | `GUARD_PART_HEIGHT`, `GUARD_TAIL_DROP` |
| Tail | 3.5 mm wide at the open end → 3.2 mm at the end stop; 56.7° wedge face (45° in the base); sits 0.45 mm deeper than the backdrop tail (floor ≥ 1.04 mm) | `GUARD_TAIL_W`, `GUARD_TAIL_DROP` |
| Plate | 1 mm; card-side face at the base top 11.6 mm from the slot rear, leaning back 11.7° | |
| Windows | 4, equal and evenly spread along the whole length (24.6 mm pitch) | `GUARD_WINDOWS` |
| Window size | 23.1 mm wide × 15 mm tall, from 8 to 23 mm above the table; 1 mm corner radii | `GUARD_WINDOW_Z`, `GUARD_WINDOW_R` |
| Posts | 1.5 mm between windows and at both ends | `GUARD_POST` |
| Top rail | 4.5 mm (23 → 27.5 mm above the table), only ~1.5 mm at the R3-rounded ends; R0.45 top edges | |
| Stiffness | top rail spans 23.1 mm between posts: ~0.05 mm deflection per 100 gf push (estimate, rigid posts); 3 windows is the minimum recommended | |
| Fit | **0 (line-to-line)** on the 45° base face, same as the backdrop; the generator checks contact along the full length, slide-out clearance, end stop, and ≥ 1.0 mm slot floor | `GUARD_SEATED_CLEAR` |
| Weight | ~2.2 g | |

- **What the windows show:** a 15 mm band near the bottom of the whole hand,
  where the bottom index sits (about 6–15 mm above the card's bottom edge with
  the diagonal artwork). The windows aren't tied to card positions.
- **Construction:** the STL is a single watertight manifold (`genus = 4`)
  formed by boolean subtraction of the four rounded-rectangle windows from the
  guard body.

## Stability

The failure that matters is the holder tipping **backward, toward the owner**:
it lands on its back with the cards face up. A card can't flip back on its own,
because the channel's front wall stops its bottom edge, so a push on a card
tips the whole holder. Tipping forward puts the cards face down and reveals nothing.

Assumptions: PLA ≈ 1.24 g/cm³ (thin parts print solid), 5 unsleeved cards
(~8.3 g), 12 mm d6 ≈ 1.8 g each, tipping edge at the foot's rear edge.
Computed from the mesh volumes and centroids.

| Base | Holder weight | Push at card tops (~88 mm) | at mid-card (~45 mm) | at backdrop top (~28.5 mm) |
|------|---------------|---------------------------|----------------------|--------------------------|
| **Die pockets, 4 dice seated** | ~16.6 g + 7.2 g dice | **~6.1 gf** | ~11.9 gf | ~18.8 gf |
| Die pockets, no dice | ~16.6 g | ~5.3 gf | ~10.4 gf | ~16.5 gf |
| (previous token-slot base, no tokens) | ~18.1 g | ~5.2 gf | ~10.2 gf | ~16.2 gf |
| (19.4 mm foot, for reference) | ~20.5 g | ~6.7 gf | ~13 gf | ~19 gf |
| (without the guard, 3.2 mm channel) | ~17.1 g | ~5.0 gf | ~9.8 gf | ~14.5 gf |

- The dice sit ~9.1 mm in front of the tipping edge, so they add ~14% to the
  push needed to tip the holder. The lighter base (the die pockets remove ~2 g
  from the rear foot) costs nothing, because that material sat close to the
  tipping edge.

- The foot depth is the strongest lever: every millimetre moves the tipping
  edge further behind all the weight.
- The guard and the deeper front add weight far in front of the tipping edge,
  which is why stability went up (estimated from the mesh volumes and
  centroids).
- Weight added near the rear edge barely helps; weight at the front, or a
  heavier backdrop, helps more. A 1.5 mm plate gives ~3.0 gf on the 10 mm foot.
- The holder slides only at about 6–8 gf at the base, so it tips before it
  slides, with or without dice.
- In use: pull cards straight up rather than tilting them back toward you.

## Hand layout and card artwork

The holder is 100 mm long and the cards overlap 85% horizontally, so each card
shows a 9.45 mm strip (a 5-card hand is ~101 mm wide). Place the first card at
the end-stop end (the left end as the other players see it).

None of the current card faces fit their corner index into a 9.45 mm strip
(the rank digit is only 30–65% visible, depending on the artwork). Options: add
a narrow index (rank ~8 mm tall plus a small suit icon within 1.5–8.5 mm of the
left edge) to the artwork, or overlap less (80% gives a 12.6 mm strip).

## Clue-dice pockets

Four square pockets in the rear foot hold standard **12 mm d6** as per-card
clue markers (bought dice, not printed). The face showing records the clue,
for example 1–5 for a number clue and a pip/colour convention or stickers for
a colour clue.

| Feature | Value | Parameter |
|---------|-------|-----------|
| Count, placement | 4, evenly spread: centres at 12.5 / 37.5 / 62.5 / 87.5 mm along the length (not tied to card positions) | `DIE_SLOTS` |
| Across the foot | 1.0 mm in front of the foot's centre (centres 7.08 mm behind the backdrop slot) | `DIE_SHIFT` |
| Shape | 12.2 × 12.2 mm square (12 mm die + 0.1 mm per side; was 0.2, dice felt loose) | `DIE_SIZE`, `DIE_CLEAR` |
| Depth | 3.0 mm, leaving a 1.0 mm floor | `DIE_POCKET_DEPTH` |
| Lead-in | 0.5 mm × 45° chamfer around each opening (13.2 mm square at the top) | `DIE_POCKET_CHAMFER` |
| Margins | ~3.0 mm wall behind each pocket (~1.6 mm of flat top between the chamfer and the 0.8 mm rear rounding); in front, 1.86–2.09 mm minimum to the backdrop slot (at the slot's lower rear tip, thinnest toward the open end because the slot tapers forward toward the end stop; the generator checks it stays ≥ 1.0 mm); 12.8 mm between pockets | |

- A seated die stands 9.0 mm above the base top (13.0 mm above the table),
  well below the backdrop, so the other players can't see it.
- **Grip:** 3.0 mm of the die is in the pocket. Spinning in place is limited
  to ~1° by the 0.1 mm clearance (and never changes the face). Rolling to a
  new face needs the die lifted ~1.5 mm first (3.0 mm depth minus the 0.5 mm
  lead-in and the die's ~1 mm corner rounding); a sideways push just jams it
  against the walls, and the holder slides or tips (~5–10 gf) long before the
  die can roll. The real risks are a finger lifting a die or the holder
  tipping over. The base can't get taller without breaking the 12 mm stack
  (base + backdrop + guard) in the box.
- **Fit:** the generator checks a sharp-cornered 12 mm cube drops into every
  pocket (square and skewed 1°). If your dice are oversize or the pockets
  print tight, raise `DIE_CLEAR`; if they rattle, lower it. Then regenerate.
- **Storage:** 4 holders need 16 dice; [`box.py`](../box.py) already includes
  dedicated lower-pocket storage for 20 × 12 mm d6 (with 4 spare).

## Rounded edges

| Edge | Radius |
|------|--------|
| Channel floor corners | 0.3 mm fillets |
| Channel wall top edges (both sides) | 0.4 mm |
| Foot rear top edge, base front top edge | 0.8 mm |
| Backdrop and guard top edges | 0.45 mm |
| Backdrop and guard top corners (seen from the front) | 3 mm |
| Guard window corners | 1 mm (reduces stress where posts meet the rails) |
| Plate → wedge face | 0.5 mm fillet (backdrop and guard) |

Kept sharp on purpose: edges on the print bed, the joint faces (they set the
fit), and the base's end corners.

## Printing and assembly

- **Base:** upright, as modelled. No supports (both slot overhangs are 45°).
- **Backdrop:** flat on its front face, 45° face up. No supports.
- **Front guard:** flat on its card-side face, 56.7° wedge face up. No supports.
- Turn on elephant's-foot compensation (or set the first-layer horizontal
  expansion to −0.1 to −0.15 mm): the backdrop's bed face slides against the
  slot's front wall.
- If the joint is too tight or too loose, tune the clearances (see
  [Clearances](#clearances-seated)) and regenerate.
- Slide the backdrop and the guard in from the open end, chamfered tail end
  first, until they stop.

## Files

Generated by [card_holder.py](card_holder.py) (Python 3 with `manifold3d` and
`numpy`, same as `box.py`; parameters at the top). Run
`.venv/bin/python card_holder/card_holder.py` from the repo root to
regenerate. The generator checks each mesh is closed, that the seated
backdrop and guard don't overlap the base (or each other), that they touch the
base's 45° faces along the whole length when seated, that both slide out
without snagging, that the end stop engages, that the guard slot keeps a
≥ 1.0 mm floor, that a 12 mm die fits each pocket, and that the pockets keep
≥ 1.0 mm of solid to the backdrop slot.
The overview cross-section is drawn by [render_section.py](render_section.py)
(`.venv/bin/python card_holder/render_section.py`, needs `pillow`).

| File | Print orientation | Size (mm) | ~PLA |
|------|-------------------|-----------|------|
| **`card_holder_plate.stl`** | all three parts, ready to print (tilted guard base) | 100 × 98.45 bed area, 4 tall: backdrop + guard + base | 16.6 g |
| **`card_holder_straight_plate.stl`** | all three parts, ready to print (straight guard base) | 100 × 97.92 bed area, 4 tall: backdrop + guard + straight base | 16.3 g |
| `card_holder_base.stl` | upright | 100 × 33 × 4, two 45° slots (guard slot tilted), 4 die pockets | 10.5 g |
| `card_holder_base_straight.stl` | upright | 100 × 32.47 × 4, upright 0° guard slot (56.7° / 33.3° overhang, reuses `card_holder_guard.stl`), 4 die pockets | 10.2 g |
| `card_holder_backdrop.stl` | flat on its front face | 100 × 27 × 4 | 4.0 g |
| `card_holder_guard.stl` | flat on its card-side face | 100 × 26.45 × 3.5, 4 windows | 2.2 g |

## Decisions

- Three pieces: base, backdrop and front guard, on tapered sliding wedge
  joints (both base slot overhangs at 45°) with a shared end stop.
- 1 mm backdrop plate, 27 mm tall.
- Base 33 mm deep; the rear foot (16.17 mm) takes whatever the tilted guard
  slot leaves.
- 4 mm card channel (5-card unsleeved stack leans ~7.8°); front guard 26.45 mm tall incl. tail (top 27.5 mm above table, 1 mm below the backdrop) with
  4 evenly spaced windows
  (23.1 × 15 mm, 8–23 mm above the table, 1.5 mm posts, 1 mm corner radii).
- No ballast in the base.
- 100 mm long, cards overlapping 85%.
- 4 square pockets in the rear foot for 12 mm d6 clue markers (25 mm pitch,
  12.2 mm square, 3.0 mm deep on a 1.0 mm floor, 0.5 mm lead-in); replaces the
  printed I/T tokens.

## Open questions

- Final clearances, after test-printing the compensated 45° guard joint.
