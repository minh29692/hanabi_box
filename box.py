"""Parametric CAD generator for the 4-part full-cover telescoping Hanabi box.

Closed outer dimensions: 134.5 x 74.7 x 47.5 mm (all 4 parts 100% support-free, single-plate 209 x 157 mm).
Holds:
  - Bottom left:  4 disassembled card holders (100 x 33 x 6 mm each, stacked 2x2 = 100 x 66 x 12 mm)
  - Top left:     removable flat-base card caddy (92.5 mm deck tray + 4.6 mm flush bumpers = 97.1 x 66.4 x 30.8 mm)
                  holding 1 poker deck (88.9 x 62.5 x 29.0 mm, R3); doubles as a tabletop draw-pile tray
  - Bottom right: 20x 12 mm d6 dice (2 x 5 x 2 = 24.0 x 60.0 x 24.0 mm in snug 24.8 mm pocket, 1.2 mm floor)
                  with anti-fallout finger cutouts on front, back, and twin y = ±18 mm right end
  - Top right:    minimal-height flat-base token caddy (28.8 x 66.4 x 19.4 mm, 1.2 mm floor) holding 11 round
                  tokens (Ø25 x 3 mm) in two identical flat circular wells (6 + 5 tokens, 18 mm tall)

Closure:
  - 100% symmetric full-cover telescoping lid (closes either way round!) covering ALL side finger
    cutouts down to the Z = 2.5 mm plinth, with 4 symmetric snap detents and 14 x 6.5 mm
    bottom thumb cutouts over solid inner box walls.

Usage:
    .venv/bin/python box.py [output_dir]
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

# ---------------------------------------------------------------------------
# Design parameters (all in mm)
# ---------------------------------------------------------------------------

# Lower tier: 4 card holders (100 x 66 x 12) + divider + 20x 12 mm d6 dice (2 x 5 x 2 = 24 x 60 x 24)
HOLDER_LEN = 100.8          # 100.0 + 0.8 clearance (compact lower floor!)
LOWER_DIVIDER = 1.2         # separates holders from 2-high dice pocket (Z = 2.0 .. 26.4)
DICE_POCKET_LEN = 24.8      # 24.0 (2 rows) + 0.8 X clearance (snug! token caddy overhangs 3.1 mm over divider)
INNER_WIDTH = 67.0          # 66.0 holders (+0.5/side); 66.4 card caddy -> 63.8 inside for 62.5 deck!
POCKET_CORNER_R = 1.5

FLOOR = 2.0                 # rigid 2.0 mm floor under wide 100.8 mm card-holder bay (zero flex!)
DICE_FLOOR = 1.2            # 1.2 mm floor under compact 24.8 mm dice pocket (boxed in by 2.5 mm plinth!)
DICE_STACK_H = 24.0         # 2 stacked 12 mm d6 dice
DICE_CLEAR_Z = 0.4          # clearance under minimal token caddy
DICE_TOP_Z = DICE_FLOOR + DICE_STACK_H + DICE_CLEAR_Z            # 25.6 (-0.8 mm lower!)

# Full-depth 3.1 mm front & back lower side ledges in the 20-dice pocket (Z = 1.2 .. 25.6 mm):
# narrows dice pocket Y from 67.0 -> 60.8 mm (0.8 mm play for 5x 12 mm dice -> zero rattle!)
# and gives the flat token caddy rock-solid full-edge front & back support!
DICE_LEDGE_Y = 3.1          # 67.0 - 2 * 3.1 = 60.8 mm exact inner Y width for 60.0 mm 5-die row!
DICE_POCKET_CORNER_R = 1.2  # clears even sharp 90° cubes by 0.20 mm radially!

# Removable flat-base card caddy (sits directly on 12 mm holders at Z = 14.0 .. 44.8 mm)
CARD_CADDY_CLEARANCE = 0.30
CARD_CADDY_FLOOR = 1.6      # flat solid Layer-1 base (8 layers @ 0.2 mm -> 2.4x stiffer than 1.2 mm)
CARD_CADDY_SIDE_WALL = 1.3  # sturdy 3-perimeter side walls -> 63.8 mm inside (0.65 mm/side for 62.5 deck)
CARD_CADDY_END_WALL = 1.5   # left and right deck walls
CARD_BAY_LEN = 89.5         # snug fit for 88.9 mm poker deck (+0.30 mm/end)
CARD_CADDY_MAIN_LEN = CARD_BAY_LEN + 2.0 * CARD_CADDY_END_WALL   # 92.50 (zero dead bay!)
CARD_CADDY_BUMPER_X = 4.6   # flush corner bumpers kissing token caddy at 0.30 mm clearance (zero rattle!)
CARD_CADDY_LEN = CARD_CADDY_MAIN_LEN + CARD_CADDY_BUMPER_X       # 97.10
CARD_CADDY_WIDTH = INNER_WIDTH - 2.0 * CARD_CADDY_CLEARANCE      # 66.40
CARD_CADDY_HEIGHT = 30.8    # 1.6 floor + 29.2 walls (Z_box = 14.0 .. 44.8 -> 0.9 mm under lid ceiling)
CARD_CADDY_OUTER_R = 1.2
CARD_BAY_CORNER_R = 3.0     # matches poker card R3 corners
CARD_CADDY_RIGHT_SLOT_W = 50.0  # y = +/-25.0 mm: flush w/ corner bumpers AND clears both token -X U-slots!
CARD_CADDY_BUMPER_Y = CARD_CADDY_WIDTH / 2.0 - CARD_CADDY_RIGHT_SLOT_W / 2.0  # 8.20 (flush w/ 50 mm slot!)
CARD_CADDY_FLOOR_NOTCH_D = 5.0  # front/back floor through-notch depth inside deck bay (leaves 53.8 mm spine)

# Minimal-height flat-base token caddy (two flat circular stacks: 6 + 5 tokens, 18.0 mm tall)
CADDY_CLEARANCE = 0.30
CADDY_FLOOR = 1.2           # flat solid Layer-1 floor (6 layers @ 0.2 mm)
CADDY_WELL_D = 25.8         # Ø25.0 mm tokens + 0.8 mm diametral clearance
CADDY_WELL_R = CADDY_WELL_D / 2.0                                # 12.9
CADDY_WELL_DEPTH = 18.2     # 6 x 3.0 mm tokens (18.0 mm) + 0.2 mm lip
CADDY_HEIGHT = CADDY_FLOOR + CADDY_WELL_DEPTH                    # 19.4 (Z_box = 25.6 .. 45.0)
CADDY_WELL_CY = 18.0        # aligns EXACTLY with die seams at y = +/-18 mm (Die 1|2 and Die 4|5)!
CADDY_SLOT_W = 14.0         # 14.0 mm wide finger U-slots on BOTH -X and +X sides of each well
CADDY_SLOT_Z = CADDY_FLOOR  # flush with well floor (exposes full 3.0 mm edge of bottom token!)
CADDY_FLOOR_NOTCH_D = 6.0   # -X/+X floor through-notch depth from outer wall (4.5 mm inside well, 16.8 mm bridge)
CADDY_OUTER_R = 1.2
TOKEN_CADDY_LEN = 28.8      # 1.5 wall + 25.8 well + 1.5 wall (overhangs 3.1 mm left of lower divider!)

# Box outer shell, plinth & 100% symmetric full-cover telescoping lid
BOX_WALL = 2.0              # uniform 2.0 mm inner box walls (Z = 0 .. BOX_HEIGHT)
LID_CLEARANCE = 0.25        # per-side sliding clearance between inner box and big telescoping lid
LID_WALL = 1.6              # sturdy 4-perimeter outer lid wall
LID_STEP = LID_CLEARANCE + LID_WALL                              # 1.85 mm plinth step all around
PLINTH_H = 2.5              # bottom plinth height (lid seats flush at Z = 2.5 mm)
# Previous 4.5 mm plinth variant (commit 8562144): PLINTH_H=4.5, CUTOUT_BOT_Z=5.0, SNAP_Z_BOT=8.5, LID_NOTCH_W=14.0, LID_NOTCH_H=4.5
BOTTOM_CHAMFER = 0.5

BOX_HEIGHT = 45.4           # inner box rim (0.4 mm above token caddy, 0.6 mm above card caddy)
LID_TOP_GAP = 0.30          # gap between box rim and lid ceiling so lid bottoms cleanly on plinth
LID_CEIL_Z = BOX_HEIGHT + LID_TOP_GAP                            # 45.7 (1.5 mm over deck, 0.9 mm over tokens!)
LID_PLATE = 1.8             # rigid 1.8 mm flat symmetric lid top plate (2.1x stiffer than 1.4 mm!)
LID_TOP_CHAMFER = 0.6
LID_ROOT_FILLET = 0.5
CLOSED_HEIGHT = LID_CEIL_Z + LID_PLATE                           # 47.5

# Derived symmetric footprints (closes either way round!)
INNER_LEN = HOLDER_LEN + LOWER_DIVIDER + DICE_POCKET_LEN         # 127.6
BOX_BODY_LEN = INNER_LEN + 2.0 * BOX_WALL                        # 131.6
BOX_BODY_WIDTH = INNER_WIDTH + 2.0 * BOX_WALL                    # 71.0
OUTER_LEN = BOX_BODY_LEN + 2.0 * LID_STEP                        # 135.3
OUTER_WIDTH = BOX_BODY_WIDTH + 2.0 * LID_STEP                    # 74.7

OUTER_CORNER_R = 4.0        # clean uniform symmetric corners all around!
BODY_CORNER_R = OUTER_CORNER_R - LID_STEP                        # 2.15
LID_INNER_R = OUTER_CORNER_R - LID_WALL                          # 2.40 (concentric 0.25 mm gap!)

# Derived caddy placement in box X coordinates
CARD_CADDY_X0 = -INNER_LEN / 2.0 + CARD_CADDY_CLEARANCE          # -63.50
CARD_CADDY_CX = CARD_CADDY_X0 + CARD_CADDY_LEN / 2.0             # -15.30
DECK_CENTER_X = CARD_CADDY_X0 + CARD_CADDY_END_WALL + CARD_BAY_LEN / 2.0  # -17.25

TOKEN_CADDY_X1 = (INNER_LEN / 2.0) - CADDY_CLEARANCE             # +63.10
TOKEN_CADDY_X0 = TOKEN_CADDY_X1 - TOKEN_CADDY_LEN                # +34.30 (0.30 mm right of card caddy +34.00!)
TOKEN_CADDY_WIDTH = INNER_WIDTH - 2.0 * CADDY_CLEARANCE          # 66.40
TOKEN_CADDY_CX = TOKEN_CADDY_X0 + TOKEN_CADDY_LEN / 2.0          # +48.70
DICE_POCKET_CX = (-INNER_LEN / 2.0 + HOLDER_LEN + LOWER_DIVIDER) + DICE_POCKET_LEN / 2.0  # +51.00

# Finger U-cutouts on inner box walls (ALL 100% covered by the big telescoping lid!)
CUTOUT_BOT_Z = PLINTH_H     # front CUTOUT_BOT_Z = 3.0          # front & back cutouts: 0.5 mm above plinth (1.0 mm above card floor) back cutouts: flush with 2.5 mm plinth (0.5 mm above card floor, zero step)
DICE_END_CUTOUT_BOT_Z = 7.0   # twin right cutouts start at Z=7 mm (deeper finger reach; was 10.0, tuned on test_box)
CUTOUT_BOT_R = 4.0
CUTOUT_TOP_R = 2.0
CARD_CUTOUT_W = 22.0        # front & back card/holder cutouts (-28.85 .. -6.85)
CARD_CUTOUT_SHIFT_X = -1.0  # shifted 1.0 mm left of deck center -> +0.65 mm dust seal against x=0 thumb notch
CARD_CUTOUT_CX = DECK_CENTER_X + CARD_CUTOUT_SHIFT_X        # -17.85
# Card caddy front & back cutouts: centered on the box card cutout (not the deck) and 1.0 mm wider per side,
# so the caddy's +/-0.30 mm play never lets its wall show inside the box opening.
CARD_CADDY_SIDE_CUT_W = CARD_CUTOUT_W + 2.0                       # 24.0
DICE_SIDE_CUTOUT_W = 12.5   # front & back dice/caddy cutouts (15.5 mm mouth; was 11.0, widened after test_box print -
                            # wider than a die, so a lone loose die can slip out when the open box is tilted)
DICE_END_CUTOUT_W = 11.0    # twin right-end cutouts at y = +/-18.0 mm (11 mm anti-fallout over dice)
# Above the dice (Z >= DICE_TOP_Z = 25.6 mm, 0.4 mm above the Z = 25.2 top dice layer), the twin right-end
# cutouts flare smoothly via a C1-tangent double-arc S-curve (R = 2.56 mm, 45° max slope, 0° overhang,
# zero sharp corners) from 11.0 -> 14.0 mm over Z = 25.6..29.22 mm, clearing 100% of the token caddy's
# 14.0 mm U-slot (R3 bottom Z = 28.4..31.4 mm) and starting the full 14.0 mm zone 2.2 mm lower than before.
DICE_END_TOKEN_CUT_W = CADDY_SLOT_W                               # 14.0
DICE_END_TRANS_Z = DICE_TOP_Z                                     # 25.6 (strictly above Z = 25.2 dice top)
DICE_END_TRANS_DEG = 45.0                                         # C1 S-curve R = 2.56 mm, ends at Z = 29.22
DICE_CUTOUT_BOT_R = 3.0
DICE_CUTOUT_TOP_R = 1.5

# 4x symmetric snap detents (x = +/-36.0 mm -> clear of ALL cutouts & lid closes 180° either way!)
SNAP_X_OFFSET = 36.0        # spans +/-31.0 .. +/-41.0 (2.15 mm clear of card cut, 3.75 mm clear of dice cut)
SNAP_LEN = 10.0
SNAP_PROUD = 0.50           # 0.25 mm net interference across 0.25 mm sliding gap
SNAP_HEIGHT = 2.10          # 0.50 mm 45° lower flank + 1.10 mm flat + 0.50 mm 45° upper flank
SNAP_Z_BOT = 6.5            # 4.0 mm above lid skirt mouth -> 3.0 mm drag, crisp final click
RECESS_LEN = SNAP_LEN + 0.60
RECESS_DEPTH = 0.35         # leaves 1.25 mm (3+ perimeters) solid lid wall behind recess (0.10 mm seated radial clear)
RECESS_CLEAR_Z = 0.25

# Shallow bottom thumb cutouts on front & back lid edges (centered at x = 0 over solid box wall!)
LID_NOTCH_W = 12.0          # strictly over solid inner box wall (+0.65 mm dust-seal overlap everywhere!)
LID_NOTCH_H = 6.5           # exposes 9.0 mm total thumb grip (2.5 mm plinth + 6.5 mm notch)
LID_NOTCH_BOT_R = 3.5       # concave floor in print orientation -> 0.0° overhang!
LID_NOTCH_TOP_R = 1.5

# Flush 2-colour "Hanabi" + firework inlay on the lid top (printed face-down on the bed -> crisp first layers).
# lid.stl gets the recess (prints as a single-colour debossed engraving if used alone); lid_text.stl is the
# matching inlay body to assign a 2nd filament in Bambu Studio (load both as one multi-part object).
# All strokes, rays and dots are >= 1.4 mm wide with >= 1.2 mm gaps for clean 0.4 mm nozzle printing.
LID_TEXT = "Hanabi"
LID_TEXT_FONT = Path(__file__).resolve().parent / "fonts" / "Kalam-Bold.ttf"     # SIL OFL 1.1, see fonts/OFL.txt
LID_TEXT_WIDTH = 74.0       # brush wordmark width in the lower-left of the 133.3 x 73.5 mm flat lid top
LID_TEXT_CX = -19.5         # text centre X (closed-box view)
LID_TEXT_CY = -14.5         # text centre Y (+Y = back wall)
LID_TEXT_DEPTH = 0.6        # 3 layers @ 0.2 mm (leaves 1.2 mm of the 1.8 mm lid plate behind the inlay)
LID_FW_CX, LID_FW_CY = 41.0, 12.0   # single 8-ray + 8-dot firework burst in the upper right (Ø35 mm)

# Combined plate layout
PLATE_GAP = 8.0

# Tessellation resolution
ARC_SEGMENTS = 16
CIRCLE_SEGMENTS = 64
FILLET_STEPS = 10


# ---------------------------------------------------------------------------
# Mesh & primitive builders
# ---------------------------------------------------------------------------

def rounded_rect_ring(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    radius: float,
    n_arc: int = ARC_SEGMENTS,
) -> np.ndarray:
    r = max(0.0, min(radius, (x1 - x0) / 2.0 - 1e-6, (y1 - y0) / 2.0 - 1e-6))
    corners = [
        (x1 - r, y1 - r, 0.0, math.pi / 2.0),
        (x0 + r, y1 - r, math.pi / 2.0, math.pi),
        (x0 + r, y0 + r, math.pi, 3.0 * math.pi / 2.0),
        (x1 - r, y0 + r, 3.0 * math.pi / 2.0, 2.0 * math.pi),
    ]
    pts = []
    for cx, cy, a0, a1 in corners:
        for a in np.linspace(a0, a1, n_arc + 1):
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.asarray(pts, dtype=np.float64)


def loft_rings(rings_with_z: list[tuple[float, np.ndarray]]) -> m3d.Manifold:
    n_rings = len(rings_with_z)
    assert n_rings >= 2
    n_pts = len(rings_with_z[0][1])

    verts: list[tuple[float, float, float]] = []
    for z, ring in rings_with_z:
        assert len(ring) == n_pts
        for x, y in ring:
            verts.append((float(x), float(y), float(z)))

    z_bot, r_bot = rings_with_z[0]
    c_bot = r_bot.mean(axis=0)
    idx_bot_center = len(verts)
    verts.append((float(c_bot[0]), float(c_bot[1]), float(z_bot)))

    z_top, r_top = rings_with_z[-1]
    c_top = r_top.mean(axis=0)
    idx_top_center = len(verts)
    verts.append((float(c_top[0]), float(c_top[1]), float(z_top)))

    tris: list[tuple[int, int, int]] = []
    for r_i in range(n_rings - 1):
        base_a = r_i * n_pts
        base_b = (r_i + 1) * n_pts
        for i in range(n_pts):
            j = (i + 1) % n_pts
            tris.append((base_a + i, base_a + j, base_b + j))
            tris.append((base_a + i, base_b + j, base_b + i))

    for i in range(n_pts):
        j = (i + 1) % n_pts
        tris.append((idx_bot_center, j, i))

    top_base = (n_rings - 1) * n_pts
    for i in range(n_pts):
        j = (i + 1) % n_pts
        tris.append((idx_top_center, top_base + i, top_base + j))

    mesh = m3d.Mesh(
        vert_properties=np.asarray(verts, dtype=np.float32),
        tri_verts=np.asarray(tris, dtype=np.uint32),
    )
    solid = m3d.Manifold(mesh)
    assert solid.status() == m3d.Error.NoError, f"loft_rings error: {solid.status()}"
    return solid


def extrude_xz(poly_xz: list[tuple[float, float]], y0: float, y1: float) -> m3d.Manifold:
    """Extrude a 2D (x, z) polygon along Y from y0 to y1."""
    cs = m3d.CrossSection([poly_xz])
    solid = m3d.Manifold.extrude(cs, y1 - y0)
    return solid.rotate([90.0, 0.0, 0.0]).translate([0.0, y1, 0.0])


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> m3d.Manifold:
    """Extrude a 2D (y, z) polygon along X from x0 to x1."""
    cs = m3d.CrossSection([poly_yz])
    solid = m3d.Manifold.extrude(cs, x1 - x0)
    return solid.rotate([90.0, 0.0, 90.0]).translate([x0, 0.0, 0.0])


def arc_points(
    cx: float,
    cy: float,
    r: float,
    a0: float,
    a1: float,
    n: int = ARC_SEGMENTS,
) -> list[tuple[float, float]]:
    return [
        (cx + r * math.cos(a), cy + r * math.sin(a))
        for a in np.linspace(a0, a1, n + 1)
    ]


def u_notch_poly(
    cx: float,
    width: float,
    z_bot: float,
    z_top: float,
    r_bot: float,
    r_top: float,
    z_overshoot: float = 1.5,
) -> list[tuple[float, float]]:
    nh = width / 2.0
    return (
        arc_points(cx + nh - r_bot, z_bot + r_bot, r_bot, -math.pi / 2.0, 0.0)
        + arc_points(cx + nh + r_top, z_top - r_top, r_top, math.pi, math.pi / 2.0)
        + [(cx + nh + r_top, z_top + z_overshoot), (cx - (nh + r_top), z_top + z_overshoot)]
        + arc_points(cx - (nh + r_top), z_top - r_top, r_top, math.pi / 2.0, 0.0)
        + arc_points(cx - (nh - r_bot), z_bot + r_bot, r_bot, math.pi, 1.5 * math.pi)
    )


def stepped_u_notch_poly(
    cx: float,
    w_bot: float,
    w_top: float,
    z_bot: float,
    z_trans: float,
    z_top: float,
    r_bot: float,
    r_top: float,
    max_slope_deg: float = 45.0,
    z_overshoot: float = 1.5,
) -> list[tuple[float, float]]:
    """Smooth C1-tangent U-notch flaring outward from w_bot to w_top via a symmetric double-arc S-curve."""
    hb = w_bot / 2.0
    ht = w_top / 2.0
    dy = ht - hb
    assert dy > 0.0
    th = math.radians(max_slope_deg)
    r_s = dy / (2.0 * (1.0 - math.cos(th)))
    z_end = z_trans + 2.0 * r_s * math.sin(th)
    assert z_trans >= z_bot + r_bot, "S-curve transition overlaps bottom fillet"
    assert z_end <= z_top - r_top, "S-curve transition overlaps top fillet"
    return (
        arc_points(cx + hb - r_bot, z_bot + r_bot, r_bot, -math.pi / 2.0, 0.0)
        + arc_points(cx + hb + r_s, z_trans, r_s, math.pi, math.pi - th)
        + arc_points(cx + ht - r_s, z_end, r_s, -th, 0.0)
        + arc_points(cx + ht + r_top, z_top - r_top, r_top, math.pi, math.pi / 2.0)
        + [(cx + ht + r_top, z_top + z_overshoot), (cx - (ht + r_top), z_top + z_overshoot)]
        + arc_points(cx - (ht + r_top), z_top - r_top, r_top, math.pi / 2.0, 0.0)
        + arc_points(cx - (ht - r_s), z_end, r_s, math.pi, math.pi + th)
        + arc_points(cx - (hb + r_s), z_trans, r_s, th, 0.0)
        + arc_points(cx - (hb - r_bot), z_bot + r_bot, r_bot, math.pi, 1.5 * math.pi)
    )


# ---------------------------------------------------------------------------
# 1. Inner Box (upright, Z = 0 on bed, flush 2.5 mm plinth step)
# ---------------------------------------------------------------------------

def build_box() -> m3d.Manifold:
    ohx = OUTER_LEN / 2.0           # 69.65
    ohy = OUTER_WIDTH / 2.0         # 37.35
    bhx = BOX_BODY_LEN / 2.0        # 67.80
    bhy = BOX_BODY_WIDTH / 2.0      # 35.50
    ix0 = -INNER_LEN / 2.0          # -65.80
    ix1 = +INNER_LEN / 2.0          # +65.80
    iy0 = -INNER_WIDTH / 2.0        # -33.50
    iy1 = +INNER_WIDTH / 2.0        # +33.50

    # 1. Bottom plinth (Z = 0 .. 2.5 mm) matching closed lid footprint flush + 0.5 mm bed chamfer
    plinth = loft_rings([
        (0.0, rounded_rect_ring(
            -ohx + BOTTOM_CHAMFER, ohx - BOTTOM_CHAMFER,
            -ohy + BOTTOM_CHAMFER, ohy - BOTTOM_CHAMFER,
            OUTER_CORNER_R - BOTTOM_CHAMFER,
        )),
        (BOTTOM_CHAMFER, rounded_rect_ring(-ohx, ohx, -ohy, ohy, OUTER_CORNER_R)),
        (PLINTH_H, rounded_rect_ring(-ohx, ohx, -ohy, ohy, OUTER_CORNER_R)),
    ])

    # 2. Inner box body (Z = 4.0 .. 47.0 mm) with 0.6 mm top outer lead-in chamfer for lid
    top_ch = 0.6
    body = loft_rings([
        (PLINTH_H - 0.5, rounded_rect_ring(-bhx, bhx, -bhy, bhy, BODY_CORNER_R)),
        (BOX_HEIGHT - top_ch, rounded_rect_ring(-bhx, bhx, -bhy, bhy, BODY_CORNER_R)),
        (BOX_HEIGHT, rounded_rect_ring(
            -bhx + top_ch, bhx - top_ch,
            -bhy + top_ch, bhy - top_ch,
            BODY_CORNER_R - top_ch,
        )),
    ])
    box = plinth + body

    # 3. Cut lower-left card-holder pocket (100.8 x 67.0 mm, Z = 2.0 .. 25.6 mm, R1.5 corners)
    hp_x1 = ix0 + HOLDER_LEN        # +37.40
    lower_left_cavity = loft_rings([
        (FLOOR, rounded_rect_ring(ix0, hp_x1, iy0, iy1, POCKET_CORNER_R)),
        (DICE_TOP_Z + 0.2, rounded_rect_ring(ix0, hp_x1, iy0, iy1, POCKET_CORNER_R)),
    ])

    # 4. Cut lower-right 20-dice pocket (snug 24.8 x 60.8 mm, Z = 1.2 .. 25.6 mm, R1.2 corners)
    dp_x0 = hp_x1 + LOWER_DIVIDER   # +38.60
    dp_x1 = ix1                     # +63.40
    assert abs((dp_x1 - dp_x0) - DICE_POCKET_LEN) < 1e-9

    dy0 = iy0 + DICE_LEDGE_Y        # -30.40 (60.80 mm clear for 60.0 mm 5-die row -> 0.8 mm play!)
    dy1 = iy1 - DICE_LEDGE_Y        # +30.40
    lower_dice_cavity = loft_rings([
        (DICE_FLOOR, rounded_rect_ring(dp_x0, dp_x1, dy0, dy1, DICE_POCKET_CORNER_R)),
        (DICE_TOP_Z + 0.2, rounded_rect_ring(dp_x0, dp_x1, dy0, dy1, DICE_POCKET_CORNER_R)),
    ])

    # 5. Cut ONE unified full-length upper cavity (126.8 x 67.0 mm, Z = 25.6 .. 45.4 mm, R1.5 corners)
    #    Leaves 100% mirror-smooth continuous upper inner walls with zero grooves or corner artifacts!
    upper_cavity = loft_rings([
        (DICE_TOP_Z, rounded_rect_ring(ix0, ix1, iy0, iy1, POCKET_CORNER_R)),
        (BOX_HEIGHT + 1.0, rounded_rect_ring(ix0, ix1, iy0, iy1, POCKET_CORNER_R)),
    ])
    box = box - lower_left_cavity - lower_dice_cavity - upper_cavity

    # 6. Cut ergonomic finger U-notches (ALL 100% covered when the big telescoping lid is closed!):
    #    - Front & back card/holder cutouts (22.0 mm wide at x = -17.85, shifted 1 mm left for dust seal)
    #    - Front & back dice/caddy cutouts (12.5 mm wide, slicing through 3.1 mm ledges)
    #    - Twin right short-end cutouts at y = +/-18.0 mm (from Z = 7.0 mm): 11.0 mm anti-fallout over dice
    #      (Z = 7.0..25.6 mm) flaring smoothly via a C1 45° S-curve (Z = 25.6..29.2 mm, 0° overhang) to full
    #      14.0 mm over the token caddy, straddling Die 1|2 and Die 4|5 seams (54% retained)!
    card_cut_poly = u_notch_poly(CARD_CUTOUT_CX, CARD_CUTOUT_W, CUTOUT_BOT_Z, BOX_HEIGHT, CUTOUT_BOT_R, CUTOUT_TOP_R)
    dice_side_poly = u_notch_poly(DICE_POCKET_CX, DICE_SIDE_CUTOUT_W, CUTOUT_BOT_Z, BOX_HEIGHT, DICE_CUTOUT_BOT_R, DICE_CUTOUT_TOP_R)
    dice_end_pos_poly = stepped_u_notch_poly(
        +CADDY_WELL_CY, DICE_END_CUTOUT_W, DICE_END_TOKEN_CUT_W,
        DICE_END_CUTOUT_BOT_Z, DICE_END_TRANS_Z, BOX_HEIGHT,
        DICE_CUTOUT_BOT_R, DICE_CUTOUT_TOP_R, DICE_END_TRANS_DEG,
    )
    dice_end_neg_poly = stepped_u_notch_poly(
        -CADDY_WELL_CY, DICE_END_CUTOUT_W, DICE_END_TOKEN_CUT_W,
        DICE_END_CUTOUT_BOT_Z, DICE_END_TRANS_Z, BOX_HEIGHT,
        DICE_CUTOUT_BOT_R, DICE_CUTOUT_TOP_R, DICE_END_TRANS_DEG,
    )

    cutouts = [
        extrude_xz(card_cut_poly, iy1 - 0.5, bhy + 1.0),
        extrude_xz(card_cut_poly, -bhy - 1.0, iy0 + 0.5),
        extrude_xz(dice_side_poly, dy1 - 0.5, bhy + 1.0),
        extrude_xz(dice_side_poly, -bhy - 1.0, dy0 + 0.5),
        extrude_yz(dice_end_pos_poly, ix1 - 0.5, bhx + 1.0),
        extrude_yz(dice_end_neg_poly, ix1 - 0.5, bhx + 1.0),
    ]
    box = box - m3d.Manifold.batch_boolean(cutouts, m3d.OpType.Add)

    # 9. Add 4x symmetric 45° snap detent bumps on front & back walls (x = +/-36.0 mm, Z = 6.5..8.6)
    bz0 = SNAP_Z_BOT
    bz3 = SNAP_Z_BOT + SNAP_HEIGHT
    flank = SNAP_PROUD
    bz1 = bz0 + flank
    bz2 = bz3 - flank
    bump_pos_y = [
        (bhy - 0.4, bz0),
        (bhy, bz0),
        (bhy + SNAP_PROUD, bz1),
        (bhy + SNAP_PROUD, bz2),
        (bhy, bz3),
        (bhy - 0.4, bz3),
    ]
    bump_neg_y = [(-y, z) for (y, z) in reversed(bump_pos_y)]

    bumps = []
    for sx in (-SNAP_X_OFFSET, +SNAP_X_OFFSET):
        bumps.append(extrude_yz(bump_pos_y, sx - SNAP_LEN / 2.0, sx + SNAP_LEN / 2.0))
        bumps.append(extrude_yz(bump_neg_y, sx - SNAP_LEN / 2.0, sx + SNAP_LEN / 2.0))
    box = m3d.Manifold.batch_boolean([box, *bumps], m3d.OpType.Add)

    return box


# ---------------------------------------------------------------------------
# 2. Removable Flat-Base Card Caddy (100.4 x 66.4 x 31.8 mm, 0.0° overhang)
# ---------------------------------------------------------------------------

def build_card_caddy() -> m3d.Manifold:
    """Build the compact flat-base card caddy (92.5 mm deck tray + 3.9 mm corner bumper ears)."""
    chx = CARD_CADDY_LEN / 2.0      # 48.20 (spans -48.20 .. +48.20)
    chy = CARD_CADDY_WIDTH / 2.0    # 33.20
    iy0 = -chy + CARD_CADDY_SIDE_WALL  # -31.90 (63.80 mm inside for 62.5 mm deck!)
    iy1 = +chy - CARD_CADDY_SIDE_WALL  # +31.90
    main_x1 = -chx + CARD_CADDY_MAIN_LEN  # +44.30 (leaves 3.9 mm corner bumper ears to +48.20!)

    # 1. Outer block (100% flat Layer-1 baseplate on bed)
    caddy = loft_rings([
        (0.0, rounded_rect_ring(-chx, chx, -chy, chy, CARD_CADDY_OUTER_R)),
        (CARD_CADDY_HEIGHT, rounded_rect_ring(-chx, chx, -chy, chy, CARD_CADDY_OUTER_R)),
    ])

    # 2. Cut snug 89.5 x 63.8 mm poker deck pocket (R3.0 corners, floor at Z = 1.4 mm)
    dx0 = -chx + CARD_CADDY_END_WALL           # -46.70
    dx1 = dx0 + CARD_BAY_LEN                   # +42.80
    deck_pocket = loft_rings([
        (CARD_CADDY_FLOOR, rounded_rect_ring(dx0, dx1, iy0, iy1, CARD_BAY_CORNER_R)),
        (CARD_CADDY_HEIGHT + 1.0, rounded_rect_ring(dx0, dx1, iy0, iy1, CARD_BAY_CORNER_R)),
    ])

    # 3. Cut open 50.0 mm valley between the two 3.1 x 8.2 mm right corner bumpers (flush at y = +/-25.0!)
    #    Use sharp 0.0 corner radius on the cutout so it meets the 50.0 mm right U-slot with zero step!
    valley_hy = CARD_CADDY_RIGHT_SLOT_W / 2.0  # 25.00 exact!
    bumper_cut = m3d.Manifold.cube([CARD_CADDY_BUMPER_X + 2.0, 2.0 * valley_hy, CARD_CADDY_HEIGHT + 2.0]).translate(
        [main_x1, -valley_hy, -0.5]
    )

    # 4. 24.0 mm front & back cutouts centered on the box's 22.0 mm card cutout (1.0 mm wider per side,
    #    so the box wall frames the opening even with the caddy's +/-0.30 mm play), opening straight into
    #    5.0 mm-deep rounded through-notches in the 1.6 mm floor so the bottom card is easy to lift
    side_cut_cx_local = CARD_CUTOUT_CX - CARD_CADDY_CX
    sc_hw = CARD_CADDY_SIDE_CUT_W / 2.0
    side_cut_poly = u_notch_poly(
        cx=side_cut_cx_local,
        width=CARD_CADDY_SIDE_CUT_W,
        z_bot=-2.0,
        z_top=CARD_CADDY_HEIGHT,
        r_bot=1.0,
        r_top=2.0,
    )
    side_cuts = [
        extrude_xz(side_cut_poly, iy1 - 0.5, chy + 1.0),
        extrude_xz(side_cut_poly, -chy - 1.0, iy0 + 0.5),
    ]
    floor_notches = [
        loft_rings([
            (-0.5, rounded_rect_ring(side_cut_cx_local - sc_hw, side_cut_cx_local + sc_hw, iy1 - CARD_CADDY_FLOOR_NOTCH_D, chy + 6.0, 4.0)),
            (CARD_CADDY_FLOOR + 0.5, rounded_rect_ring(side_cut_cx_local - sc_hw, side_cut_cx_local + sc_hw, iy1 - CARD_CADDY_FLOOR_NOTCH_D, chy + 6.0, 4.0)),
        ]),
        loft_rings([
            (-0.5, rounded_rect_ring(side_cut_cx_local - sc_hw, side_cut_cx_local + sc_hw, -chy - 6.0, iy0 + CARD_CADDY_FLOOR_NOTCH_D, 4.0)),
            (CARD_CADDY_FLOOR + 0.5, rounded_rect_ring(side_cut_cx_local - sc_hw, side_cut_cx_local + sc_hw, -chy - 6.0, iy0 + CARD_CADDY_FLOOR_NOTCH_D, 4.0)),
        ]),
    ]

    # Round the vertical 90° cutout wall ends (R0.6 on both outer & inner faces of the 1.3 mm wall)
    side_fillets = [
        _corner_fillet_cutter(side_cut_cx_local + sx * sc_hw, sy * chy, -sx, sy, 0.6, -0.5, CARD_CADDY_HEIGHT + 1.0)
        for sx in (-1.0, +1.0) for sy in (-1.0, +1.0)
    ]

    # 5. Wide 50.0 mm thumb-push U-slot cutting flush through right deck wall & bumper ears
    #    (y = +/-25.0 mm -> zero step, 100% aligns with both token caddy -X U-slots!)
    right_slot_poly = u_notch_poly(
        cx=0.0,
        width=CARD_CADDY_RIGHT_SLOT_W,
        z_bot=8.0,
        z_top=CARD_CADDY_HEIGHT,
        r_bot=4.0,
        r_top=1.5,
    )
    right_slot = extrude_yz(right_slot_poly, dx1 - 0.5, chx + 1.0)

    caddy = caddy - m3d.Manifold.batch_boolean([deck_pocket, bumper_cut, *side_cuts, *floor_notches, *side_fillets, right_slot], m3d.OpType.Add)
    return caddy


def _corner_fillet_cutter(cx: float, cy: float, sx: float, sy: float, r: float, z0: float, z1: float, n: int = 12) -> m3d.Manifold:
    """Vertical fillet cutter rounding a 90° corner at (cx, cy) whose solid extends in (-sx, -sy)."""
    ox, oy = cx - sx * r, cy - sy * r
    a0 = math.atan2(cy - oy, (cx - sx * r) - ox)
    a1 = math.atan2((cy - sy * r) - oy, cx - ox)
    # Shortest quarter-turn from a0 to a1
    da = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
    arc = [(ox + r * math.cos(a0 + da * k / n), oy + r * math.sin(a0 + da * k / n)) for k in range(n + 1)]
    poly = arc + [(cx + sx * 0.5, cy - sy * r), (cx + sx * 0.5, cy + sy * 0.5), (cx - sx * r, cy + sy * 0.5)]
    return m3d.CrossSection([poly], m3d.FillRule.NonZero).extrude(z1 - z0).translate([0.0, 0.0, z0])


# ---------------------------------------------------------------------------
# 3. Minimal-Height Flat-Base Token Caddy (28.8 x 66.4 x 20.0 mm, 0.0° overhang)
# ---------------------------------------------------------------------------

def build_token_caddy() -> m3d.Manifold:
    """Build the 28.8 x 66.4 x 20.0 mm flat-base twin-stack token caddy (6 + 5 flat tokens)."""
    chx = TOKEN_CADDY_LEN / 2.0      # 14.40
    chy = TOKEN_CADDY_WIDTH / 2.0    # 33.20

    caddy = loft_rings([
        (0.0, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
        (CADDY_HEIGHT, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
    ])

    wells = []
    for sy in (-1.0, +1.0):
        wells.append(
            m3d.Manifold.cylinder(
                height=CADDY_WELL_DEPTH + 1.0,
                radius_low=CADDY_WELL_R,
                circular_segments=CIRCLE_SEGMENTS,
            ).translate([0.0, sy * CADDY_WELL_CY, CADDY_FLOOR])
        )
    caddy = caddy - m3d.Manifold.batch_boolean(wells, m3d.OpType.Add)

    # 14.0 mm -X / +X finger U-slots drop straight through the outer walls into 6.0 mm-deep rounded
    # through-notches in the 1.2 mm well floor (4.5 mm inside each well, 16.8 mm solid center bridge).
    # Keep the floor corner arc tangent inside the circular well (x_arc <= sqrt(R^2 - shw^2) = 10.835 mm)
    # so there is zero step where the wall slot meets the floor notch.
    slots = []
    shw = CADDY_SLOT_W / 2.0
    x_floor = chx - CADDY_FLOOR_NOTCH_D            # 8.40
    x_well = math.sqrt(CADDY_WELL_R**2 - shw**2)   # 10.835 (where y = yc +/- 7 meets the circular well)
    r_floor = min(3.5, x_well - x_floor - 0.05)    # 2.385 -> tangent inside the well, zero step!
    for sy in (-1.0, +1.0):
        yc = sy * CADDY_WELL_CY
        slot_poly = u_notch_poly(
            cx=yc,
            width=CADDY_SLOT_W,
            z_bot=-2.0,
            z_top=CADDY_HEIGHT,
            r_bot=1.0,
            r_top=1.5,
        )
        wall_clip = m3d.Manifold.cube([TOKEN_CADDY_LEN + 4.0, 2.0 * (shw + 3.0), CADDY_HEIGHT + 4.0]).translate(
            [-chx - 2.0, yc - shw - 3.0, CADDY_FLOOR]
        )
        slots.append(extrude_yz(slot_poly, -chx - 1.0, +chx + 1.0) ^ wall_clip)
        slots.append(loft_rings([
            (-0.5, rounded_rect_ring(-chx - 5.0, -x_floor, yc - shw, yc + shw, r_floor)),
            (CADDY_FLOOR + 0.5, rounded_rect_ring(-chx - 5.0, -x_floor, yc - shw, yc + shw, r_floor)),
        ]))
        slots.append(loft_rings([
            (-0.5, rounded_rect_ring(+x_floor, chx + 5.0, yc - shw, yc + shw, r_floor)),
            (CADDY_FLOOR + 0.5, rounded_rect_ring(+x_floor, chx + 5.0, yc - shw, yc + shw, r_floor)),
        ]))
        # Round all 8 outer vertical edges where the 14 mm slots meet the -X/+X outer walls (R1.2)
        for sx in (-1.0, +1.0):
            for dy in (-1.0, +1.0):
                slots.append(_corner_fillet_cutter(sx * chx, yc + dy * shw, sx, -dy, CADDY_OUTER_R, -0.5, CADDY_HEIGHT + 1.0))

    # Hollow a clean 23.0 x 6.2 mm center finger-grip / weight-relief pocket in the 10.2 mm spine
    # (keeps >= 2.0 mm wall to both circular wells and 2.9 mm on X ends, 0.0° overhang!)
    center_relief = loft_rings([
        (CADDY_FLOOR, rounded_rect_ring(-11.5, +11.5, -3.1, +3.1, 2.0)),
        (CADDY_HEIGHT + 1.0, rounded_rect_ring(-11.5, +11.5, -3.1, +3.1, 2.0)),
    ])
    caddy = caddy - m3d.Manifold.batch_boolean([*slots, center_relief], m3d.OpType.Add)
    return caddy


# ---------------------------------------------------------------------------
# 4. 100% Symmetric Full-Cover Telescoping Lid (print orientation: upside-down)
# ---------------------------------------------------------------------------

def build_lid() -> m3d.Manifold:
    """Build the 100% symmetric full-cover telescoping lid (top face on bed at Z = 0)."""
    ohx = OUTER_LEN / 2.0             # 69.65
    ohy = OUTER_WIDTH / 2.0           # 37.35
    ihx = ohx - LID_WALL              # 68.05 (0.25 mm clear of 67.80 box body)
    ihy = ohy - LID_WALL              # 35.75 (0.25 mm clear of 35.50 box body)
    lid_h = CLOSED_HEIGHT - PLINTH_H  # 45.00 (seats flush on Z = 2.50 mm plinth!)

    # 1. Outer telescoping hood (uniform symmetric R4.0 corners, 0.6 mm top chamfer)
    outer = loft_rings([
        (0.0, rounded_rect_ring(
            -ohx + LID_TOP_CHAMFER, ohx - LID_TOP_CHAMFER,
            -ohy + LID_TOP_CHAMFER, ohy - LID_TOP_CHAMFER,
            OUTER_CORNER_R - LID_TOP_CHAMFER,
        )),
        (LID_TOP_CHAMFER, rounded_rect_ring(-ohx, ohx, -ohy, ohy, OUTER_CORNER_R)),
        (lid_h, rounded_rect_ring(-ohx, ohx, -ohy, ohy, OUTER_CORNER_R)),
    ])

    # 2. Inner cavity (flat symmetric ceiling, 0.5 mm root fillet, 0.4 mm mouth lead-in chamfer)
    cavity_rings: list[tuple[float, np.ndarray]] = []
    for k in range(FILLET_STEPS + 1):
        theta = (math.pi / 2.0) * (k / FILLET_STEPS)
        z = LID_PLATE + LID_ROOT_FILLET * (1.0 - math.cos(theta))
        inset = LID_ROOT_FILLET * (1.0 - math.sin(theta))
        cavity_rings.append((
            z,
            rounded_rect_ring(-ihx + inset, ihx - inset, -ihy + inset, ihy - inset, LID_INNER_R - inset),
        ))
    mouth_ch = 0.4
    cavity_rings.append((lid_h - mouth_ch, rounded_rect_ring(-ihx, ihx, -ihy, ihy, LID_INNER_R)))
    cavity_rings.append((
        lid_h + 0.5,
        rounded_rect_ring(-ihx - mouth_ch, ihx + mouth_ch, -ihy - mouth_ch, ihy + mouth_ch, LID_INNER_R + mouth_ch),
    ))
    lid = outer - loft_rings(cavity_rings)

    # 3. Cut 4x symmetric snap detent recesses inside front & back walls (x = +/-36.0 mm)
    rz_lo = CLOSED_HEIGHT - (SNAP_Z_BOT + SNAP_HEIGHT) - RECESS_CLEAR_Z   # 36.65
    rz_hi = CLOSED_HEIGHT - SNAP_Z_BOT + RECESS_CLEAR_Z                   # 39.25
    rf = RECESS_DEPTH
    rec_pos_y = [
        (ihy - 0.5, rz_lo - rf),
        (ihy, rz_lo - rf),
        (ihy + RECESS_DEPTH, rz_lo),
        (ihy + RECESS_DEPTH, rz_hi),
        (ihy, rz_hi + rf),
        (ihy - 0.5, rz_hi + rf),
    ]
    rec_neg_y = [(-y, z) for (y, z) in reversed(rec_pos_y)]

    recesses = []
    for sx in (-SNAP_X_OFFSET, +SNAP_X_OFFSET):
        recesses.append(extrude_yz(rec_pos_y, sx - RECESS_LEN / 2.0, sx + RECESS_LEN / 2.0))
        recesses.append(extrude_yz(rec_neg_y, sx - RECESS_LEN / 2.0, sx + RECESS_LEN / 2.0))

    # 4. Cut 12.0 x 6.5 mm bottom thumb cutouts on front & back edges (centered at x = 0,
    #    strictly over solid inner box wall -> 100% dust-sealed, 0.0° overhang in print!)
    lid_notch_poly = u_notch_poly(
        cx=0.0,
        width=LID_NOTCH_W,
        z_bot=lid_h - LID_NOTCH_H,
        z_top=lid_h,
        r_bot=LID_NOTCH_BOT_R,
        r_top=LID_NOTCH_TOP_R,
    )
    lid_notches = [
        extrude_xz(lid_notch_poly, ihy - 1.0, ohy + 1.0),
        extrude_xz(lid_notch_poly, -ohy - 1.0, -ihy + 1.0),
    ]

    # 5. Recess for the flush LID_TEXT inlay (cut from below the bed face to avoid coplanar skins)
    text_cut = _lid_text_cs().extrude(LID_TEXT_DEPTH + 0.5).translate([0.0, 0.0, -0.5])

    lid = lid - m3d.Manifold.batch_boolean([*recesses, *lid_notches, text_cut], m3d.OpType.Add)
    return lid


def lid_text_polygons(n_curve: int = 8) -> list[np.ndarray]:
    """LID_TEXT outlines as closed polylines in closed-box top-view coords (X right, +Y = back wall),
    scaled to LID_TEXT_WIDTH and centred at (0, LID_TEXT_CY). Fill rule: non-zero (glyph contours may overlap)."""
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont

    class _FlattenPen(BasePen):
        def __init__(self, glyph_set, dx):
            super().__init__(glyph_set)
            self.dx, self.contours, self.cur = dx, [], []

        def _moveTo(self, p):
            self.cur = [p]

        def _lineTo(self, p):
            self.cur.append(p)

        def _curveToOne(self, p1, p2, p3):
            p0 = self.cur[-1]
            for t in np.linspace(0.0, 1.0, n_curve + 1)[1:]:
                u = 1.0 - t
                self.cur.append(tuple(u**3 * np.array(p0) + 3 * u * u * t * np.array(p1)
                                      + 3 * u * t * t * np.array(p2) + t**3 * np.array(p3)))

        def _qCurveToOne(self, p1, p2):
            p0 = self.cur[-1]
            for t in np.linspace(0.0, 1.0, n_curve + 1)[1:]:
                u = 1.0 - t
                self.cur.append(tuple(u * u * np.array(p0) + 2 * u * t * np.array(p1) + t * t * np.array(p2)))

        def _closePath(self):
            pts = np.asarray(self.cur, dtype=np.float64)
            if len(pts) > 2 and np.allclose(pts[0], pts[-1]):
                pts = pts[:-1]
            if len(pts) >= 3:
                self.contours.append(pts + [self.dx, 0.0])
            self.cur = []

        _endPath = _closePath

    font = TTFont(str(LID_TEXT_FONT))
    glyph_set, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    contours, pen_x = [], 0.0
    for ch in LID_TEXT:
        gname = cmap[ord(ch)]
        pen = _FlattenPen(glyph_set, pen_x)
        glyph_set[gname].draw(pen)
        contours += pen.contours
        pen_x += hmtx[gname][0]
    allp = np.vstack(contours)
    (x0, y0), (x1, y1) = allp.min(axis=0), allp.max(axis=0)
    s = LID_TEXT_WIDTH / (x1 - x0)
    return [(c - [(x0 + x1) / 2.0, (y0 + y1) / 2.0]) * s + [LID_TEXT_CX, LID_TEXT_CY] for c in contours]


def _circle_poly(cx: float, cy: float, r: float, n: int = 32) -> np.ndarray:
    a = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])


def _teardrop_ray_poly(
    cx: float, cy: float, angle: float, r_in: float, r_out: float, tip_in: float, tip_out: float, n_arc: int = 12,
) -> np.ndarray:
    """Smooth C1-tangent capsule/teardrop between (r_in, tip_in) and (r_out, tip_out) at angle (rad)."""
    alpha = math.acos((tip_in - tip_out) / (r_out - r_in))
    a_out = np.linspace(-alpha, alpha, n_arc + 1)
    a_in = np.linspace(alpha, 2.0 * math.pi - alpha, n_arc + 1)
    pts = np.vstack([
        np.column_stack([r_out + tip_out * np.cos(a_out), tip_out * np.sin(a_out)]),
        np.column_stack([r_in + tip_in * np.cos(a_in), tip_in * np.sin(a_in)]),
    ])
    c, s = math.cos(angle), math.sin(angle)
    return np.column_stack([cx + pts[:, 0] * c - pts[:, 1] * s, cy + pts[:, 0] * s + pts[:, 1] * c])


def _curved_tail_poly(
    p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float],
    r0: float, r2: float, n: int = 28, n_cap: int = 10,
) -> np.ndarray:
    """Tapered rounded quadratic Bézier stroke from p0 (radius r0) through p1 to p2 (radius r2)."""
    t = np.linspace(0.0, 1.0, n)
    u = 1.0 - t
    P0, P1, P2 = np.asarray(p0, float), np.asarray(p1, float), np.asarray(p2, float)
    B = np.outer(u * u, P0) + np.outer(2 * u * t, P1) + np.outer(t * t, P2)
    dB = np.outer(2 * u, P1 - P0) + np.outer(2 * t, P2 - P1)
    T = dB / np.linalg.norm(dB, axis=1, keepdims=True)
    N = np.column_stack([-T[:, 1], T[:, 0]])
    rad = r0 + (r2 - r0) * (t ** 0.85)
    left = B + N * rad[:, None]
    right = (B - N * rad[:, None])[::-1]
    a_end = math.atan2(T[-1, 1], T[-1, 0])
    cap_end = P2 + r2 * np.column_stack([np.cos(np.linspace(a_end + math.pi / 2, a_end - math.pi / 2, n_cap)[1:-1]),
                                         np.sin(np.linspace(a_end + math.pi / 2, a_end - math.pi / 2, n_cap)[1:-1])])
    a_beg = math.atan2(T[0, 1], T[0, 0])
    cap_beg = P0 + r0 * np.column_stack([np.cos(np.linspace(a_beg - math.pi / 2, a_beg - 3 * math.pi / 2, n_cap)[1:-1]),
                                         np.sin(np.linspace(a_beg - math.pi / 2, a_beg - 3 * math.pi / 2, n_cap)[1:-1])])
    return np.vstack([left, cap_end, right, cap_beg])


def _four_point_star_poly(cx: float, cy: float, r_out: float, r_in: float, n_seg: int = 8) -> np.ndarray:
    """Chunky concave 4-point sparkle star with quadratic Bézier flanks."""
    tips = [(r_out, 0.0), (0.0, r_out), (-r_out, 0.0), (0.0, -r_out)]
    ctrl = [(r_in, r_in), (-r_in, r_in), (-r_in, -r_in), (r_in, -r_in)]
    pts = []
    ts = np.linspace(0.0, 1.0, n_seg, endpoint=False)
    for k in range(4):
        A, C, B = np.asarray(tips[k]), np.asarray(ctrl[k]), np.asarray(tips[(k + 1) % 4])
        for t in ts:
            u = 1.0 - t
            pts.append(u * u * A + 2 * u * t * C + t * t * B)
    return np.asarray(pts, dtype=np.float64) + [cx, cy]


def lid_firework_polygons() -> list[np.ndarray]:
    """Chunky 8-ray + 8-dot firework, curved comet tail off the 'i', and 2 stars in closed-box top-view coords."""
    fx, fy = LID_FW_CX, LID_FW_CY
    polys = [_circle_poly(fx, fy, 2.9)]
    for k in range(8):
        ang = k * (math.pi / 4.0)
        polys.append(_teardrop_ray_poly(fx, fy, ang, r_in=5.3, r_out=16.0, tip_in=0.75, tip_out=1.50))
        d_ang = ang + math.pi / 8.0
        polys.append(_circle_poly(fx + 12.2 * math.cos(d_ang), fy + 12.2 * math.sin(d_ang), 1.55))
    # Curved launch trail rising from above the dot of the 'i' toward the firework burst
    polys.append(_curved_tail_poly((16.5, -1.6), (18.2, 3.6), (23.2, 6.4), r0=0.72, r2=1.25))
    # Two chunky 4-point sparkle stars flanking the launch arc
    polys.append(_four_point_star_poly(15.6, 6.8, r_out=2.4, r_in=0.72))
    polys.append(_four_point_star_poly(23.5, -0.4, r_out=2.9, r_in=0.85))
    return polys


def _lid_text_cs() -> m3d.CrossSection:
    # The lid is flipped 180° about X when closed, so Y is mirrored in print coords to read correctly from above.
    text_cs = m3d.CrossSection([c * [1.0, -1.0] for c in lid_text_polygons()], m3d.FillRule.NonZero)
    art_cs = m3d.CrossSection([c * [1.0, -1.0] for c in lid_firework_polygons()], m3d.FillRule.NonZero)
    return text_cs + art_cs


def build_lid_text() -> m3d.Manifold:
    """Flush inlay body for the lid artwork in lid print coords (top face on bed at Z = 0 .. LID_TEXT_DEPTH)."""
    return _lid_text_cs().extrude(LID_TEXT_DEPTH)


# ---------------------------------------------------------------------------
# Verification & STL export
# ---------------------------------------------------------------------------

def max_overhang_deg(solid: m3d.Manifold) -> float:
    m = solid.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    t = np.asarray(m.tri_verts)
    p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    lens = np.linalg.norm(n, axis=1)
    n = n / np.maximum(lens[:, None], 1e-12)
    zmin = np.minimum(np.minimum(p0[:, 2], p1[:, 2]), p2[:, 2])
    mask = (n[:, 2] < -1e-3) & (zmin > 0.05)
    if not np.any(mask):
        return 0.0
    return float(np.degrees(np.arcsin(np.clip(-n[mask, 2], 0.0, 1.0))).max())


def report_part(name: str, solid: m3d.Manifold, ovh_solid: m3d.Manifold | None = None) -> None:
    st = solid.status()
    assert st == m3d.Error.NoError, f"{name} manifold status: {st}"
    b = solid.bounding_box()
    size = (b[3] - b[0], b[4] - b[1], b[5] - b[2])
    vol_cm3 = solid.volume() / 1000.0
    mass_g = vol_cm3 * 1.24
    ovh = max_overhang_deg(solid if ovh_solid is None else ovh_solid)
    print(
        f"{name:16s} | status={st.name} | tris={solid.num_tri():6d} | genus={solid.genus():2d} | "
        f"size={size[0]:6.2f} x {size[1]:5.2f} x {size[2]:5.2f} mm | "
        f"ovh={ovh:4.1f}° | vol={vol_cm3:5.2f} cm3 (~{mass_g:4.1f} g PLA)"
    )


def verify_assembly(
    box: m3d.Manifold,
    card_caddy: m3d.Manifold,
    token_caddy: m3d.Manifold,
    lid: m3d.Manifold,
) -> None:
    card_caddy_closed = card_caddy.translate([CARD_CADDY_CX, 0.0, FLOOR + 12.002])
    token_caddy_closed = token_caddy.translate([TOKEN_CADDY_CX, 0.0, DICE_TOP_Z + 0.001])
    lid_closed = lid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, CLOSED_HEIGHT + 0.001])

    parts_closed = [box, card_caddy_closed, token_caddy_closed, lid_closed]
    names = ["box", "card_caddy", "token_caddy", "lid"]
    for i in range(len(parts_closed)):
        for j in range(i + 1, len(parts_closed)):
            ov = (parts_closed[i] ^ parts_closed[j]).volume()
            assert ov < 1e-6, f"{names[i]}/{names[j]} overlap: {ov}"

    # Verify 100% symmetric 180° lid rotation!
    lid_180 = lid_closed.rotate([0.0, 0.0, 180.0])
    ov_180 = (box ^ lid_180).volume() + (card_caddy_closed ^ lid_180).volume() + (token_caddy_closed ^ lid_180).volume()
    assert ov_180 < 1e-6, f"180° symmetric lid overlap: {ov_180}"

    closed_all = m3d.Manifold.batch_boolean(parts_closed, m3d.OpType.Add)
    cb = closed_all.bounding_box()
    print(
        f"{'closed assembly':16s} | size={cb[3]-cb[0]:.2f} x {cb[4]-cb[1]:.2f} x {cb[5]-cb[2]:.2f} mm | "
        f"all pairwise ov=0.000000 | 180° lid sym ov={ov_180:.6f} (OK)"
    )

    # Verify max overhangs <= 45.5° on all 4 parts
    # (lid checked with its text inlay in place: the 0.6 mm recess ceiling is filled by the 2nd colour)
    lid_inlaid = lid + build_lid_text()
    for nm, s in (("box", box), ("card_caddy", card_caddy), ("token_caddy", token_caddy), ("lid", lid_inlaid)):
        ovh = max_overhang_deg(s)
        assert ovh <= 45.5, f"{nm} overhang {ovh:.1f}° > 45.5°!"

    # Verify lid bottom thumb cutout stays strictly over solid inner box wall (zero dust-seal breach!)
    lid_h = CLOSED_HEIGHT - PLINTH_H
    notch_box_pts = [
        (x, CLOSED_HEIGHT - zl)
        for x, zl in reversed(u_notch_poly(0.0, LID_NOTCH_W, lid_h - LID_NOTCH_H, lid_h, LID_NOTCH_BOT_R, LID_NOTCH_TOP_R))
    ]
    cs_notch = m3d.CrossSection([notch_box_pts]) ^ m3d.CrossSection([[(-20.0, PLINTH_H), (20.0, PLINTH_H), (20.0, 20.0), (-20.0, 20.0)]])
    cs_card = m3d.CrossSection([u_notch_poly(CARD_CUTOUT_CX, CARD_CUTOUT_W, CUTOUT_BOT_Z, BOX_HEIGHT, CUTOUT_BOT_R, CUTOUT_TOP_R)])
    cs_dice = m3d.CrossSection([u_notch_poly(DICE_POCKET_CX, DICE_SIDE_CUTOUT_W, CUTOUT_BOT_Z, BOX_HEIGHT, DICE_CUTOUT_BOT_R, DICE_CUTOUT_TOP_R)])
    breach = ((cs_card + cs_dice) ^ cs_notch).area()
    assert breach < 1e-6, f"lid thumb notch breaches box side cutout (area={breach:.4f} mm^2)!"
    assert ((cs_card + cs_dice).offset(0.5) ^ cs_notch).area() < 1e-6, "lid thumb notch dust-seal overlap < 0.5 mm!"

    # Widened (14 mm) token-level right-end cutouts must start strictly above the top dice layer (dice stay behind 11 mm)
    assert DICE_END_TRANS_Z > DICE_FLOOR + DICE_STACK_H, "token-level end cutout reaches the dice!"
    # Card caddy side cutouts must fully frame the box card cutout across the caddy's X play
    assert (CARD_CADDY_SIDE_CUT_W - CARD_CUTOUT_W) / 2.0 > CARD_CADDY_CLEARANCE, "card caddy cutout narrower than box + play!"

    # Lid text inlay: fills its recess exactly (zero overlap) and stays on the flat top, clear of the chamfer
    lid_text = build_lid_text()
    assert (lid_text ^ lid).volume() < 1e-4, "lid text inlay overlaps lid!"   # (float noise ~4e-6 mm^3 on 662 mm^3)
    tb = lid_text.bounding_box()
    margin = min(OUTER_LEN / 2.0 - LID_TOP_CHAMFER - max(-tb[0], tb[3]),
                 OUTER_WIDTH / 2.0 - LID_TOP_CHAMFER - max(-tb[1], tb[4]))
    assert margin > 5.0, f"lid text only {margin:.1f} mm from the lid edge chamfer!"
    assert LID_TEXT_DEPTH <= LID_PLATE - 1.0, "lid text too deep for the lid plate!"

    # Mock 4 disassembled card holders (100 x 66 x 12, R1.5)
    ix0 = -INNER_LEN / 2.0
    holders = loft_rings([
        (FLOOR + 0.001, rounded_rect_ring(ix0 + 0.4, ix0 + 100.4, -33.0, 33.0, 1.5)),
        (FLOOR + 12.001, rounded_rect_ring(ix0 + 0.4, ix0 + 100.4, -33.0, 33.0, 1.5)),
    ])
    assert (holders ^ closed_all).volume() < 1e-6, "holders overlap!"

    # Mock poker deck (88.9 x 62.5 x 29.0, R3) inside card caddy
    deck_x0 = DECK_CENTER_X - 88.9 / 2.0
    deck = loft_rings([
        (FLOOR + 12.002 + CARD_CADDY_FLOOR + 0.001, rounded_rect_ring(deck_x0, deck_x0 + 88.9, -31.25, 31.25, 3.0)),
        (FLOOR + 12.002 + CARD_CADDY_FLOOR + 29.001, rounded_rect_ring(deck_x0, deck_x0 + 88.9, -31.25, 31.25, 3.0)),
    ])
    assert (deck ^ closed_all).volume() < 1e-6, "poker deck overlap!"

    # Mock 20x 12 mm d6 dice (2 x 5 x 2) in lower right pocket (1.2 mm floor!)
    dp_x0 = ix0 + HOLDER_LEN + LOWER_DIVIDER
    dice_list = []
    for ix in range(2):
        dx = dp_x0 + (DICE_POCKET_LEN - 24.0) / 2.0 + ix * 12.0 + 0.001
        for iy in range(5):
            dy = -30.0 + iy * 12.0 + 0.001
            for iz in range(2):
                dz = DICE_FLOOR + iz * 12.0 + 0.001
                dice_list.append(m3d.Manifold.cube([11.998, 11.998, 11.998]).translate([dx, dy, dz]))
    dice_all = m3d.Manifold.batch_boolean(dice_list, m3d.OpType.Add)
    ov_dice = (dice_all ^ closed_all).volume()
    assert ov_dice < 1e-6, f"20 dice overlap: {ov_dice}"

    # Mock 11 round tokens (6 + 5 flat stacks, Ø25 x 3 mm) inside token caddy
    tok_6 = m3d.Manifold.cylinder(height=18.0, radius_low=12.5, circular_segments=64).translate(
        [TOKEN_CADDY_CX, +CADDY_WELL_CY, DICE_TOP_Z + CADDY_FLOOR + 0.002]
    )
    tok_5 = m3d.Manifold.cylinder(height=15.0, radius_low=12.5, circular_segments=64).translate(
        [TOKEN_CADDY_CX, -CADDY_WELL_CY, DICE_TOP_Z + CADDY_FLOOR + 0.002]
    )
    ov_tok = ((tok_6 + tok_5) ^ closed_all).volume()
    assert ov_tok < 1e-6, f"round tokens overlap: {ov_tok}"

    # Verify independent vertical lift-out of BOTH caddies clears box & each other
    for dz in (2.0, 12.0, 25.0):
        assert (card_caddy_closed.translate([0.0, 0.0, dz]) ^ (box + token_caddy_closed)).volume() < 1e-6
        assert (token_caddy_closed.translate([0.0, 0.0, dz]) ^ (box + card_caddy_closed)).volume() < 1e-6

    print(
        f"{'contents fit':16s} | 4 holders (OK) | poker deck in card caddy (89.5x63.8 bay, OK) | "
        f"20x 12mm dice (2x5x2, ov={ov_dice:.6f}, OK) | 11 round tokens (6+5 flat, ov={ov_tok:.6f}, OK) | "
        f"both caddies lift cleanly (OK)"
    )


def write_binary_stl(solid: m3d.Manifold, path: Path) -> None:
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties, dtype=np.float32)[:, :3]
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)
    v0, v1, v2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    lens = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, lens, out=np.zeros_like(normals), where=lens > 0)

    rec = np.zeros(
        len(tris),
        dtype=[
            ("n", "<f4", (3,)),
            ("v0", "<f4", (3,)),
            ("v1", "<f4", (3,)),
            ("v2", "<f4", (3,)),
            ("attr", "<u2"),
        ],
    )
    rec["n"], rec["v0"], rec["v1"], rec["v2"] = normals, v0, v1, v2

    header = b"Hanabi box 4-part telescoping CAD (mm)".ljust(80, b"\x00")[:80]
    with path.open("wb") as f:
        f.write(header)
        f.write(np.uint32(len(tris)).tobytes())
        f.write(rec.tobytes())


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)

    box = build_box()
    card_caddy = build_card_caddy()
    token_caddy = build_token_caddy()
    lid = build_lid()
    lid_text = build_lid_text()

    report_part("box", box)
    report_part("card_caddy", card_caddy)
    report_part("token_caddy", token_caddy)
    report_part("lid", lid, ovh_solid=lid + lid_text)   # overhang with the inlay in place
    report_part("lid_text", lid_text)

    # Combined single build plate (~214 x 157 mm — fits standard 220x220 / 250x210 beds in 1 print!)
    b_box = box.bounding_box()
    b_lid = lid.bounding_box()
    cc_rot = card_caddy.rotate([0.0, 0.0, 90.0])
    tc_rot = token_caddy.rotate([0.0, 0.0, 90.0])
    b_cc = cc_rot.bounding_box()
    b_tc = tc_rot.bounding_box()

    box_p = box.translate([-b_box[0], -b_box[1], -b_box[2]])
    lid_shift = [-b_lid[0], (b_box[4] - b_box[1]) + PLATE_GAP - b_lid[1], -b_lid[2]]
    lid_p = lid.translate(lid_shift)
    lid_text_p = lid_text.translate(lid_shift)   # same offset -> drops straight into the plate's lid recess
    col2_x = (b_box[3] - b_box[0]) + PLATE_GAP
    cc_p = cc_rot.translate([col2_x - b_cc[0], -b_cc[1], -b_cc[2]])
    tc_p = tc_rot.translate([col2_x - b_tc[0], (b_cc[4] - b_cc[1]) + PLATE_GAP - b_tc[1], -b_tc[2]])

    plate = m3d.Manifold.batch_boolean([box_p, lid_p, cc_p, tc_p], m3d.OpType.Add)
    report_part("box_caddy_lid", plate, ovh_solid=plate + lid_text_p)

    verify_assembly(box, card_caddy, token_caddy, lid)

    write_binary_stl(box, out_dir / "box.stl")
    write_binary_stl(card_caddy, out_dir / "card_caddy.stl")
    write_binary_stl(token_caddy, out_dir / "caddy.stl")
    write_binary_stl(lid, out_dir / "lid.stl")
    write_binary_stl(plate, out_dir / "box_caddy_lid.stl")
    write_binary_stl(lid_text, out_dir / "lid_text.stl")
    write_binary_stl(lid_text_p, out_dir / "box_caddy_lid_text.stl")
    print(f"Wrote STLs to {out_dir}")


if __name__ == "__main__":
    main()
