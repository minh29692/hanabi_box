# Card holder box — design

Status: draft · Owner: phamminh · Last updated: 2026-11-28

## Purpose

A compact 3D-printed box with a lid that holds:

- **4 disassembled card holders**, each 100 × 33 × 6 mm, stacked 2 × 2
  (100 × 66 × 12 mm together).
- **20 T tokens**, loose, easy to dump in and pick out.

## Overview

| Top view (no lid) | Side view (no lid) |
|---|---|
| ![Top view](box_top.png) | ![Side view](box_side.png) |

| | Size (mm) |
|---|---|
| **Box outside** | **128.2 × 70.4 × 13.7** |
| Closed with lid | 128.2 × 70.4 × **14.9** |
| Holder pocket (inside) | 101 × 66.4 × 12.5 |
| Token pocket (inside) | 22 × 66.4 × 12.5 |
| Weight (PLA, approx.) | box ~27 g, lid ~16 g |

The two pockets sit side by side: the token pocket runs along the holders'
66 mm side, separated by a 1.2 mm divider.

## Holder pocket

| Feature | Value | Why |
|---------|-------|-----|
| Size | 101 × 66.4 mm | 100 × 66 plus 0.5 mm clearance in length and 0.2 mm per side in width |
| Depth | 12.5 mm | two 6 mm layers plus 0.5 mm headroom under the lid |
| Corner radius | R1.5 | the holders have square corners; with 0.5 mm clearance the pocket corners can be rounded up to ~R1.7 before they touch |
| Finger notches | one in each long wall, centred on the box length (so the lid fits either way round; this sits 11.6 mm off the holders' centre, which still grips fine), 22 mm wide, cut through the wall down to the floor top (the 1.2 mm floor stays as a sill). U-shaped: **R4 rounded bottom corners** for a fingertip, R2 rounded top edges | you can grip both layers of holders right down to the floor |
| Floor edges | sharp | a fillet would lift the holders' edges |

## Token pocket (20 T tokens)

The T token is T-shaped from above: a 10 × 3 mm bar plus a 3 mm-wide stem
(10 × 6.5 mm outline), 10 mm tall. Its volume is 40.5 mm² × 10 mm ≈ 405 mm³,
so 20 tokens are about **8,100 mm³** of solid plastic.

Loose, randomly dumped pieces like these pack at roughly 50–60% density, so
the pile needs about **13,500–16,200 mm³**.

| Feature | Value | Why |
|---------|-------|-----|
| Size | 22 × 66.4 × 12.5 mm | ~17,600 mm³ usable after the scoops |
| Fill with 20 T tokens | **~46%** of the pocket's volume | room for a loose, random pile; nothing has to be arranged |
| Depth | 12.5 mm (same as the holder pocket) | a token standing on end (10 mm) still fits under the lid |
| Width | 22 mm | wider than a token's diagonal (~11.9 mm) and wide enough for fingers |
| Floor scoops | R6 cove along the far end wall, R3 along the divider | tokens slide up and out instead of jamming in the corners |
| Corner radius | R1.5 vertical corners | |

A narrower pocket would still hold the tokens by volume: 18 mm gives about
56% fill, right at the edge for a loose pile. But 22 mm keeps the pile low and
loose and leaves room for a finger. The box is only 4 mm longer for it.

## Walls, floor and rim

| Feature | Value |
|---------|-------|
| Outer walls | 2.0 mm |
| Divider | 1.2 mm, full height |
| Floor | 1.2 mm |
| Outer corners (seen from above) | R3.5 (R1.5 pocket radius + 2 mm wall) |
| Bottom outer edge | 0.5 mm chamfer (keeps the first layer clean; a round would overhang) |
| Lid rim | top 3 mm of the outer wall stepped in by 1.05 mm (0.85 mm skirt + 0.2 mm clearance), leaving a 0.95 mm-wide rim (the dark band in the top view); 0.6 mm chamfer on the rim's top outer edge to clear the lid's skirt-root fillet |
| Snap bumps | 4 ridges on the outer face of the rim with a **45° trapezoid** profile: 0.3 mm proud, 1.5 mm tall (1.0 mm flat face + two 45° flanks), 6 mm long; bottom 0.4 mm above the shoulder; one on each long-wall segment (centres 41.6 mm either side of the box centre, i.e. 22.5 and 105.7 mm from one end), clear of the notches (orange in the top view) |

![Rim detail](box_rim_detail.png)

## Lid

![Lid](box_lid.png)

| Feature | Value |
|---------|-------|
| Plate | 1.2 mm, 128.2 × 70.4 mm, R3.5 corners, 0.6 mm 45° chamfer on the top edge (it prints on the bed, where a round would overhang) |
| Skirt | 0.85 mm thick, 3 mm tall; slips over the rim (0.2 mm clearance), rests on the shoulder and sits flush with the box sides; 0.5 mm fillet where it meets the plate |
| Snap recesses | 4 matching 45° trapezoid grooves inside the skirt, **0.15 mm deep**, full depth from 0.55 to 2.0 mm above the skirt's bottom edge, 45° flanks. Below each recess is a **flat 0.4 mm lip** at full skirt thickness (2 layers at 0.2 mm) that the bump clicks past; a lip that is only a sub-layer 45° wedge would print unreliably and wear off fast. The lip stays below 0.6 mm so the closed bump still has 0.2 mm clearance, and the closed lid can lift only ~0.2 mm before the lip catches. The bump reaches only 0.1 mm into the skirt (0.3 mm bump − 0.2 mm clearance), so a 0.15 mm recess leaves it unloaded when closed while keeping ~0.7 mm of skirt (2 lines) |
| Notch-plug tabs | one per finger notch: 21.6 mm wide (0.2 mm clearance to the notch), 2 mm thick (flush with the wall), hanging 9.5 mm below the plate with R3 rounded bottom corners; they stop 3 mm above the floor |
| Closed height | 14.9 mm (the tabs and skirt sit within the box height) |
| Weight | ~16 g PLA |

![Closed box](box_closed_side.png)

**How it holds:** the skirt's bottom edge has to ride over the bumps both ways.
Closing, the bump's upper 45° flank pushes the skirt edge outward about 0.1 mm
(0.3 mm bump minus 0.2 mm clearance) until the bump drops into the recess
with a click. Lifting, the recess's lower flank meets the bump's lower flank
and the skirt edge has to flex out again, over all four bumps at once, so the
lid stays on if the box tips or gets jostled in a bag.

**How to open:** put a fingernail or fingertip into the 3 mm slit under a
tab and push up. That side's two bumps release and the lid tilts up; then lift
it away and the other side releases. To close, set the lid on either way
round (the notches, tabs and bumps are all symmetric about the box centre)
and press along both long sides until it clicks.

**What the tabs do:** they plug the finger notches, so with the lid on only
the 3 mm slits show (about 40 mm² per side instead of ~245 mm²). They also
brace the gaps in the long walls and locate the lid. With the lid off, the
notches are fully open for gripping the holders.

**Durability:** the limit is the skirt bending, not the bump. Flexing the
skirt outward bends it across its print layers (PLA's weakest direction), and
the strain at its root grows the closer the bump sits to the root:

| Bump | Skirt strain (rough) | PLA |
|---|---|---|
| 0.3 mm, halfway up the rim (first draft) | ~8% | likely to crack the skirt or flatten the bumps fast |
| **0.3 mm 45° trapezoid, 0.2 mm clearance (0.1 mm flex), low on the rim (this design)** | ~1.5% by a simple estimate, under ~1% in practice: only the skirt's bottom edge flexes, as far from the root as possible, and the bend spreads along the skirt | fine for repeated use (PLA yields at ~2–3%) |

The 45° trapezoid prints more predictably than a tiny half-round: its sloped
flanks span about 8 layers and give a cleaner, more consistent click.

The bumps sit in deeper recesses when closed, so nothing is loaded and nothing
creeps; the 0.5 mm fillet removes the sharp corner where a crack would start.
Expect a reliable click for hundreds to thousands of opens in PLA, softening
slowly as the ridges wear. PETG stretches much further before damage and is
the better choice for snaps if you have it.

**Tuning:** too stiff to open, lower the bumps to 0.25 mm; too weak, raise them
to 0.35 mm (keep the recess depth ≥ bump height − skirt clearance + 0.05 mm). The 0.2 mm
skirt clearance stays the same. If the click wears soft, reprint the lid with
slightly taller bumps; the box doesn't change.

Why this lid: a slip-over lid on a rim keeps the inside of the box clear, so
no lip eats into the pockets, and it adds only the 1.2 mm plate to the height.
The snap bumps add retention without any size cost, and the tabs close up the
finger notches. (Compared: sliding lid +0.4 mm and grooves crossing the
notches; plug lid, magnets or a hinge would each grow the box 2.6–4 mm.)

## Printing

- **Box:** upright, open side up. No supports: the finger notches, rim, snap
  bumps and scoops are all printable. The full-height notches split each long
  wall into two segments; the floor, end walls and divider keep the box rigid,
  and the lid's tabs brace the gaps when closed.
- **Lid:** upside down (top face on the bed), skirt and tabs up. No supports:
  the tabs are 2 mm fins standing 9.5 mm tall, and the recesses are shallow
  grooves in a vertical face.
- Elephant's-foot compensation helps the lid skirt fit over the rim.
- Clearances to check on the first print: holder pocket (0.5 mm per side), lid
  skirt (0.2 mm), tabs in the notches (0.2 mm) and the snap bump height
  (0.3 mm).

## Files

| File | What |
|------|------|
| `box.stl` | the box, print orientation |
| `lid.stl` | the lid, upside down in print orientation |
| `box_and_lid.stl` | both parts side by side on one plate |
| `box.py` | generator: `python3 box/box.py [out_dir]` (imports `../card_holder.py`) |

## Decisions

- Two full-height finger notches, one in each long wall, each plugged by a lid
  tab when closed.
- Notches, tabs and snap bumps centred / symmetric on the box length, so the
  lid has no front or back.
