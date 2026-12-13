#!/usr/bin/env python3
"""Parametric STL generator for the Hanabi card holder (v3), per design.md.

Three printed parts on mirrored sliding 45° wedge joints, plus clue tokens:
  - card_holder_base_v3_foot<F>.stl : base, upright (two slots, guard slot tilted, 4 token pockets)
  - card_holder_backdrop_v3.stl     : backdrop, flat on its front face
  - card_holder_guard_v3.stl        : front guard, flat on its card-side face (4 windows)
  - card_holder_v3_plate.stl        : all three parts on one build plate
  - card_holder_tokens.stl          : 4 I tokens, lying flat
  - card_holder_t_tokens.stl        : 4 T tokens, standing on the T face

Coordinates (assembled): X along the holder (0..100, end stop at X = 100, open end at X = 0),
Y front/back (0 = backdrop slot rear, -Y toward the owner, +Y toward the other players), Z up
(table at Z = 0, base top at Z = 4).

Usage:
  .venv/bin/python card_holder/card_holder.py [out_dir]
"""

from __future__ import annotations

import math
import struct
import sys
from pathlib import Path
from typing import Iterable, Sequence

import manifold3d as m3d
import numpy as np

# ---------------------------------------------------------------------------
# Parameters (mm)
# ---------------------------------------------------------------------------

LENGTH = 100.0                 # holder length (X)
BASE_TOP = 4.0                 # base height
V3_BASE_DEPTH = 33.0           # total base depth (Y); rear foot takes what the guard slot leaves

# Backdrop / wedge tail (seated, assembled frame)
V3_PLATE = 1.0                 # plate thickness (1.0 or 1.5)
TAIL_Y0 = 1.2                  # tail rear (tip) Y
TAIL_W = 4.0                   # tail width at the bottom -> front face at Y = 5.2
TAIL_Z0 = 1.5                  # tail bottom Z
TAIL_TIP_H = 0.4               # vertical tip at the tail's rear-bottom corner
BACKDROP_HEIGHT = 27.0         # part height incl. tail -> top at Z = 28.5
PLATE_FILLET = 0.5             # plate -> 45° face inside-corner fillet
TOP_EDGE_R = 0.45              # rounding of both top edges (backdrop and guard)
TOP_CORNER_R = 3.0             # top corners seen from the front

# Joint clearances (seated)
V3_SEATED_CLEAR = 0.0          # backdrop 45° face (line-to-line)
GUARD_SEATED_CLEAR = 0.1       # guard 45° face
V3_FRONT_CLEAR = 0.1           # flat face
V3_BOTTOM_CLEAR = 0.05         # tail bottom
V3_TIP_CLEAR = 0.2             # vertical rear tip (never bears)
V3_TAPER = 0.3                 # 45° face moves this much (normal to the face) from open end to end stop
END_STOP = 2.0                 # wall closing the slots at X = LENGTH
LEAD_IN = 0.3                  # chamfer at the slot entrance and the tail's leading end
END_STOP_GAP_Z = 0.05          # tail is cut away below BASE_TOP + this over the end stop

# Card channel
SLOT_WALL = 1.1                # wall between each slot and the channel (at the base top)
CHANNEL_W = 4.0
CHANNEL_FLOOR = 1.0
CHANNEL_FILLET = 0.3
CHANNEL_TOP_R = 0.4            # channel-side top edges of both channel walls
BASE_EDGE_R = 0.8              # foot rear top edge and base front top edge
FRONT_SOLID_MIN = 1.0          # material in front of the guard slot

# Front guard
GUARD_PART_HEIGHT = 26.0       # part height incl. tail -> top 27.5 above the table (untilted)
GUARD_TILT_DEG: float | None = None  # None -> solve so the guard top just touches the front card
GUARD_TOUCH_STACK = 1.5        # hand thickness used by the solver (5 unsleeved cards; 3.0 for sleeves)
GUARD_WINDOWS = 4
GUARD_POST = 1.5
GUARD_WINDOW_Z = (8.0, 23.0)   # untilted part frame, above the table
GUARD_WINDOW_R = 1.0

# Clue-token pockets (in the rear foot)
TOKEN_SLOTS = 4
TOKEN_L = 10.0
TOKEN_T = 3.0
TOKEN_H = 10.0
TOKEN_CHAMFER = 0.5
TOKEN_CLEAR = 0.2              # per side
TOKEN_SLOT_DEPTH = 3.0
TOKEN_SLOT_CHAMFER = 0.5
TOKEN_COUNT = 4
T_TOKEN_H = 10.0
T_TOKEN_STEM = 5.0             # stem reaches this far from the token centre
T_TOKEN_COUNT = 4

PLATE_GAP = 6.0                # gap between parts on the combined plate
ARC_SEG = 16                   # segments per 90° of arc
PLA_DENSITY = 1.24             # g/cm³

# Derived positions
TAIL_YF = TAIL_Y0 + TAIL_W                          # 5.2 backdrop front face
PLATE_YR = TAIL_YF - V3_PLATE                       # 4.2 backdrop rear face
WEDGE_Z0 = TAIL_Z0 + TAIL_TIP_H                     # 1.9 bottom of the 45° face
PLATE_Z0 = WEDGE_Z0 + (PLATE_YR - TAIL_Y0)          # 4.9 where the 45° face meets the plate
BACKDROP_TOP = TAIL_Z0 + BACKDROP_HEIGHT            # 28.5
GUARD_TOP = TAIL_Z0 + GUARD_PART_HEIGHT             # 27.5 (untilted)
CHANNEL_Y0 = TAIL_YF + V3_FRONT_CLEAR + SLOT_WALL   # 6.4
CHANNEL_Y1 = CHANNEL_Y0 + CHANNEL_W                 # 10.4
GUARD_FACE_Y = CHANNEL_Y1 + SLOT_WALL + V3_FRONT_CLEAR  # 11.6 guard card-side face at the base top
GUARD_MIRROR = TAIL_YF + GUARD_FACE_Y               # y' = GUARD_MIRROR - y maps backdrop -> guard
PIVOT = (GUARD_FACE_Y, BASE_TOP)                    # guard tilt axis (parallel to X)
SLOT_X1 = LENGTH - END_STOP                         # slots run X = 0 .. 98

Poly = list[tuple[float, float]]


# ---------------------------------------------------------------------------
# 2D helpers
# ---------------------------------------------------------------------------

def arc(cx: float, cy: float, r: float, a0: float, a1: float, n: int = ARC_SEG) -> Poly:
    """Points on an arc from angle a0 to a1 (degrees), inclusive."""
    return [
        (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        for a in np.linspace(a0, a1, n + 1)
    ]


def area2(poly: Poly) -> float:
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly)))


def ccw(poly: Poly) -> Poly:
    return poly if area2(poly) >= 0 else list(reversed(poly))


def offset_convex(poly: Poly, d: float) -> Poly:
    """Offset a convex polygon outward by d (negative = inward), keeping the vertex count."""
    p = ccw(poly)
    n = len(p)
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L  # outward normal for CCW
        lines.append((x0 + nx * d, y0 + ny * d, x1 - x0, y1 - y0))
    out = []
    for i in range(n):
        ax, ay, adx, ady = lines[i - 1]
        bx, by, bdx, bdy = lines[i]
        den = adx * bdy - ady * bdx
        t = ((bx - ax) * bdy - (by - ay) * bdx) / den
        out.append((ax + adx * t, ay + ady * t))
    return out


def rot2(pt: tuple[float, float], deg: float, about: tuple[float, float]) -> tuple[float, float]:
    """Rotate (y, z) CCW by deg about a point (positive tilts 'up' toward -Y)."""
    a = math.radians(deg)
    y, z = pt[0] - about[0], pt[1] - about[1]
    return (about[0] + y * math.cos(a) - z * math.sin(a), about[1] + y * math.sin(a) + z * math.cos(a))


# ---------------------------------------------------------------------------
# 3D helpers
# ---------------------------------------------------------------------------

_YZX_TO_XYZ = np.array([[0.0, 0.0, 1.0, 0.0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]])


def extrude_x(poly_yz: Poly, x0: float, x1: float) -> m3d.Manifold:
    """Extrude a Y-Z polygon along X from x0 to x1."""
    cs = m3d.CrossSection([ccw(poly_yz)])
    return cs.extrude(x1 - x0).transform(_YZX_TO_XYZ).translate([x0, 0.0, 0.0])


def extrude_z(poly_xy: Poly, z0: float, z1: float) -> m3d.Manifold:
    return m3d.CrossSection([ccw(poly_xy)]).extrude(z1 - z0).translate([0.0, 0.0, z0])


def hull_x(sections: Sequence[tuple[float, Poly]]) -> m3d.Manifold:
    """Convex hull of convex Y-Z sections placed at given X positions."""
    pts = [(x, y, z) for x, poly in sections for y, z in poly]
    return m3d.Manifold.hull_points(np.asarray(pts, dtype=np.float64))


def box(x0, x1, y0, y1, z0, z1) -> m3d.Manifold:
    return m3d.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def loft_y(rings: Sequence[tuple[float, Poly]]) -> m3d.Manifold:
    """Loft convex X-Z rings (same vertex count) along increasing Y; caps fan from the centroid."""
    n = len(rings[0][1])
    verts: list[tuple[float, float, float]] = []
    for y, ring in rings:
        assert len(ring) == n
        verts += [(x, y, z) for x, z in ring]
    tris = []
    for k in range(len(rings) - 1):
        b0, b1 = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            tris += [(b0 + i, b1 + j, b0 + j), (b0 + i, b1 + i, b1 + j)]
    for cap, flip in ((0, False), (len(rings) - 1, True)):
        y, ring = rings[cap]
        c = len(verts)
        verts.append((sum(p[0] for p in ring) / n, y, sum(p[1] for p in ring) / n))
        base = cap * n
        for i in range(n):
            j = (i + 1) % n
            tris.append((c, base + j, base + i) if flip else (c, base + i, base + j))
    v = np.asarray(verts, dtype=np.float32)
    t = np.asarray(tris, dtype=np.uint32)
    solid = m3d.Manifold(m3d.Mesh(vert_properties=v, tri_verts=t))
    if solid.status() != m3d.Error.NoError or solid.volume() <= 0:
        solid = m3d.Manifold(m3d.Mesh(vert_properties=v, tri_verts=t[:, ::-1].copy()))
    assert solid.status() == m3d.Error.NoError and solid.volume() > 0, "loft failed"
    return solid


def rotate_about_x(solid: m3d.Manifold, deg: float, about: tuple[float, float]) -> m3d.Manifold:
    return solid.translate([0.0, -about[0], -about[1]]).rotate([deg, 0.0, 0.0]).translate([0.0, about[0], about[1]])


# ---------------------------------------------------------------------------
# Guard tilt ("just touch")
# ---------------------------------------------------------------------------

def solve_card_lean(stack: float) -> float:
    """Lean (deg) of the front card: hand bottom against the channel front wall, rear face on the backdrop top."""
    by, bz = CHANNEL_Y1, CHANNEL_FLOOR
    py, pz = TAIL_YF, BACKDROP_TOP - TOP_EDGE_R
    lo, hi = 0.0, 45.0
    for _ in range(80):
        phi = (lo + hi) / 2
        a = math.radians(phi)
        # distance of the backdrop top behind the front card's front face
        d = -(py - by) * math.cos(a) - (pz - bz) * math.sin(a)
        if d > stack:
            lo = phi
        else:
            hi = phi
    return (lo + hi) / 2


def solve_guard_tilt(stack: float) -> tuple[float, float]:
    phi = math.radians(solve_card_lean(stack))
    by, bz = CHANNEL_Y1, CHANNEL_FLOOR
    reach = GUARD_TOP - BASE_TOP - TOP_EDGE_R  # contact on the rounded top edge
    lo, hi = 0.0, 45.0
    for _ in range(80):
        th = (lo + hi) / 2
        gy = PIVOT[0] - reach * math.sin(math.radians(th))
        gz = PIVOT[1] + reach * math.cos(math.radians(th))
        # > 0 when the guard top is still in front of the front card
        d = (gy - by) * math.cos(phi) + (gz - bz) * math.sin(phi)
        if d > 0:
            lo = th
        else:
            hi = th
    return (lo + hi) / 2, math.degrees(phi)


# ---------------------------------------------------------------------------
# Backdrop / guard
# ---------------------------------------------------------------------------

def tail_section() -> Poly:
    """Convex wedge tail (Y-Z), from the tail bottom up to where the 45° face meets the plate."""
    return [
        (TAIL_Y0, TAIL_Z0),
        (TAIL_YF, TAIL_Z0),
        (TAIL_YF, PLATE_Z0),
        (PLATE_YR, PLATE_Z0),
        (TAIL_Y0, WEDGE_Z0),
    ]


def fillet_section() -> Poly:
    """Material filling the 135° inside corner between the plate rear face and the 45° face."""
    r = PLATE_FILLET
    cy = PLATE_YR - r
    cz = cy + (WEDGE_Z0 - TAIL_Y0) + r * math.sqrt(2.0)
    # arc from the tangent point on the 45° face (angle -45°) to the plate face (angle 0°)
    return [(PLATE_YR, PLATE_Z0)] + arc(cy, cz, r, -45.0, 0.0, 8)


def plate_body(top: float) -> m3d.Manifold:
    """Plate Y = PLATE_YR..TAIL_YF with R TOP_EDGE_R on both top edges and R TOP_CORNER_R top corners."""
    zb = (BASE_TOP + END_STOP_GAP_Z + PLATE_Z0) / 2  # starts inside the tail, above the end stop
    R, r = TOP_CORNER_R, TOP_EDGE_R
    zc = top - R
    t = TAIL_YF - PLATE_YR
    n_round = 8
    ys = [PLATE_YR + r - r * math.cos(math.radians(a)) for a in np.linspace(90, 0, n_round + 1)]
    ys = sorted(set([PLATE_YR] + ys + [TAIL_YF - (y - PLATE_YR) for y in ys] + [TAIL_YF]))
    rings = []
    for y in ys:
        u = min(y - PLATE_YR, TAIL_YF - y)
        u = max(0.0, min(u, t / 2))
        dlt = r - math.sqrt(max(0.0, r * r - (r - u) ** 2)) if u < r else 0.0
        ring = [(0.0, zb), (LENGTH, zb)]
        for a in np.linspace(0, 90, 2 * ARC_SEG + 1):
            rr = R - dlt * math.sin(math.radians(a))
            ring.append((LENGTH - R + rr * math.cos(math.radians(a)), zc + rr * math.sin(math.radians(a))))
        for a in np.linspace(90, 180, 2 * ARC_SEG + 1):
            rr = R - dlt * math.sin(math.radians(a))
            ring.append((R + rr * math.cos(math.radians(a)), zc + rr * math.sin(math.radians(a))))
        rings.append((y, ring))
    return loft_y(rings)


def build_backdrop_like(top: float) -> m3d.Manifold:
    """Backdrop-shaped part in the backdrop's seated position (front face at Y = TAIL_YF)."""
    sec = tail_section()
    inset = offset_convex(sec, -LEAD_IN)
    tail = hull_x([(0.0, sec), (SLOT_X1 - LEAD_IN, sec), (SLOT_X1, inset)])
    upper = [(TAIL_Y0 + (BASE_TOP + END_STOP_GAP_Z - WEDGE_Z0), BASE_TOP + END_STOP_GAP_Z),
             (TAIL_YF, BASE_TOP + END_STOP_GAP_Z), (TAIL_YF, PLATE_Z0), (PLATE_YR, PLATE_Z0)]
    tail_over_stop = extrude_x(upper, SLOT_X1 - 1.0, LENGTH)
    fillet = extrude_x(fillet_section(), 0.0, LENGTH)
    return m3d.Manifold.batch_boolean([tail, tail_over_stop, fillet, plate_body(top)], m3d.OpType.Add)


def build_backdrop() -> m3d.Manifold:
    return build_backdrop_like(BACKDROP_TOP)


def build_guard_untilted() -> m3d.Manifold:
    """Guard in its untilted seated frame: card-side face at Y = GUARD_FACE_Y, 45° face toward +Y."""
    g = build_backdrop_like(GUARD_TOP)
    pitch = (LENGTH - GUARD_POST) / GUARD_WINDOWS
    win_w = pitch - GUARD_POST
    z0, z1 = GUARD_WINDOW_Z
    cutters = []
    for i in range(GUARD_WINDOWS):
        x0 = GUARD_POST + i * pitch
        rr = GUARD_WINDOW_R
        outline = (arc(x0 + win_w - rr, z0 + rr, rr, -90, 0, 6) + arc(x0 + win_w - rr, z1 - rr, rr, 0, 90, 6)
                   + arc(x0 + rr, z1 - rr, rr, 90, 180, 6) + arc(x0 + rr, z0 + rr, rr, 180, 270, 6))
        cutters.append(m3d.CrossSection([ccw([(x, -z) for x, z in outline])])
                       .extrude(10.0).rotate([-90.0, 0.0, 0.0]).translate([0.0, PLATE_YR - 4.0, 0.0]))
    g = g - m3d.Manifold.batch_boolean(cutters, m3d.OpType.Add)
    return g.mirror([0.0, 1.0, 0.0]).translate([0.0, GUARD_MIRROR, 0.0])


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------

def slot_section(seated_clear: float, extra: float = 0.0) -> Poly:
    """Backdrop slot (Y-Z), convex. `extra` = additional normal offset of the 45° face (taper)."""
    h = (seated_clear + extra) * math.sqrt(2.0)
    y_rear = TAIL_Y0 - V3_TIP_CLEAR
    z_bot = TAIL_Z0 - V3_BOTTOM_CLEAR
    z_top = BASE_TOP + 1.0
    y45 = lambda z: TAIL_Y0 + (z - WEDGE_Z0) - h  # noqa: E731
    z_tip = WEDGE_Z0 + (y_rear - TAIL_Y0) + h
    yf = TAIL_YF + V3_FRONT_CLEAR
    return [(y_rear, z_bot), (yf, z_bot), (yf, z_top), (y45(z_top), z_top), (y_rear, z_tip)]


def slot_cutter(seated_clear: float) -> m3d.Manifold:
    """Tapered slot along X with a lead-in at the open end (X = 0) and an end stop at X = SLOT_X1."""
    at_open = slot_section(seated_clear, V3_TAPER)
    at_lead = slot_section(seated_clear, V3_TAPER * (1 - LEAD_IN / SLOT_X1))
    at_stop = slot_section(seated_clear, 0.0)
    entrance = hull_x([(-1.0, offset_convex(at_open, LEAD_IN)), (0.0, offset_convex(at_open, LEAD_IN)),
                       (LEAD_IN, at_lead)])
    main = hull_x([(LEAD_IN, at_lead), (SLOT_X1, at_stop)])
    return entrance + main


def guard_slot_points(tilt: float) -> list[tuple[float, float]]:
    return [rot2((GUARD_MIRROR - y, z), tilt, PIVOT) for y, z in slot_section(GUARD_SEATED_CLEAR)]


def base_extent(tilt: float) -> tuple[float, float]:
    front = max(y for y, z in guard_slot_points(tilt) if z <= BASE_TOP + 1e-9) + FRONT_SOLID_MIN
    return front - V3_BASE_DEPTH, front


def base_profile(rear: float, front: float) -> Poly:
    e, cr, cf = BASE_EDGE_R, CHANNEL_TOP_R, CHANNEL_FILLET
    p: Poly = [(rear, 0.0), (front, 0.0)]
    p += arc(front - e, BASE_TOP - e, e, 0, 90)
    p += arc(CHANNEL_Y1 + cr, BASE_TOP - cr, cr, 90, 180)
    p += arc(CHANNEL_Y1 - cf, CHANNEL_FLOOR + cf, cf, 0, -90)
    p += arc(CHANNEL_Y0 + cf, CHANNEL_FLOOR + cf, cf, 270, 180)
    p += arc(CHANNEL_Y0 - cr, BASE_TOP - cr, cr, 0, 90)
    p += arc(rear + e, BASE_TOP - e, e, 90, 180)
    return p


def token_pocket_cutter(cx: float, cy: float) -> m3d.Manifold:
    a = TOKEN_L / 2 + TOKEN_CLEAR
    b = TOKEN_T / 2 + TOKEN_CLEAR
    c = TOKEN_SLOT_CHAMFER
    z0 = BASE_TOP - TOKEN_SLOT_DEPTH
    arms = []
    for hx, hy in ((a, b), (b, a)):
        pts = []
        for (dx, dy, z) in ((hx, hy, z0), (hx, hy, BASE_TOP - c), (hx + c, hy + c, BASE_TOP), (hx + c, hy + c, BASE_TOP + 1)):
            pts += [(cx + sx * dx, cy + sy * dy, z) for sx in (-1, 1) for sy in (-1, 1)]
        arms.append(m3d.Manifold.hull_points(np.asarray(pts, dtype=np.float64)))
    return arms[0] + arms[1]


def token_centres(rear: float) -> list[tuple[float, float]]:
    cy = rear / 2.0  # centred in the foot (rear .. 0)
    pitch = LENGTH / TOKEN_SLOTS
    return [(pitch * (i + 0.5), cy) for i in range(TOKEN_SLOTS)]


def build_base(tilt: float) -> tuple[m3d.Manifold, float, float]:
    rear, front = base_extent(tilt)
    body = extrude_x(base_profile(rear, front), 0.0, LENGTH)
    backdrop_slot = slot_cutter(V3_SEATED_CLEAR)
    guard_slot = rotate_about_x(slot_cutter(GUARD_SEATED_CLEAR).mirror([0.0, 1.0, 0.0])
                                .translate([0.0, GUARD_MIRROR, 0.0]), tilt, PIVOT)
    pockets = [token_pocket_cutter(x, y) for x, y in token_centres(rear)]
    cut = m3d.Manifold.batch_boolean([backdrop_slot, guard_slot] + pockets, m3d.OpType.Add)
    return body - cut, rear, front


# ---------------------------------------------------------------------------
# Tokens
# ---------------------------------------------------------------------------

def chamfered_box(lx: float, ly: float, lz: float, c: float) -> m3d.Manifold:
    """Box centred on the origin with every edge chamfered by c."""
    parts = [m3d.Manifold.cube([lx, ly - 2 * c, lz - 2 * c], center=True),
             m3d.Manifold.cube([lx - 2 * c, ly, lz - 2 * c], center=True),
             m3d.Manifold.cube([lx - 2 * c, ly - 2 * c, lz], center=True)]
    return m3d.Manifold.batch_hull(parts)


def i_token() -> m3d.Manifold:
    """Seated orientation: 10 long (X), 3 thick (Y), 10 tall (Z), bottom at Z = 0."""
    return chamfered_box(TOKEN_L, TOKEN_T, TOKEN_H, TOKEN_CHAMFER).translate([0, 0, TOKEN_H / 2])


def t_token() -> m3d.Manifold:
    """Plan-view T: bar along X (10 x 3), stem toward +Y reaching T_TOKEN_STEM; Z = 0..T_TOKEN_H."""
    c, h = TOKEN_CHAMFER, T_TOKEN_H
    a, b = TOKEN_L / 2, TOKEN_T / 2

    def chamfered_prism(full: Poly, inset: Poly) -> m3d.Manifold:
        pts = [(x, y, z) for x, y in inset for z in (0.0, h)] + [(x, y, z) for x, y in full for z in (c, h - c)]
        return m3d.Manifold.hull_points(np.asarray(pts, dtype=np.float64))

    bar = chamfered_prism([(-a, -b), (a, -b), (a, b), (-a, b)],
                          [(-a + c, -b + c), (a - c, -b + c), (a - c, b - c), (-a + c, b - c)])
    stem = chamfered_prism([(-b, 0), (b, 0), (b, T_TOKEN_STEM), (-b, T_TOKEN_STEM)],
                           [(-b + c, 0), (b - c, 0), (b - c, T_TOKEN_STEM - c), (-b + c, T_TOKEN_STEM - c)])
    return bar + stem


def token_row(token: m3d.Manifold, count: int, gap: float = 3.0) -> m3d.Manifold:
    bb = token.bounding_box()
    w = bb[3] - bb[0]
    t = token.translate([-bb[0], -bb[1], -bb[2]])
    return m3d.Manifold.batch_boolean([t.translate([i * (w + gap), 0, 0]) for i in range(count)], m3d.OpType.Add)


# ---------------------------------------------------------------------------
# Print orientation / plate
# ---------------------------------------------------------------------------

def to_bed(solid: m3d.Manifold) -> m3d.Manifold:
    bb = solid.bounding_box()
    return solid.translate([-bb[0], -bb[1], -bb[2]])


def backdrop_print(backdrop: m3d.Manifold) -> m3d.Manifold:
    return to_bed(backdrop.rotate([-90.0, 0.0, 0.0]))  # front face (+Y) down


def guard_print(guard_untilted: m3d.Manifold) -> m3d.Manifold:
    return to_bed(guard_untilted.rotate([90.0, 0.0, 0.0]))  # card-side face (-Y) down


def build_plate(base_p, backdrop_p, guard_p) -> m3d.Manifold:
    parts, y = [], 0.0
    for p in (backdrop_p, guard_p, base_p):
        bb = p.bounding_box()
        parts.append(p.translate([0.0, y, 0.0]))
        y += (bb[4] - bb[1]) + PLATE_GAP
    return m3d.Manifold.batch_boolean(parts, m3d.OpType.Add)


# ---------------------------------------------------------------------------
# Output and checks
# ---------------------------------------------------------------------------

def write_binary_stl(solid: m3d.Manifold, path: Path, header: str) -> None:
    mesh = solid.to_mesh()
    v = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    t = np.asarray(mesh.tri_verts, dtype=np.int64)
    p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.divide(n, ln, out=np.zeros_like(n), where=ln > 0)
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", 9), ("a", "<u2")])
    rec["n"] = n
    rec["v"] = np.hstack([p0, p1, p2])
    with open(path, "wb") as f:
        f.write(header.encode("ascii", "replace")[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(t)))
        f.write(rec.tobytes())


def stats(name: str, solid: m3d.Manifold) -> None:
    assert solid.status() == m3d.Error.NoError, f"{name}: {solid.status()}"
    bb = solid.bounding_box()
    g = solid.volume() / 1000.0 * PLA_DENSITY
    print(f"{name:<22} {bb[3]-bb[0]:6.2f} x {bb[4]-bb[1]:6.2f} x {bb[5]-bb[2]:5.2f} mm"
          f" | {g:5.2f} g | tris={solid.num_tri():6d} | genus={solid.genus()}")


def overlap(a: m3d.Manifold, b: m3d.Manifold) -> float:
    return (a ^ b).volume()


def verify(base, backdrop, guard_seated, guard_untilted, tilt, rear) -> None:
    tol = 1e-3  # mm³ (line-to-line contact)
    checks = {
        "base ^ backdrop (seated)": overlap(base, backdrop),
        "base ^ guard (seated)": overlap(base, guard_seated),
        "backdrop ^ guard": overlap(backdrop, guard_seated),
    }
    for dx in (5.0, 30.0, 60.0, 97.0):
        checks[f"backdrop slide-out dx={dx:g}"] = overlap(base, backdrop.translate([-dx, 0, 0]))
        g_slid = rotate_about_x(guard_untilted.translate([-dx, 0, 0]), tilt, PIVOT)
        checks[f"guard slide-out dx={dx:g}"] = overlap(base, g_slid)
    # Tokens: I in both arms, T in all 4 directions, sitting on the pocket floor
    z_floor = BASE_TOP - TOKEN_SLOT_DEPTH + 0.001
    for cx, cy in token_centres(rear)[:1]:
        for ang in (0, 90):
            checks[f"I token {ang}°"] = overlap(base, i_token().rotate([0, 0, ang]).translate([cx, cy, z_floor]))
        for ang in (0, 90, 180, 270):
            checks[f"T token {ang}°"] = overlap(base, t_token().rotate([0, 0, ang]).translate([cx, cy, z_floor]))
    for k, v in checks.items():
        status = "OK" if v < tol else "FAIL"
        print(f"  {k:<28} overlap={v:.5f} mm³  {status}")
        assert v < tol, f"{k}: overlap {v}"
    # end stop: backdrop and guard can't go further than seated
    assert overlap(base, backdrop.translate([0.5, 0, 0])) > 0.1, "backdrop end stop missing"
    print("  end stop engages                     OK")


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    out = Path(args[0]) if args else Path(__file__).resolve().parent
    out.mkdir(parents=True, exist_ok=True)

    solved, lean = solve_guard_tilt(GUARD_TOUCH_STACK)
    tilt = GUARD_TILT_DEG if GUARD_TILT_DEG is not None else solved
    print(f"front card lean {lean:.1f}° | guard tilt {tilt:.2f}° (solved {solved:.2f}° for a {GUARD_TOUCH_STACK} mm hand)")

    backdrop = build_backdrop()
    guard_u = build_guard_untilted()
    guard_s = rotate_about_x(guard_u, tilt, PIVOT)
    base, rear, front = build_base(tilt)
    print(f"base Y {rear:.2f} .. {front:.2f} (rear foot {-rear:.2f} mm)")

    base_p = to_bed(base)
    backdrop_p = backdrop_print(backdrop)
    guard_p = guard_print(guard_u)
    plate = build_plate(base_p, backdrop_p, guard_p)
    tokens = token_row(chamfered_box(TOKEN_L, TOKEN_H, TOKEN_T, TOKEN_CHAMFER), TOKEN_COUNT)
    t_tokens = token_row(t_token(), T_TOKEN_COUNT)

    foot_tag = f"{-rear:.2f}".rstrip("0").rstrip(".").replace(".", "p")
    files = [
        (plate, "card_holder_v3_plate.stl", "Hanabi card holder v3: backdrop + guard + base"),
        (base_p, f"card_holder_base_v3_foot{foot_tag}.stl", "Hanabi card holder v3 base (upright)"),
        (backdrop_p, "card_holder_backdrop_v3.stl", "Hanabi card holder v3 backdrop (front face down)"),
        (guard_p, "card_holder_guard_v3.stl", "Hanabi card holder v3 front guard (card side down)"),
        (tokens, "card_holder_tokens.stl", "Hanabi card holder I tokens x4 (flat)"),
        (t_tokens, "card_holder_t_tokens.stl", "Hanabi card holder T tokens x4 (standing)"),
    ]
    print("checks:")
    verify(base, backdrop, guard_s, guard_u, tilt, rear)
    print("parts:")
    for solid, name, header in files:
        stats(name, solid)
        write_binary_stl(solid, out / name, header)
    print(f"assembled holder        {(base.volume() + backdrop.volume() + guard_u.volume()) / 1000 * PLA_DENSITY:.2f} g")
    print(f"Wrote STLs to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
