# Hanabi Box

A compact, **100% support-free** 3D-printed storage box for a full Hanabi set plus **20× 12 mm d6 dice**, featuring a **100% symmetric full-cover telescoping lid** and **two removable flat-base caddies** (**`134.5 × 74.7 × 47.5 mm`** closed, `~159.6 g` PLA).

| Open (Loaded) | Closed |
|---|---|
| ![Open Hanabi box loaded with card caddy, 20 stacked dice, and twin-stack token caddy](assets/render_loaded_open.png) | ![Closed Hanabi box showing symmetric full-cover lid and bottom thumb cutout](assets/render_closed.png) |

## What It Holds

- **1 deck of poker cards** (`88.9 × 62.5 × 29.0 mm`, `R3`) inside a removable **flat-base card caddy** that doubles as a tabletop draw-pile tray.
- **4 disassembled card holders** (`100 × 33 × 6 mm` each, stacked 2×2 = `100 × 66 × 12 mm`, see [card_holder/design.md](card_holder/design.md)) on a rigid `2.0 mm` floor underneath the card caddy.
- **11 round tokens** (`Ø25 × 3 mm`) in a minimal-height **flat-base twin-stack caddy** (`6 + 5` flat stacks, up to 12 max) with dual-side `14 mm` U-slots and a center finger-hook pocket.
- **20× 12 mm d6 dice** (`2 × 5 × 2 = 24 × 60 × 24 mm`) in a rattle-free lower pocket (`0.8 mm` X / `0.8 mm` Y / `0.4 mm` Z clearance) beneath the token caddy.

![Exploded assembly of the 4-part Hanabi box](assets/render_exploded.png)

## Design Highlights

- **100% symmetric full-cover telescoping lid:** Wraps down to the `4.5 mm` bottom plinth to completely dust-seal all 6 side finger cutouts, closes either way round (`180°` symmetric), uses 4 crisp snap detents (`x = ±36.0 mm`), and opens smoothly via centered `14.0 × 4.5 mm` bottom thumb cutouts.
- **Two-colour "Hanabi" lid inlay:** a flush `0.6 mm` brush **"Hanabi"** + firework inlay (Kalam Bold, `115 × 54 mm`, all features `>= 1.4 mm` for a `0.4 mm` nozzle) on the lid top, printed face-down so it comes out glass-smooth. Print `lid.stl` + `lid_text.stl` with two filaments (e.g. Bambu AMS), or `lid.stl` alone on a single-colour printer for a debossed engraving.
- **Seam-aligned dice & token cutouts:** `12.5 mm` front/back cutouts and twin `11.0 mm` right-end cutouts at `y = ±18.0 mm` (from `Z = 7.0 mm`, flaring smoothly via a `45°` S-curve from `Z = 25.6 .. 29.2 mm` to `14.0 mm` at token level to match both token caddy U-slots with zero sharp corners), all straddling the dice seams. Sizes were tuned on the printed test box; the wider front/back cutouts let a lone loose die slip out when tilted, but a full pocket stays put.
- **100% support-free FDM printing:** Every part prints flat on the bed with zero supports (`0.0°` max overhang on both caddies, `45.0°` max on box and lid). All 4 parts fit on one `208.9 × 157.4 mm` build plate.

![Longitudinal cross-section showing holders, card caddy, 20 stacked dice, token caddy, and symmetric lid](assets/render_sec_xz.png)

## Printable STL Files

| File | Print Orientation | Size (mm) | Est. PLA | Notes |
|---|---|---|---|---|
| [`box.stl`](box.stl) | Upright (`Z = 0`) | `134.5 × 74.7 × 45.4` | `~63.8 g` | Inner box with `4.5 mm` plinth, smooth walls, `2.0 / 1.2 mm` floor & symmetric snaps |
| [`card_caddy.stl`](card_caddy.stl) | Upright (`Z = 0`) | `97.1 × 66.4 × 30.8` | `~23.7 g` | Flat-base poker deck caddy (`1.2 mm` floor, `50 mm` right slot, `0.0°` overhang) |
| [`caddy.stl`](caddy.stl) | Upright (`Z = 0`) | `28.8 × 66.4 × 19.4` | `~16.8 g` | Minimal `6 + 5` flat token caddy (`1.2 mm` floor, `y = ±18 mm` wells, `0.0°` overhang) |
| [`lid.stl`](lid.stl) | Upside down (`Z = 0`) | `134.5 × 74.7 × 43.0` | `~54.6 g` | Symmetric full-cover lid (`1.8 mm` plate, `1.6 mm` walls, bottom thumb cutouts, `0.6 mm` "Hanabi" + firework recess) |
| [`lid_text.stl`](lid_text.stl) | With `lid.stl` | `115.0 × 53.8 × 0.6` | `~0.7 g` | "Hanabi" + firework inlay for the 2nd filament — load with `lid.stl` as one multi-part object (omit for single-colour deboss) |
| [`box_caddy_lid.stl`](box_caddy_lid.stl) | Single plate | `208.9 × 157.4 × 45.4` | `~158.9 g` | All 4 parts arranged together on one build plate |
| [`box_caddy_lid_text.stl`](box_caddy_lid_text.stl) | With `box_caddy_lid.stl` | `115.0 × 53.8 × 0.6` | `~0.7 g` | "Hanabi" + firework inlay positioned for the full plate |

**Two-colour lid (Bambu Studio):** select `lid.stl` and `lid_text.stl` (or `box_caddy_lid.stl` and `box_caddy_lid_text.stl`) and import them together; answer **Yes** to *load as a single object with multiple parts*, then set the text part to your second filament. The text sits in the first 3 layers, so the colour change costs very little purge.

**Recommended print settings:** PLA, `0.4 mm` nozzle, `0.2 mm` layer height, **no supports**, **no brim needed** (all bases print 100% flat), standard elephant's-foot compensation.

## Regenerating / Customizing STLs

All geometry is parametrically generated and automatically verified (watertightness, zero overlap across all parts & contents, `180°` lid symmetry, and `<= 45.5°` max overhang) by [`box.py`](box.py) using [`manifold3d`](https://github.com/elalish/manifold):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # pinned: box.py fails on manifold3d 4.x
.venv/bin/python box.py
```

## Documentation

- [BOX_DESIGN.md](BOX_DESIGN.md) — full dimensional spec, clearances, snap detents, and print notes.
- [DESIGN_RENDERS.md](DESIGN_RENDERS.md) — complete gallery of annotated 2D cross-sections and 3D renders.
- [card_holder/design.md](card_holder/design.md) — disassembled card holder design notes.
