#!/usr/bin/env python3
"""Parametric STL generator for the ultra-compact Hanabi box.

Generates exact, watertight 2-manifold meshes matching BOX_DESIGN.md:
  - box.stl           : outer box (123.2 x 70.4 x 45.0 mm), 2 mm floor & 3 mm upper long walls
  - caddy.stl         : vaulted token caddy (28.5 x 65.8 x 30.3 mm) w/ 1.0 mm guide tongues
  - lid.stl           : snap-fit lid with stepped 4->3->2 mm dust-seal plug tabs
  - box_caddy_lid.stl : all three parts arranged flat on one build plate

Usage:
  python3 box.py [out_dir]
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path
from typing import Iterable

import manifold3d as m3d
import numpy as np

# ---------------------------------------------------------------------------
# Design parameters (mm) — directly from BOX_DESIGN.md
# ---------------------------------------------------------------------------

# Lower tier: 4 disassembled card holders (100x66x12) + 20 loose T tokens
HOLDER_LEN = 101.0
TOKEN_LEN = 17.0           # keeps compact 123.2 mm box length (-5.0 mm vs v1)
LOWER_POCKET_WIDTH = 66.4
LOWER_DEPTH = 12.5         # Z = 1.2 .. 13.7 (divider & corner post height)
VAULT_RISE = 3.8           # underside recessed vault -> 16.3 mm clear T-token height
POCKET_CORNER_R = 1.5

# T-token pocket floor scoops (coves) & far-right corner support posts
SCOOP_END_R = 5.0
SCOOP_DIVIDER_R = 2.5
POST_X = 2.0               # reaches under the caddy's right foot rail (x = +57.6..59.6)
POST_Y = 7.0               # reaches under the 63.8 mm caddy (|y| = 26.2..33.2)

# Walls, floor, divider
WALL = 2.0                 # lower outer walls and short end walls (Z = 0 .. 45.0)
UPPER_LONG_WALL = 3.0      # both full-length long walls thicken 2->3 mm behind all 4 snap bumps
WALL_STEP = UPPER_LONG_WALL - WALL  # 1.0 mm 45° inward ramp on both long walls
WALL_RAMP_Z = 25.8         # ramp starts at Z = 25.8 mm (11.8 mm open clearance above holders)
LOWER_DIVIDER = 1.2
FLOOR = 2.0                # 2.0 mm rigid base floor (4.63x stiffer than 1.2 mm!)

# Upper tier: poker cards (62.5 x 89 x 29 mm) directly on holders + vaulted mini-caddy
CARD_BAY_LEN = 90.1        # 89.0 mm deck + 1.1 mm clearance (inside 3.0 mm upper walls)
UPPER_HEIGHT = 30.5        # 29.0 mm deck + 1.5 mm above divider (2.0 mm headroom over 12 mm holders)

# Removable vaulted mini token caddy
CADDY_CLEARANCE = 0.30     # lateral clearance on all 4 sides inside the 3.0 mm upper ring
CADDY_TOP_CLEARANCE = 0.20 # vertical clearance under lid plate
CADDY_FLOOR_MIN = 1.2      # ceiling thickness directly above tunnel vault
CADDY_BASE_THICK = VAULT_RISE + CADDY_FLOOR_MIN  # 4.0 mm
CADDY_SIDE_WALL = 1.35     # 1.35 + 25.8 + 1.35 = 28.5 mm exact!
CARD_STOP_BUMP_PROUD = 1.40  # central bump on caddy left wall: 90.4 -> 89.0 mm exact card bay!
CARD_STOP_BUMP_WIDTH = 36.0  # centered on left wall (aligns with cradle, clears box walls & slots)
VAULT_CHAMFER = 3.4        # 45° stress-relief chamfers (0.4 mm vertical base, 9.55 mm bridge)
VAULT_END_WALL = 3.0       # 3.0 mm end pads closing both Y ends of vault to prevent Layer-1 corner lift

# Tapered guide slots in box upper walls + matching guide tongues on caddy left wall
GUIDE_SLOT_DEPTH = 0.80    # recessed into 3.0 mm wall -> leaves 2.2 mm wall / 0.85 mm rim
GUIDE_TONGUE_PROUD = 1.00  # extends 1.00 mm past 63.8 mm body -> 65.80 mm tip-to-tip (0.10 mm/side to slot)
GUIDE_SLOT_CLEAR_X = 0.075 # 0.075 mm X clearance/side -> 1.50 mm snug slot for 1.35 mm wall!
GUIDE_FLARE_H = 4.0        # top 4.0 mm of slot flares outward as a lead-in funnel
GUIDE_FLARE_EXTRA = 1.0    # flares +1.0 mm per side at Z = BOX_HEIGHT (3.50 mm top mouth)

ROUND_TOKEN_CRADLE_D = 25.8      # Ø25.0 mm tokens + 0.8 mm diametral clearance
ROUND_TOKEN_CRADLE_R = ROUND_TOKEN_CRADLE_D / 2.0  # 12.9
ROUND_TOKEN_STACK_LEN = 34.5     # 11 x 3 mm tokens (33 mm) + 1.5 mm clearance
CRADLE_END_WALL = 1.2
CRADLE_CUTOUT_WIDTH = 14.0
CRADLE_CUTOUT_Z = 12.5
CRADLE_CUTOUT_BOT_R = 4.0
CRADLE_CUTOUT_TOP_R = 2.0

# Derived outer box dimensions
INNER_LEN = HOLDER_LEN + LOWER_DIVIDER + TOKEN_LEN               # 119.2 (full height!)
BOX_LEN = INNER_LEN + 2.0 * WALL                                 # 123.2 (-5.0 mm vs v1)
BOX_WIDTH = LOWER_POCKET_WIDTH + 2.0 * WALL                      # 70.4
UPPER_INNER_WIDTH = BOX_WIDTH - 2.0 * UPPER_LONG_WALL            # 64.4
LOWER_TOP_Z = FLOOR + LOWER_DEPTH                                # 13.7
BOX_HEIGHT = LOWER_TOP_Z + UPPER_HEIGHT                          # 43.2
OUTER_CORNER_R = POCKET_CORNER_R + WALL                          # 3.5
BOTTOM_CHAMFER = 0.5

# Derived caddy dimensions (drops cleanly inside 119.2 x 64.4 mm upper opening)
CADDY_BAY_X0 = (-BOX_LEN / 2.0 + WALL) + CARD_BAY_LEN            # +30.5
CADDY_BAY_X1 = BOX_LEN / 2.0 - WALL                              # +59.6
CADDY_X0 = CADDY_BAY_X0 + CADDY_CLEARANCE                        # +30.8
CADDY_X1 = CADDY_BAY_X1 - CADDY_CLEARANCE                        # +59.3
CADDY_LEN = CADDY_X1 - CADDY_X0                                  # 28.5 exact!
CADDY_WIDTH = UPPER_INNER_WIDTH - 2.0 * CADDY_CLEARANCE          # 63.8
CADDY_HEIGHT = UPPER_HEIGHT - CADDY_TOP_CLEARANCE                # 29.3
CADDY_OUTER_R = POCKET_CORNER_R - CADDY_CLEARANCE                # 1.2

# Rim & lid skirt (1.20 mm long-wall skirt for firm snap, 1.00 mm short-end skirt to protect 2 mm ends)
RIM_HEIGHT = 4.0
SKIRT_THICK_SHORT = 1.00   # 1.00 mm short-end skirt -> 0.85 mm short-end rim (2+ lines)
SKIRT_THICK_LONG = 1.20    # 1.20 mm long-wall skirt -> 0.85 mm solid behind 0.35 mm recess, 1.65 mm rim
SKIRT_CLEARANCE = 0.15
RIM_STEP_SHORT = SKIRT_THICK_SHORT + SKIRT_CLEARANCE             # 1.15 -> 0.85 mm short-end rim
RIM_STEP_LONG = SKIRT_THICK_LONG + SKIRT_CLEARANCE               # 1.35 -> 1.65 mm long-wall rim
RIM_TOP_CHAMFER = 0.6

# Lid plate & fillet
LID_PLATE = 1.2
LID_TOP_CHAMFER = 0.6
LID_ROOT_FILLET = 0.5
CLOSED_HEIGHT = BOX_HEIGHT + LID_PLATE                           # 44.4

# Full-height finger notches (box) & stepped 3.0 -> 2.0 mm notch-plug tabs (lid)
NOTCH_WIDTH = 22.0             # inner finger-notch width (outer widens by 2 * NOTCH_CHAMFER_DEPTH)
NOTCH_BOTTOM_R = 4.0
NOTCH_TOP_R = 2.0
NOTCH_CHAMFER_DEPTH = 1.00     # 45° X-Y dust-seal bevel across wall (0.80 mm overlap in card zone)
NOTCH_CHAMFER_OUTER_LAND = 0.60  # outer flat land (|y| = 34.60..35.20); bevel at |y| = 33.60..34.60
OPENING_SLIT = 3.0

TAB_CLEARANCE_TOP = 0.20
TAB_CLEARANCE_TIP = 0.40
TAB_WIDTH_TOP = NOTCH_WIDTH - 2.0 * TAB_CLEARANCE_TOP            # 21.6
TAB_WIDTH_TIP = NOTCH_WIDTH - 2.0 * TAB_CLEARANCE_TIP            # 21.2
TAB_THICK_ROOT = 4.0                                             # 4 -> 3 mm 60° root bevel at lid plate
TAB_ROOT_BEVEL_DEG = 60.0                                        # 60° from horizontal (1.73 mm tall)
TAB_THICK_UPPER = UPPER_LONG_WALL                                # 3.0 (card zone)
TAB_THICK_TIP = WALL                                             # 2.0 (holder zone)
TAB_HANG = BOX_HEIGHT - FLOOR - OPENING_SLIT                     # 39.0
TAB_CORNER_R = 3.0         # rounded tip corners (bottom when closed)
TAB_ROOT_R = 2.0           # rounded root fillets where tab meets the 4.0 mm skirt!

# Snap bumps (box rim) & snap recesses (lid skirt) — kept 22.5 mm from either end
SNAP_X_OFFSET = (BOX_LEN / 2.0) - 22.5                           # 39.1 mm
BUMP_LEN = 6.0
BUMP_PROUD = 0.45      # 0.30 mm interference (0.45 - 0.15) -> crisp ~3.5x firmer snap!
BUMP_HEIGHT = 1.50     # 0.45 lower 45° flank + 0.60 flat + 0.45 upper 45° flank
BUMP_BOTTOM_Z = 0.80

RECESS_LEN = BUMP_LEN + 0.40                                     # 6.4 (0.20 mm/end axial play)
RECESS_DEPTH = 0.35    # 0.85 mm solid skirt behind (2+ full lines), 0.05 mm unloaded gap
RECESS_LIP = 0.80      # 4 full layers @ 0.2 mm below recess
RECESS_FULL_LO = RECESS_LIP + RECESS_DEPTH                       # 1.15
RECESS_FULL_HI = 2.40
RECESS_TOP = RECESS_FULL_HI + RECESS_DEPTH                       # 2.75 (0.75 mm clear below fillet)

# Combined plate layout
PLATE_GAP = 8.0

# Tessellation resolution
ARC_SEGMENTS = 16
CRADLE_SEGMENTS = 48
FILLET_STEPS = 12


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
        angles = np.linspace(a0, a1, n_arc + 1)
        for a in angles:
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
    for k in range(n_rings - 1):
        b0 = k * n_pts
        b1 = (k + 1) * n_pts
        for i in range(n_pts):
            j = (i + 1) % n_pts
            tris.append((b0 + i, b0 + j, b1 + j))
            tris.append((b0 + i, b1 + j, b1 + i))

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
    assert solid.status() == m3d.Error.NoError, f"Loft error: {solid.status()}"
    return solid


def _ensure_ccw(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    area2 = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    return pts if area2 >= 0.0 else list(reversed(pts))


def extrude_xz(poly_xz: list[tuple[float, float]], y0: float, y1: float) -> m3d.Manifold:
    pts = _ensure_ccw([(x, -z) for x, z in poly_xz])
    cs = m3d.CrossSection([pts])
    return cs.extrude(y1 - y0).rotate([-90.0, 0.0, 0.0]).translate([0.0, y0, 0.0])


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> m3d.Manifold:
    pts = _ensure_ccw([(-z, y) for y, z in poly_yz])
    cs = m3d.CrossSection([pts])
    return cs.extrude(x1 - x0).rotate([0.0, 90.0, 0.0]).translate([x0, 0.0, 0.0])


def loft_xz_along_y(
    rings_with_y: list[tuple[float, list[tuple[float, float]]]],
    cap_center_xz: tuple[float, float],
) -> m3d.Manifold:
    """Loft star-shaped X-Z polygons along +Y (strictly increasing y) using a known interior cap center."""
    n_rings = len(rings_with_y)
    assert n_rings >= 2
    # Normalize each X-Z ring to CCW in (x, -z) so outward normals match +Y loft orientation
    norm_rings: list[tuple[float, list[tuple[float, float]]]] = []
    for y, poly_xz in rings_with_y:
        pts_ccw = _ensure_ccw([(x, -z) for x, z in poly_xz])
        norm_rings.append((float(y), [(x, -neg_z) for x, neg_z in pts_ccw]))

    n_pts = len(norm_rings[0][1])
    verts: list[tuple[float, float, float]] = []
    for y, ring in norm_rings:
        assert len(ring) == n_pts
        for x, z in ring:
            verts.append((float(x), y, float(z)))

    cx, cz = float(cap_center_xz[0]), float(cap_center_xz[1])
    idx_bot_center = len(verts)
    verts.append((cx, norm_rings[0][0], cz))
    idx_top_center = len(verts)
    verts.append((cx, norm_rings[-1][0], cz))

    tris: list[tuple[int, int, int]] = []
    for k in range(n_rings - 1):
        b0 = k * n_pts
        b1 = (k + 1) * n_pts
        for i in range(n_pts):
            j = (i + 1) % n_pts
            tris.append((b0 + i, b0 + j, b1 + j))
            tris.append((b0 + i, b1 + j, b1 + i))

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
    assert solid.status() == m3d.Error.NoError, f"Y-loft error: {solid.status()}"
    return solid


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
    z_overshoot: float = 1.0,
) -> list[tuple[float, float]]:
    nh = width / 2.0
    return (
        arc_points(cx + nh - r_bot, z_bot + r_bot, r_bot, -math.pi / 2.0, 0.0)
        + arc_points(cx + nh + r_top, z_top - r_top, r_top, math.pi, math.pi / 2.0)
        + [(cx + nh + r_top, z_top + z_overshoot), (cx - (nh + r_top), z_top + z_overshoot)]
        + arc_points(cx - (nh + r_top), z_top - r_top, r_top, math.pi / 2.0, 0.0)
        + arc_points(cx - (nh - r_bot), z_bot + r_bot, r_bot, math.pi, 1.5 * math.pi)
    )


# ---------------------------------------------------------------------------
# Box geometry (upright, open side up, centered in X/Y, bottom at Z = 0)
# ---------------------------------------------------------------------------

def build_box() -> m3d.Manifold:
    hx = BOX_LEN / 2.0                    # 62.6
    hy = BOX_WIDTH / 2.0                  # 35.2
    shoulder_z = BOX_HEIGHT - RIM_HEIGHT  # 40.2

    # 1. Outer body below rim shoulder (Z = 0 .. 40.2) with 0.5 mm bottom chamfer
    lower_body = loft_rings([
        (0.0, rounded_rect_ring(
            -hx + BOTTOM_CHAMFER, hx - BOTTOM_CHAMFER,
            -hy + BOTTOM_CHAMFER, hy - BOTTOM_CHAMFER,
            OUTER_CORNER_R - BOTTOM_CHAMFER,
        )),
        (BOTTOM_CHAMFER, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
        (shoulder_z, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
    ])

    # 2. Stepped-in rim (Z = 40.2 .. 44.2) with 0.6 mm top outer chamfer
    #    (1.15 mm step on 2 mm short ends -> 0.85 mm rim; 1.35 mm step on 3 mm long walls -> 1.65 mm rim)
    rhx = hx - RIM_STEP_SHORT
    rhy = hy - RIM_STEP_LONG
    rr = OUTER_CORNER_R - RIM_STEP_LONG   # 2.15 (concentric with lid R2.30 -> exact 0.15 mm gap!)
    rim = loft_rings([
        (shoulder_z - 0.5, rounded_rect_ring(-rhx, rhx, -rhy, rhy, rr)),
        (BOX_HEIGHT - RIM_TOP_CHAMFER, rounded_rect_ring(-rhx, rhx, -rhy, rhy, rr)),
        (BOX_HEIGHT, rounded_rect_ring(
            -rhx + RIM_TOP_CHAMFER, rhx - RIM_TOP_CHAMFER,
            -rhy + RIM_TOP_CHAMFER, rhy - RIM_TOP_CHAMFER,
            rr - RIM_TOP_CHAMFER,
        )),
    ])
    box = lower_body + rim

    # 3. Lower holder pocket (Z = 1.2 .. 13.7): 101.0 x 66.4 mm, R1.5 corners
    lx0 = -hx + WALL                      # -60.6
    lx1 = hx - WALL                       # +60.6
    hp_x1 = lx0 + HOLDER_LEN              # +40.4
    ly0 = -LOWER_POCKET_WIDTH / 2.0       # -33.2
    ly1 = +LOWER_POCKET_WIDTH / 2.0       # +33.2
    holder_pocket = loft_rings([
        (FLOOR, rounded_rect_ring(lx0, hp_x1, ly0, ly1, POCKET_CORNER_R)),
        (LOWER_TOP_Z + 0.05, rounded_rect_ring(lx0, hp_x1, ly0, ly1, POCKET_CORNER_R)),
    ])
    box = box - holder_pocket

    # 4. Uniform upper cavity (Z = 13.7 .. 43.2):
    #    Stays full 119.2 x 66.4 mm up to Z = 25.0 mm (11.8 mm clearance above holders),
    #    then BOTH full-length long walls ramp inward at 45° (Z = 25.0 .. 26.0 mm) to
    #    64.4 mm -> 3.0 mm long walls & sturdy 1.95 mm rim behind ALL FOUR snap bumps!
    #    Short end walls stay 2.0 mm (X remains 119.2 mm) so box length stays 123.2 mm.
    uy0 = ly0 + WALL_STEP                 # -32.2
    uy1 = ly1 - WALL_STEP                 # +32.2
    upper_cavity = loft_rings([
        (LOWER_TOP_Z, rounded_rect_ring(lx0, lx1, ly0, ly1, POCKET_CORNER_R)),
        (WALL_RAMP_Z, rounded_rect_ring(lx0, lx1, ly0, ly1, POCKET_CORNER_R)),
        (WALL_RAMP_Z + WALL_STEP, rounded_rect_ring(lx0, lx1, uy0, uy1, POCKET_CORNER_R)),
        (BOX_HEIGHT + 1.0, rounded_rect_ring(lx0, lx1, uy0, uy1, POCKET_CORNER_R)),
    ])
    box = box - upper_cavity

    # 5. Tapered guide slots in front & back 3.0 mm upper walls for the mini-caddy's
    #    left card-stop wall (x = +30.8 .. +32.15). Starts cleanly at Z = 25.0 mm
    #    (where lower wall is already at |y| = 33.2 mm -> zero overhang!) and flares
    #    into a lead-in funnel over the top 4.0 mm so the caddy self-centers on drop-in.
    sx0 = CADDY_X0 - GUIDE_SLOT_CLEAR_X                         # +30.50
    sx1 = CADDY_X0 + CADDY_SIDE_WALL + GUIDE_SLOT_CLEAR_X       # +32.45 (1.95 mm wide)
    z_flare = BOX_HEIGHT - GUIDE_FLARE_H                        # 39.20
    slot_xz = [
        (sx0, WALL_RAMP_Z - 0.5),
        (sx1, WALL_RAMP_Z - 0.5),
        (sx1, z_flare),
        (sx1 + GUIDE_FLARE_EXTRA, BOX_HEIGHT),
        (sx1 + GUIDE_FLARE_EXTRA, BOX_HEIGHT + 1.0),
        (sx0 - GUIDE_FLARE_EXTRA, BOX_HEIGHT + 1.0),
        (sx0 - GUIDE_FLARE_EXTRA, BOX_HEIGHT),
        (sx0, z_flare),
    ]
    slot_pos = extrude_xz(slot_xz, uy1 - 0.5, uy1 + GUIDE_SLOT_DEPTH)
    slot_neg = extrude_xz(slot_xz, uy0 - GUIDE_SLOT_DEPTH, uy0 + 0.5)
    box = box - slot_pos - slot_neg

    # 6. Lower T-token pocket (Z = 1.2 .. 13.7): 19.0 x 66.4 mm, R1.5 corners,
    #    R2.5 divider scoop, R5 far-end scoop, MINUS two R1.5 rounded corner posts.
    tp_x0 = hp_x1 + LOWER_DIVIDER         # +41.6
    tp_x1 = tp_x0 + TOKEN_LEN             # +60.6
    assert abs(tp_x1 - lx1) < 1e-9

    token_xy = loft_rings([
        (FLOOR - 0.5, rounded_rect_ring(tp_x0, tp_x1, ly0, ly1, POCKET_CORNER_R)),
        (LOWER_TOP_Z + 0.5, rounded_rect_ring(tp_x0, tp_x1, ly0, ly1, POCKET_CORNER_R)),
    ])
    token_xz_poly = (
        arc_points(tp_x0 + SCOOP_DIVIDER_R, FLOOR + SCOOP_DIVIDER_R, SCOOP_DIVIDER_R, math.pi, 1.5 * math.pi)
        + arc_points(tp_x1 - SCOOP_END_R, FLOOR + SCOOP_END_R, SCOOP_END_R, 1.5 * math.pi, 2.0 * math.pi)
        + [(tp_x1, LOWER_TOP_Z + 0.5), (tp_x0, LOWER_TOP_Z + 0.5)]
    )
    token_xz = extrude_xz(token_xz_poly, ly0 - 1.0, ly1 + 1.0)
    token_pocket = token_xy ^ token_xz

    post_r = POCKET_CORNER_R
    post_pos = loft_rings([
        (0.0, rounded_rect_ring(tp_x1 - POST_X, tp_x1 + 1.0, ly1 - POST_Y, ly1 + 1.0, post_r)),
        (LOWER_TOP_Z + 1.0, rounded_rect_ring(tp_x1 - POST_X, tp_x1 + 1.0, ly1 - POST_Y, ly1 + 1.0, post_r)),
    ])
    post_neg = loft_rings([
        (0.0, rounded_rect_ring(tp_x1 - POST_X, tp_x1 + 1.0, ly0 - 1.0, ly0 + POST_Y, post_r)),
        (LOWER_TOP_Z + 1.0, rounded_rect_ring(tp_x1 - POST_X, tp_x1 + 1.0, ly0 - 1.0, ly0 + POST_Y, post_r)),
    ])
    token_pocket = token_pocket - post_pos - post_neg
    box = box - token_pocket

    # 7. Full-height finger notches (22 mm inner / 24 mm outer via 1.0 mm 45° X-Y dust-seal bevel,
    #    Z = 1.2 .. 43.2, R4 bottom corners, R2 top rounds at the Z = 39.2 rim shoulder)
    y_ch_out = hy - NOTCH_CHAMFER_OUTER_LAND              # 34.60 (0.60 mm outer flat land)
    y_ch_in = y_ch_out - NOTCH_CHAMFER_DEPTH              # 33.60 (0.40 mm lower / 1.40 mm upper inner land)

    def _notch_ring(width: float) -> list[tuple[float, float]]:
        return u_notch_poly(
            cx=0.0,
            width=width,
            z_bot=FLOOR,
            z_top=shoulder_z,
            r_bot=NOTCH_BOTTOM_R,
            r_top=NOTCH_TOP_R,
            z_overshoot=RIM_HEIGHT + 1.0,
        )

    notch_in = _notch_ring(NOTCH_WIDTH)
    notch_out = _notch_ring(NOTCH_WIDTH + 2.0 * NOTCH_CHAMFER_DEPTH)
    notch_cap = (0.0, shoulder_z + 0.2)

    notch_back = loft_xz_along_y([
        (uy1 - 0.5, notch_in),
        (y_ch_in, notch_in),
        (y_ch_out, notch_out),
        (hy + 1.0, notch_out),
    ], notch_cap)
    notch_front = loft_xz_along_y([
        (-hy - 1.0, notch_out),
        (-y_ch_out, notch_out),
        (-y_ch_in, notch_in),
        (uy0 + 0.5, notch_in),
    ], notch_cap)
    box = box - notch_front - notch_back

    # 8. Snap bumps: 4 ridges on outer face of rim, 45° trapezoid profile
    bz0 = shoulder_z + BUMP_BOTTOM_Z
    bz1 = bz0 + BUMP_PROUD
    bz2 = bz0 + BUMP_HEIGHT - BUMP_PROUD
    bz3 = bz0 + BUMP_HEIGHT
    embed = 0.25

    bump_pos_y_poly = [
        (rhy - embed, bz0),
        (rhy, bz0),
        (rhy + BUMP_PROUD, bz1),
        (rhy + BUMP_PROUD, bz2),
        (rhy, bz3),
        (rhy - embed, bz3),
    ]
    bump_neg_y_poly = [
        (-rhy + embed, bz3),
        (-rhy, bz3),
        (-rhy - BUMP_PROUD, bz2),
        (-rhy - BUMP_PROUD, bz1),
        (-rhy, bz0),
        (-rhy + embed, bz0),
    ]

    bumps = []
    for cx in (-SNAP_X_OFFSET, +SNAP_X_OFFSET):
        x0, x1 = cx - BUMP_LEN / 2.0, cx + BUMP_LEN / 2.0
        bumps.append(extrude_yz(bump_pos_y_poly, x0, x1))
        bumps.append(extrude_yz(bump_neg_y_poly, x0, x1))

    box = m3d.Manifold.batch_boolean([box, *bumps], m3d.OpType.Add)
    return box


# ---------------------------------------------------------------------------
# Vaulted, zero-gap removable mini token caddy with tapered guide tongues
# ---------------------------------------------------------------------------

def build_caddy() -> m3d.Manifold:
    """Build the vaulted mini token caddy (28.5 x 63.8 x 29.3 mm + 0.6 mm guide tongues)."""
    chx = CADDY_LEN / 2.0                         # 14.25
    chy = CADDY_WIDTH / 2.0                       # 31.90
    cradle_hy = ROUND_TOKEN_STACK_LEN / 2.0       # 17.25
    wall_outer_y = cradle_hy + CRADLE_END_WALL    # 18.45
    cz = CADDY_BASE_THICK + ROUND_TOKEN_CRADLE_R  # 16.90 (Z_box = 30.6)

    assert abs((2.0 * CADDY_SIDE_WALL + ROUND_TOKEN_CRADLE_D) - CADDY_LEN) < 1e-6

    # 1. Full 28.5 x 63.8 x 4.0 mm baseplate
    base_extruded = loft_rings([
        (0.0, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
        (CADDY_HEIGHT, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
    ])
    baseplate = loft_rings([
        (0.0, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
        (CADDY_BASE_THICK, rounded_rect_ring(-chx, chx, -chy, chy, CADDY_OUTER_R)),
    ])

    # 2. Left card-stop wall (uniform 1.35 mm thick) extending +1.00 mm on each Y side as
    #    integrated guide tongues (65.80 mm tip-to-tip -> 0.10 mm/side to 66.00 mm box slot
    #    bottoms, 0.70 mm slot engagement per side) sliding snugly inside the 1.50 mm box slot!
    tongue_hy = chy + GUIDE_TONGUE_PROUD          # 32.90 (65.80 mm tip-to-tip)
    wall_top_r = 2.0
    left_wall_yz = (
        [(-tongue_hy, 0.0), (tongue_hy, 0.0)]
        + arc_points(tongue_hy - wall_top_r, CADDY_HEIGHT - wall_top_r, wall_top_r, 0.0, math.pi / 2.0)
        + arc_points(-(tongue_hy - wall_top_r), CADDY_HEIGHT - wall_top_r, wall_top_r, math.pi / 2.0, math.pi)
    )
    left_wall_shape = extrude_yz(left_wall_yz, -chx, -chx + CADDY_SIDE_WALL)
    left_wall_xy = loft_rings([
        (-0.5, rounded_rect_ring(-chx, -chx + CADDY_SIDE_WALL, -tongue_hy, tongue_hy, 0.55)),
        (CADDY_HEIGHT + 0.5, rounded_rect_ring(-chx, -chx + CADDY_SIDE_WALL, -tongue_hy, tongue_hy, 0.55)),
    ])
    left_wall = left_wall_shape ^ left_wall_xy

    # 2b. Central card-stop bump on the left wall (-X face) to tighten card bay 90.4 -> 89.0 mm:
    #     1.40 mm proud, 36.0 mm wide, 45° side & top lead-in chamfers, flat on bed (zero overhang)
    bp = CARD_STOP_BUMP_PROUD                     # 1.40
    bhy = CARD_STOP_BUMP_WIDTH / 2.0              # 18.0
    bump_xy = [
        (-chx + 0.3, -bhy),
        (-chx, -bhy),
        (-chx - bp, -bhy + bp),
        (-chx - bp, +bhy - bp),
        (-chx, +bhy),
        (-chx + 0.3, +bhy),
    ]
    bump_extruded = m3d.CrossSection([_ensure_ccw(bump_xy)]).extrude(CADDY_HEIGHT)
    bump_xz = [
        (-chx + 0.3, 0.0),
        (-chx - bp, 0.0),
        (-chx - bp, CADDY_HEIGHT - bp),
        (-chx, CADDY_HEIGHT),
        (-chx + 0.3, CADDY_HEIGHT),
    ]
    card_stop_bump = bump_extruded ^ extrude_xz(bump_xz, -bhy - 1.0, +bhy + 1.0)
    left_wall = left_wall + card_stop_bump

    # 3. Compact full-X cradle body (28.5 x 36.9 x 29.3 mm) with R1.0 outer vertical edges
    cradle_block = loft_rings([
        (0.0, rounded_rect_ring(-chx, chx, -wall_outer_y, wall_outer_y, 1.0)),
        (CADDY_HEIGHT, rounded_rect_ring(-chx, chx, -wall_outer_y, wall_outer_y, 1.0)),
    ]) ^ base_extruded

    caddy = baseplate + left_wall + cradle_block

    # 4. Cut the Ø25.8 x 34.5 mm semicircular U-trough
    cradle_poly = (
        arc_points(0.0, cz, ROUND_TOKEN_CRADLE_R, math.pi, 2.0 * math.pi, n=CRADLE_SEGMENTS)
        + [(+ROUND_TOKEN_CRADLE_R, CADDY_HEIGHT + 1.0),
           (-ROUND_TOKEN_CRADLE_R, CADDY_HEIGHT + 1.0)]
    )
    caddy = caddy - extrude_xz(cradle_poly, -cradle_hy, +cradle_hy)

    # 5. Cut 14 mm wide U-shaped finger cutouts through both cradle end-stops
    end_cut_poly = u_notch_poly(
        cx=0.0,
        width=CRADLE_CUTOUT_WIDTH,
        z_bot=CRADLE_CUTOUT_Z,
        z_top=CADDY_HEIGHT,
        r_bot=CRADLE_CUTOUT_BOT_R,
        r_top=CRADLE_CUTOUT_TOP_R,
    )
    end_cut_pos = extrude_xz(end_cut_poly, cradle_hy - 0.5, wall_outer_y + 0.5)
    end_cut_neg = extrude_xz(end_cut_poly, -wall_outer_y - 0.5, -cradle_hy + 0.5)
    caddy = caddy - end_cut_pos - end_cut_neg

    # 6. Enclosed recessed vault directly over the T-token pocket (x_box = +41.6 .. +57.95,
    #    |y| <= 28.90 -> 3.0 mm end pads closing Layer 1 into one solid perimeter frame)
    #    with 3.4 mm 45° stress-relief chamfers on both inside edges (9.55 mm flat bridge)
    caddy_cx_box = (CADDY_X0 + CADDY_X1) / 2.0    # +45.05
    divider_right_box = (-BOX_LEN / 2.0 + WALL) + HOLDER_LEN + LOWER_DIVIDER  # +41.6
    vx0 = divider_right_box - caddy_cx_box        # -3.45
    vx1 = chx - CADDY_SIDE_WALL                   # +12.90
    vc = VAULT_CHAMFER                            # 3.4

    vault_xz = [
        (vx0, -0.5),
        (vx1, -0.5),
        (vx1, VAULT_RISE - vc),
        (vx1 - vc, VAULT_RISE),
        (vx0 + vc, VAULT_RISE),
        (vx0, VAULT_RISE - vc),
    ]
    vault_hy = chy - VAULT_END_WALL               # 28.90 (3.0 mm solid anchor pad at each Y end)
    caddy = caddy - extrude_xz(vault_xz, -vault_hy, +vault_hy)
    return caddy


# ---------------------------------------------------------------------------
# Lid geometry (print orientation: upside down, top face on bed at Z = 0)
# ---------------------------------------------------------------------------

def _build_stepped_tab(sign_y: float) -> m3d.Manifold:
    hy = BOX_WIDTH / 2.0                          # 35.2
    tab_base_z = LID_TOP_CHAMFER                  # 0.6
    skirt_top_z = LID_PLATE + RIM_HEIGHT          # 5.2 (bottom edge of 4.0 mm skirt when closed)
    tab_top_z = LID_PLATE + TAB_HANG              # 40.2
    tr = TAB_CORNER_R                             # 3.0 (tip corner radius)
    rr = TAB_ROOT_R                               # 2.0 (root fillet radius at skirt junction)

    z_step_lo = CLOSED_HEIGHT - (LOWER_TOP_Z + WALL_STEP)  # 29.7
    z_step_hi = CLOSED_HEIGHT - LOWER_TOP_Z                # 30.7

    ht_root = TAB_WIDTH_TOP / 2.0                 # 10.8 (nominal inner half-width below fillet)
    ht_tip = TAB_WIDTH_TIP / 2.0                  # 10.6 (tapered inner tip half-width)
    # Taper starts smoothly below the R2 root fillet (Z_print = skirt_top_z + rr = 7.2)
    z_taper_start = skirt_top_z + rr              # 7.2
    frac_arc = (tab_top_z - tr - z_taper_start) / (tab_top_z - z_taper_start)

    def _tab_ring(dx: float) -> list[tuple[float, float]]:
        hr = ht_root + dx
        ht = ht_tip + dx
        hx_arc = hr + (ht - hr) * frac_arc
        return (
            [(hr + rr, tab_base_z), (hr + rr, skirt_top_z)]
            + arc_points(hr + rr, z_taper_start, rr, -math.pi / 2.0, -math.pi)
            + arc_points(hx_arc - tr, tab_top_z - tr, tr, 0.0, math.pi / 2.0)
            + arc_points(-(hx_arc - tr), tab_top_z - tr, tr, math.pi / 2.0, math.pi)
            + arc_points(-(hr + rr), z_taper_start, rr, 0.0, -math.pi / 2.0)
            + [(-(hr + rr), skirt_top_z), (-(hr + rr), tab_base_z)]
        )

    # Parallel offset by TAB_CLEARANCE_TOP along the 45° bevel gives exact 0.20 mm perpendicular
    # clearance on both the diagonal dust-seal bevel AND the inner/outer flat lands.
    y_shift = TAB_CLEARANCE_TOP * (math.sqrt(2.0) - 1.0)
    y_ch_out = hy - NOTCH_CHAMFER_OUTER_LAND + y_shift    # 34.683 (0.52 mm outer flat land)
    y_ch_in = y_ch_out - NOTCH_CHAMFER_DEPTH              # 33.683 (0.48 mm lower / 1.48 mm upper inner land)

    ring_in = _tab_ring(0.0)
    ring_out = _tab_ring(NOTCH_CHAMFER_DEPTH)
    tab_cap = (0.0, skirt_top_z - 0.2)

    if sign_y > 0:
        tab_xz = loft_xz_along_y([
            (hy - TAB_THICK_ROOT - 1.0, ring_in),
            (y_ch_in, ring_in),
            (y_ch_out, ring_out),
            (hy + 1.0, ring_out),
        ], tab_cap)
    else:
        tab_xz = loft_xz_along_y([
            (-hy - 1.0, ring_out),
            (-y_ch_out, ring_out),
            (-y_ch_in, ring_in),
            (-hy + TAB_THICK_ROOT + 1.0, ring_in),
        ], tab_cap)

    root_bevel_h = (TAB_THICK_ROOT - TAB_THICK_UPPER) * math.tan(math.radians(TAB_ROOT_BEVEL_DEG))
    z_root_bevel_top = LID_PLATE + root_bevel_h   # 2.932 mm (closed Z = 42.47 mm, clears 42.2 mm deck!)

    max_hx = ht_root + NOTCH_CHAMFER_DEPTH + rr
    if sign_y > 0:
        yz_poly = [
            (hy, tab_base_z),
            (hy, tab_top_z + 1.0),
            (hy - TAB_THICK_TIP, tab_top_z + 1.0),
            (hy - TAB_THICK_TIP, z_step_hi),
            (hy - TAB_THICK_UPPER, z_step_lo),
            (hy - TAB_THICK_UPPER, z_root_bevel_top),
            (hy - TAB_THICK_ROOT, LID_PLATE),
            (hy - TAB_THICK_ROOT, tab_base_z),
        ]
    else:
        yz_poly = [
            (-hy, tab_base_z),
            (-hy + TAB_THICK_ROOT, tab_base_z),
            (-hy + TAB_THICK_ROOT, LID_PLATE),
            (-hy + TAB_THICK_UPPER, z_root_bevel_top),
            (-hy + TAB_THICK_UPPER, z_step_lo),
            (-hy + TAB_THICK_TIP, z_step_hi),
            (-hy + TAB_THICK_TIP, tab_top_z + 1.0),
            (-hy, tab_top_z + 1.0),
        ]
    tab_yz = extrude_yz(yz_poly, -max_hx - 1.0, max_hx + 1.0)
    return tab_xz ^ tab_yz


def build_lid() -> m3d.Manifold:
    hx = BOX_LEN / 2.0                    # 62.6
    hy = BOX_WIDTH / 2.0                  # 35.2
    skirt_top_z = LID_PLATE + RIM_HEIGHT  # 4.2

    outer_shell = loft_rings([
        (0.0, rounded_rect_ring(
            -hx + LID_TOP_CHAMFER, hx - LID_TOP_CHAMFER,
            -hy + LID_TOP_CHAMFER, hy - LID_TOP_CHAMFER,
            OUTER_CORNER_R - LID_TOP_CHAMFER,
        )),
        (LID_TOP_CHAMFER, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
        (skirt_top_z, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
    ])

    cavity_rings: list[tuple[float, np.ndarray]] = []
    for i in range(FILLET_STEPS + 1):
        phi = (math.pi / 2.0) * (i / FILLET_STEPS)
        z = LID_PLATE + LID_ROOT_FILLET * (1.0 - math.cos(phi))
        f_off = LID_ROOT_FILLET * (1.0 - math.sin(phi))
        inset_x = SKIRT_THICK_SHORT + f_off
        inset_y = SKIRT_THICK_LONG + f_off
        cavity_rings.append((
            z,
            rounded_rect_ring(
                -hx + inset_x, hx - inset_x,
                -hy + inset_y, hy - inset_y,
                OUTER_CORNER_R - inset_y,
            ),
        ))
    cavity_rings.append((
        skirt_top_z + 1.0,
        rounded_rect_ring(
            -hx + SKIRT_THICK_SHORT, hx - SKIRT_THICK_SHORT,
            -hy + SKIRT_THICK_LONG, hy - SKIRT_THICK_LONG,
            OUTER_CORNER_R - SKIRT_THICK_LONG,
        ),
    ))
    cavity = loft_rings(cavity_rings)
    lid = outer_shell - cavity

    inner_y = hy - SKIRT_THICK_LONG
    deep_y = inner_y + RECESS_DEPTH
    overshoot = 0.25

    rz_top = skirt_top_z - RECESS_LIP
    rz_hi = skirt_top_z - RECESS_FULL_LO
    rz_lo = skirt_top_z - RECESS_FULL_HI
    rz_bot = skirt_top_z - RECESS_TOP

    recess_pos_y_poly = [
        (inner_y - overshoot, rz_bot),
        (inner_y, rz_bot),
        (deep_y, rz_lo),
        (deep_y, rz_hi),
        (inner_y, rz_top),
        (inner_y - overshoot, rz_top),
    ]
    recess_neg_y_poly = [
        (-inner_y + overshoot, rz_top),
        (-inner_y, rz_top),
        (-deep_y, rz_hi),
        (-deep_y, rz_lo),
        (-inner_y, rz_bot),
        (-inner_y + overshoot, rz_bot),
    ]

    recesses = []
    for cx in (-SNAP_X_OFFSET, +SNAP_X_OFFSET):
        x0, x1 = cx - RECESS_LEN / 2.0, cx + RECESS_LEN / 2.0
        recesses.append(extrude_yz(recess_pos_y_poly, x0, x1))
        recesses.append(extrude_yz(recess_neg_y_poly, x0, x1))

    lid = lid - m3d.Manifold.batch_boolean(recesses, m3d.OpType.Add)
    lid = lid + _build_stepped_tab(+1.0) + _build_stepped_tab(-1.0)
    return lid


def build_plate(box: m3d.Manifold, caddy: m3d.Manifold, lid: m3d.Manifold) -> m3d.Manifold:
    """Arrange box, lid, and vaulted mini-caddy flat on one Z = 0 build plate (~162 x 149 mm)."""
    y_shift = (BOX_WIDTH + PLATE_GAP) / 2.0
    caddy_x = (BOX_LEN / 2.0) + PLATE_GAP + (CADDY_LEN / 2.0)
    return (
        box.translate([0.0, -y_shift, 0.0])
        + lid.translate([0.0, +y_shift, 0.0])
        + caddy.translate([caddy_x, -y_shift, 0.0])
    )


# ---------------------------------------------------------------------------
# Binary STL export & verification
# ---------------------------------------------------------------------------

def write_binary_stl(manifold: m3d.Manifold, path: Path, header_text: str = "") -> None:
    mesh = manifold.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float32)
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)

    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]

    normals = np.cross(v1 - v0, v2 - v0)
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    safe = np.where(lengths > 0, lengths, 1.0)
    normals = (normals / safe).astype(np.float32)

    dtype = np.dtype([
        ("normal", "<f4", (3,)),
        ("v0", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("attr", "<u2"),
    ])
    records = np.zeros(len(tris), dtype=dtype)
    records["normal"] = normals
    records["v0"] = v0
    records["v1"] = v1
    records["v2"] = v2

    header = header_text.encode("ascii", errors="replace")[:80].ljust(80, b"\x00")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        f.write(records.tobytes())


def print_stats(name: str, solid: m3d.Manifold, pla_density_g_cm3: float = 1.24) -> None:
    bb = solid.bounding_box()
    size = (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2])
    vol_mm3 = solid.volume()
    weight_g = (vol_mm3 / 1000.0) * pla_density_g_cm3
    print(
        f"{name:16s} | status={solid.status().name:7s} "
        f"| tris={solid.num_tri():6d} | genus={solid.genus():2d} "
        f"| size={size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm "
        f"| z=[{bb[2]:.2f}, {bb[5]:.2f}] "
        f"| vol={vol_mm3 / 1000.0:.2f} cm3 (~{weight_g:.1f} g PLA)"
    )


def verify_assembly(box: m3d.Manifold, caddy: m3d.Manifold, lid: m3d.Manifold) -> None:
    """Verify full closed assembly, vertical insertion of caddy, and contents fit."""
    caddy_cx = (CADDY_X0 + CADDY_X1) / 2.0
    caddy_seated = caddy.translate([caddy_cx, 0.0, LOWER_TOP_Z])
    lid_closed = lid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, CLOSED_HEIGHT])

    closed = box + caddy_seated + lid_closed
    bb = closed.bounding_box()
    closed_size = (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2])

    lid_lifted = lid_closed.translate([0.0, 0.0, 0.001])
    caddy_lifted = caddy_seated.translate([0.0, 0.0, 0.001])
    ov_box_lid = (box ^ lid_lifted).volume()
    ov_box_caddy = (box ^ caddy_lifted).volume()
    ov_caddy_lid = (caddy_seated ^ lid_lifted).volume()
    ov_lid_180 = (box ^ lid_lifted.rotate([0.0, 0.0, 180.0])).volume()

    # Verify caddy slides cleanly straight up out of the 3 mm upper ring & guide slots
    for dz in (5.0, 12.0, 20.0, 28.0):
        ov_slide = (box ^ caddy_seated.translate([0.0, 0.0, dz])).volume()
        assert ov_slide == 0.0, f"Caddy snag during vertical removal at dz={dz}: {ov_slide}"

    # Verify chamfered lid tabs slide straight up through box notches once clear of the 4 mm rim
    for dz in (5.0, 15.0, 25.0, 35.0):
        ov_lid_pull = (box ^ lid_closed.translate([0.0, 0.0, dz])).volume()
        assert ov_lid_pull == 0.0, f"Lid tab snag during vertical removal at dz={dz}: {ov_lid_pull}"

    print(
        f"closed assembly  | size={closed_size[0]:.2f} x {closed_size[1]:.2f} x {closed_size[2]:.2f} mm "
        f"| ov(box,lid)={ov_box_lid:.6f} | ov(box,caddy)={ov_box_caddy:.6f} | ov(caddy,lid)={ov_caddy_lid:.6f}"
    )
    assert ov_box_lid == 0.0, f"Box-lid overlap: {ov_box_lid}"
    assert ov_box_caddy == 0.0, f"Box-caddy overlap: {ov_box_caddy}"
    assert ov_caddy_lid == 0.0, f"Caddy-lid overlap: {ov_caddy_lid}"
    assert ov_lid_180 == 0.0, f"Rotated lid overlap: {ov_lid_180}"

    # Verify exact usable T-token cavity volume
    tp_x0 = (-BOX_LEN / 2.0 + WALL) + HOLDER_LEN + LOWER_DIVIDER
    tp_x1 = BOX_LEN / 2.0 - WALL
    probe = m3d.Manifold.cube([tp_x1 - tp_x0, LOWER_POCKET_WIDTH, LOWER_DEPTH + VAULT_RISE]).translate(
        [tp_x0, -LOWER_POCKET_WIDTH / 2.0, FLOOR]
    )
    t_cavity = probe - box - caddy_seated
    t_vol = t_cavity.volume()
    fill_20 = (20 * 405.0) / t_vol * 100.0
    print(f"T-token cavity   | usable={t_vol:.0f} mm3 | 20 tokens={fill_20:.1f}% fill")

    # Verify poker card deck (88.9 x 62.5 x 29 mm, R3.0 corners) fits cleanly in 89.0 mm bay
    card_bay_clear = (CADDY_X0 - CARD_STOP_BUMP_PROUD) - (-BOX_LEN / 2.0 + WALL)  # 89.00 mm exact
    assert abs(card_bay_clear - 89.0) < 1e-6, f"Unexpected card bay length: {card_bay_clear}"
    dx_center = (-BOX_LEN / 2.0 + WALL) + card_bay_clear / 2.0
    deck = loft_rings([
        (FLOOR + 12.0, rounded_rect_ring(dx_center - 44.45, dx_center + 44.45, -31.25, 31.25, 3.0)),
        (FLOOR + 12.0 + 29.0, rounded_rect_ring(dx_center - 44.45, dx_center + 44.45, -31.25, 31.25, 3.0)),
    ])
    ov_deck = (closed ^ deck).volume()
    deck_gap = closed.min_gap(deck, 2.0)
    assert ov_deck == 0.0, f"Card deck collision: {ov_deck} mm3"

    # Verify 11 round tokens (Ø25 x 34.0 mm) in horizontal caddy cradle fit cleanly
    cz = LOWER_TOP_Z + CADDY_BASE_THICK + ROUND_TOKEN_CRADLE_R
    tokens_cyl = (
        m3d.Manifold.cylinder(34.0, 12.5, 12.5, circular_segments=64, center=True)
        .rotate([90.0, 0.0, 0.0])
        .translate([caddy_cx, 0.0, cz])
    )
    ov_tokens = (closed ^ tokens_cyl).volume()
    tokens_gap = closed.min_gap(tokens_cyl, 2.0)
    assert ov_tokens == 0.0, f"Round token stack collision: {ov_tokens} mm3"

    # Verify lower holders (100 x 66 x 12 mm) clear lid tabs and caddy
    hp_cx = (-BOX_LEN / 2.0 + WALL) + HOLDER_LEN / 2.0
    holders = m3d.Manifold.cube([100.0, 66.0, 12.0], center=True).translate([hp_cx, 0.0, FLOOR + 6.0])
    assert (lid_closed ^ holders).volume() == 0.0
    assert (caddy_seated ^ holders).volume() == 0.0

    print(
        f"contents fit     | poker deck (88.9x62.5x29 in {card_bay_clear:.1f}mm bay) gap={deck_gap:.3f} mm (OK) "
        f"| round tokens (Ø25x34) gap={tokens_gap:.3f} mm (OK) "
        f"| caddy slide-out clear (OK)"
    )


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    out_dir = Path(args[0]) if args else Path(__file__).resolve().parent

    box = build_box()
    caddy = build_caddy()
    lid = build_lid()
    plate = build_plate(box, caddy, lid)

    print_stats("box", box)
    print_stats("caddy", caddy)
    print_stats("lid", lid)
    print_stats("box_caddy_lid", plate)
    verify_assembly(box, caddy, lid)

    write_binary_stl(box, out_dir / "box.stl", "Hanabi compact box 123.2x70.4x45.0 (print orientation)")
    write_binary_stl(caddy, out_dir / "caddy.stl", "Hanabi vaulted mini token caddy w/ guide tongues")
    write_binary_stl(lid, out_dir / "lid.stl", "Hanabi lid with stepped 3->2mm tabs (upside down)")
    write_binary_stl(plate, out_dir / "box_caddy_lid.stl", "Hanabi box, vaulted caddy, and lid on one plate")

    print(f"Wrote STLs to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
