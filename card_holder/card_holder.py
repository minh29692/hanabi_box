#!/usr/bin/env python3
"""Parametric STL generator for the Hanabi card holder, per design.md.

Three printed parts on tapered sliding wedge joints; four 12 mm d6 act as clue markers:
  - card_holder_base.stl           : base, upright (two 45° slots, guard slot tilted, 4 die pockets)
  - card_holder_base_straight.stl  : base with upright (0°) guard slot reusing the same guard
  - card_holder_backdrop.stl       : backdrop, flat on its front face
  - card_holder_guard.stl          : front guard, flat on its card-side face (4 windows)
  - card_holder_plate.stl          : all three parts (tilted base) on one build plate
  - card_holder_straight_plate.stl : all three parts (straight base) on one build plate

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
GUARD_SEATED_CLEAR = 0.0       # guard wedge face (line-to-line; compensated to 45° in the base)
V3_FRONT_CLEAR = 0.1           # flat face
V3_BOTTOM_CLEAR = 0.05         # tail bottom
V3_TIP_CLEAR = 0.2             # vertical rear tip (never bears)
V3_TAPER = 0.3                 # tail toe and wedge face (tail AND slot) move this far forward (+Y, horizontal)
                               # from the open end (X = 0) to the end stop (X = SLOT_X1)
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
GUARD_PART_HEIGHT = 26.0       # nominal height above TAIL_Z0 -> top 27.5 above the table (untilted)
GUARD_TAIL_DROP = 0.45         # guard tail sits this far deeper than the backdrop tail (keeps >= 1.0 mm floor)
GUARD_TAIL_W = 3.5             # guard tail width at the open end (narrows by V3_TAPER to 3.2 at the end stop)
GUARD_TILT_DEG: float | None = None  # None -> solve so the guard top just touches the front card
GUARD_TOUCH_STACK = 1.5        # hand thickness used by the solver (5 unsleeved cards; 3.0 for sleeves)
GUARD_WINDOWS = 4
GUARD_POST = 1.5
GUARD_WINDOW_Z = (8.0, 23.0)   # untilted part frame, above the table
GUARD_WINDOW_R = 1.0

# Clue-die pockets (in the rear foot)
DIE_SLOTS = 4
DIE_SIZE = 12.0                # standard 12 mm d6
DIE_CLEAR = 0.1                # per side -> 12.2 mm square pocket (was 0.2: dice felt loose)
DIE_POCKET_DEPTH = 3.0         # leaves a 1.0 mm floor under the die
DIE_POCKET_CHAMFER = 0.5       # 45° lead-in around each opening
DIE_SHIFT = 1.0                # pockets moved this far toward the backdrop from the foot centre

PLATE_GAP = 6.0                # gap between parts on the combined plate
CONTACT_MIN = 0.1              # mm³ of overlap per 10 mm window that counts as seated contact (verify)
ARC_SEG = 16                   # segments per 90° of arc
PLA_DENSITY = 1.24             # g/cm³

# Derived positions
TAIL_YF = TAIL_Y0 + TAIL_W                          # 5.2 backdrop front face
PLATE_YR = TAIL_YF - V3_PLATE                       # 4.2 backdrop rear face
WEDGE_Z0 = TAIL_Z0 + TAIL_TIP_H                     # 1.9 bottom of the 45° face
PLATE_Z0 = WEDGE_Z0 + (PLATE_YR - TAIL_Y0)          # 4.9 where the 45° face meets the plate
GUARD_TAIL_Y0 = TAIL_YF - GUARD_TAIL_W              # 1.7 guard tail toe Y in unmirrored frame
GUARD_TAIL_Z0 = TAIL_Z0 - GUARD_TAIL_DROP           # 1.05 guard tail bottom Z (untilted)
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

def guard_wedge_deg(tilt: float) -> float:
    """Guard tail wedge angle (from horizontal, untilted) so the tilted slot face sits at 45° in the base."""
    return 45.0 + tilt


def toe_y(x: float, tail_y0: float = TAIL_Y0) -> float:
    """Tail rear tip Y at position x along the slot; moves forward toward the end stop."""
    return tail_y0 + V3_TAPER * min(max(x, 0.0), SLOT_X1) / SLOT_X1


def plate_junction_z(y_toe: float, tail_z0: float = TAIL_Z0, wedge_deg: float = 45.0) -> float:
    """Z where the wedge face meets the plate rear face, for a given toe position."""
    return (tail_z0 + TAIL_TIP_H) + (PLATE_YR - y_toe) * math.tan(math.radians(wedge_deg))


def tail_section(y_toe: float = TAIL_Y0, tail_z0: float = TAIL_Z0, wedge_deg: float = 45.0) -> Poly:
    """Convex wedge tail (Y-Z), from the tail bottom up to where the wedge face meets the plate."""
    pj = plate_junction_z(y_toe, tail_z0, wedge_deg)
    return [
        (y_toe, tail_z0),
        (TAIL_YF, tail_z0),
        (TAIL_YF, pj),
        (PLATE_YR, pj),
        (y_toe, tail_z0 + TAIL_TIP_H),
    ]


def fillet_section(y_toe: float = TAIL_Y0, tail_z0: float = TAIL_Z0, wedge_deg: float = 45.0) -> Poly:
    """Material filling the inside corner between the plate rear face and the wedge face."""
    r = PLATE_FILLET
    a = math.radians(wedge_deg)
    cy = PLATE_YR - r
    cz = (tail_z0 + TAIL_TIP_H) + (cy - y_toe) * math.tan(a) + r / math.cos(a)
    # arc from the tangent point on the wedge face (angle wedge_deg - 90°) to the plate face (angle 0°)
    return [(PLATE_YR, plate_junction_z(y_toe, tail_z0, wedge_deg))] + arc(cy, cz, r, wedge_deg - 90.0, 0.0, 8)


def tapered_fillet(tail_y0: float = TAIL_Y0, tail_z0: float = TAIL_Z0, wedge_deg: float = 45.0) -> m3d.Manifold:
    """Fillet following the taper. Moving the toe forward by s moves the wedge face down by s*tan(angle)
    along the (fixed) plate face, so the fillet section just translates in Z: extrude and warp linearly in X."""
    dz_taper = V3_TAPER * math.tan(math.radians(wedge_deg))

    def warp(v):
        v[:, 2] -= dz_taper * np.clip(v[:, 0], 0.0, SLOT_X1) / SLOT_X1
        return v

    sec = fillet_section(toe_y(0.0, tail_y0), tail_z0, wedge_deg)
    tapered = extrude_x(sec, 0.0, SLOT_X1).warp_batch(warp)
    over_stop = extrude_x(fillet_section(toe_y(SLOT_X1, tail_y0), tail_z0, wedge_deg), SLOT_X1 - 0.5, LENGTH)
    return tapered + over_stop


def plate_body(top: float, tail_y0: float = TAIL_Y0, tail_z0: float = TAIL_Z0, wedge_deg: float = 45.0) -> m3d.Manifold:
    """Plate Y = PLATE_YR..TAIL_YF with R TOP_EDGE_R on both top edges and R TOP_CORNER_R top corners."""
    # starts inside the tail (whose plate junction is lowest at the end stop), above the end stop wall
    zb = (BASE_TOP + END_STOP_GAP_Z + plate_junction_z(toe_y(SLOT_X1, tail_y0), tail_z0, wedge_deg)) / 2
    assert zb > BASE_TOP + END_STOP_GAP_Z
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


def build_backdrop_like(top: float, tail_y0: float = TAIL_Y0, tail_z0: float = TAIL_Z0,
                        wedge_deg: float = 45.0) -> m3d.Manifold:
    """Backdrop-shaped part in the backdrop's seated position (front face at Y = TAIL_YF).

    The tail tapers with the slot: its toe and wedge face move forward by V3_TAPER toward the end stop,
    so the seated fit is the same along the whole length."""
    end = tail_section(toe_y(SLOT_X1, tail_y0), tail_z0, wedge_deg)
    tail = hull_x([(0.0, tail_section(toe_y(0.0, tail_y0), tail_z0, wedge_deg)),
                   (SLOT_X1 - LEAD_IN, tail_section(toe_y(SLOT_X1 - LEAD_IN, tail_y0), tail_z0, wedge_deg)),
                   (SLOT_X1, offset_convex(end, -LEAD_IN))])
    z_cut = BASE_TOP + END_STOP_GAP_Z
    wedge_z0 = tail_z0 + TAIL_TIP_H
    y_toe = toe_y(SLOT_X1, tail_y0)
    pj = plate_junction_z(y_toe, tail_z0, wedge_deg)
    upper = [(y_toe + (z_cut - wedge_z0) / math.tan(math.radians(wedge_deg)), z_cut),
             (TAIL_YF, z_cut), (TAIL_YF, pj), (PLATE_YR, pj)]
    tail_over_stop = extrude_x(upper, SLOT_X1 - 1.0, LENGTH)
    return m3d.Manifold.batch_boolean([tail, tail_over_stop,
                                       tapered_fillet(tail_y0, tail_z0, wedge_deg),
                                       plate_body(top, tail_y0, tail_z0, wedge_deg)], m3d.OpType.Add)


def build_backdrop() -> m3d.Manifold:
    return build_backdrop_like(BACKDROP_TOP)


def build_guard_untilted(tilt: float | None = None) -> m3d.Manifold:
    """Guard in its untilted seated frame: card-side face at Y = GUARD_FACE_Y, wedge face toward +Y."""
    if tilt is None:
        tilt = GUARD_TILT_DEG if GUARD_TILT_DEG is not None else solve_guard_tilt(GUARD_TOUCH_STACK)[0]
    g = build_backdrop_like(GUARD_TOP, GUARD_TAIL_Y0, GUARD_TAIL_Z0, guard_wedge_deg(tilt))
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

def slot_section(seated_clear: float, y_toe: float = TAIL_Y0, tail_z0: float = TAIL_Z0,
                 wedge_deg: float = 45.0) -> Poly:
    """Slot cross-section (Y-Z), convex, for the tail section whose toe is at y_toe (same clearance at every X)."""
    a = math.radians(wedge_deg)
    h = seated_clear / math.sin(a)
    wedge_z0 = tail_z0 + TAIL_TIP_H
    y_rear = y_toe - V3_TIP_CLEAR
    z_bot = tail_z0 - V3_BOTTOM_CLEAR
    z_top = BASE_TOP + 1.0
    y_w = lambda z: y_toe + (z - wedge_z0) / math.tan(a) - h  # noqa: E731
    z_tip = wedge_z0 + (y_rear - y_toe + h) * math.tan(a)
    assert z_tip > z_bot, f"slot tip collapses into floor ({z_tip:.3f} <= {z_bot:.3f})"
    yf = TAIL_YF + V3_FRONT_CLEAR
    return [(y_rear, z_bot), (yf, z_bot), (yf, z_top), (y_w(z_top), z_top), (y_rear, z_tip)]


def slot_cutter(seated_clear: float, tail_y0: float = TAIL_Y0, tail_z0: float = TAIL_Z0,
                wedge_deg: float = 45.0) -> m3d.Manifold:
    """Slot tapering with the tail, with a lead-in at the open end (X = 0) and an end stop at X = SLOT_X1."""
    at_open = slot_section(seated_clear, toe_y(0.0, tail_y0), tail_z0, wedge_deg)
    at_lead = slot_section(seated_clear, toe_y(LEAD_IN, tail_y0), tail_z0, wedge_deg)
    at_stop = slot_section(seated_clear, toe_y(SLOT_X1, tail_y0), tail_z0, wedge_deg)
    entrance = hull_x([(-1.0, offset_convex(at_open, LEAD_IN)), (0.0, offset_convex(at_open, LEAD_IN)),
                       (LEAD_IN, at_lead)])
    main = hull_x([(LEAD_IN, at_lead), (SLOT_X1, at_stop)])
    return entrance + main


def guard_slot_points(tilt: float, wedge_deg: float | None = None) -> list[tuple[float, float]]:
    # worst case for the solid in front of the guard slot: the open end
    if wedge_deg is None:
        wedge_deg = guard_wedge_deg(tilt)
    sec = slot_section(GUARD_SEATED_CLEAR, toe_y(0.0, GUARD_TAIL_Y0), GUARD_TAIL_Z0, wedge_deg)
    return [rot2((GUARD_MIRROR - y, z), tilt, PIVOT) for y, z in sec]


def base_extent(tilt: float, wedge_deg: float | None = None, rear: float | None = None) -> tuple[float, float]:
    front = max(y for y, z in guard_slot_points(tilt, wedge_deg) if z <= BASE_TOP + 1e-9) + FRONT_SOLID_MIN
    return (front - V3_BASE_DEPTH if rear is None else rear), front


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


def die_pocket_cutter(cx: float, cy: float) -> m3d.Manifold:
    """Square pocket for a d6 with a 45° lead-in chamfer at the top."""
    a = DIE_SIZE / 2 + DIE_CLEAR
    c = DIE_POCKET_CHAMFER
    z0 = BASE_TOP - DIE_POCKET_DEPTH
    pts = []
    for d, z in ((a, z0), (a, BASE_TOP - c), (a + c, BASE_TOP), (a + c, BASE_TOP + 1)):
        pts += [(cx + sx * d, cy + sy * d, z) for sx in (-1, 1) for sy in (-1, 1)]
    return m3d.Manifold.hull_points(np.asarray(pts, dtype=np.float64))


def die_centres(rear: float) -> list[tuple[float, float]]:
    cy = rear / 2.0 + DIE_SHIFT  # foot centre (rear .. 0), shifted toward the backdrop
    pitch = LENGTH / DIE_SLOTS
    return [(pitch * (i + 0.5), cy) for i in range(DIE_SLOTS)]


def build_base(tilt: float, wedge_deg: float | None = None,
               rear: float | None = None) -> tuple[m3d.Manifold, float, float]:
    if wedge_deg is None:
        wedge_deg = guard_wedge_deg(tilt)
    rear, front = base_extent(tilt, wedge_deg, rear)
    body = extrude_x(base_profile(rear, front), 0.0, LENGTH)
    backdrop_slot = slot_cutter(V3_SEATED_CLEAR)
    guard_slot = rotate_about_x(
        slot_cutter(GUARD_SEATED_CLEAR, GUARD_TAIL_Y0, GUARD_TAIL_Z0, wedge_deg)
        .mirror([0.0, 1.0, 0.0])
        .translate([0.0, GUARD_MIRROR, 0.0]),
        tilt, PIVOT,
    )
    pockets = [die_pocket_cutter(x, y) for x, y in die_centres(rear)]
    cut = m3d.Manifold.batch_boolean([backdrop_slot, guard_slot] + pockets, m3d.OpType.Add)
    return body - cut, rear, front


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


def verify(base, backdrop, guard_seated, guard_untilted, tilt, rear, wedge_deg: float | None = None) -> None:
    if wedge_deg is None:
        wedge_deg = guard_wedge_deg(tilt)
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
    # Dice: a sharp-cornered 12 mm cube (worst case) drops into every pocket, square or skewed 1°
    z_floor = BASE_TOP - DIE_POCKET_DEPTH + 0.001
    die = m3d.Manifold.cube([DIE_SIZE] * 3, center=True).translate([0, 0, DIE_SIZE / 2])
    for i, (cx, cy) in enumerate(die_centres(rear)):
        for ang in (0, 1):
            checks[f"die {i + 1} rot {ang:g}°"] = overlap(base, die.rotate([0, 0, ang]).translate([cx, cy, z_floor]))
    for k, v in checks.items():
        status = "OK" if v < tol else "FAIL"
        print(f"  {k:<28} overlap={v:.5f} mm³  {status}")
        assert v < tol, f"{k}: overlap {v}"
    # Seated contact along the whole length: nudge each part a little past its wedge-face clearance, along
    # the face normal (backdrop: 45° toward -Y/+Z; guard: wedge_deg toward +Y/+Z),
    # and require the overlap with the base to be non-zero in every window along X.
    nudge = 0.03
    contact: dict[str, float] = {}
    k = 1.0 / math.sqrt(2.0)
    bd_n = backdrop.translate([0.0, -(V3_SEATED_CLEAR + nudge) * k, (V3_SEATED_CLEAR + nudge) * k])
    ga = math.radians(wedge_deg)
    g_n = rotate_about_x(guard_untilted.translate([0.0, (GUARD_SEATED_CLEAR + nudge) * math.sin(ga),
                                                     (GUARD_SEATED_CLEAR + nudge) * math.cos(ga)]), tilt, PIVOT)
    for x0, x1 in ((2, 12), (30, 40), (60, 70), (86, 96)):
        win = box(x0, x1, -50, 50, -1, 10)
        contact[f"backdrop contact X {x0}-{x1}"] = overlap(base, bd_n ^ win)
        contact[f"guard contact X {x0}-{x1}"] = overlap(base, g_n ^ win)
    for k_, v in contact.items():
        status = "OK" if v > CONTACT_MIN else "FAIL"
        print(f"  {k_:<28} overlap={v:.4f} mm³ after a {nudge} mm nudge  {status}")
        assert v > CONTACT_MIN, f"{k_}: no seated contact ({v})"
    # end stop: backdrop and guard can't go further than seated
    assert overlap(base, backdrop.translate([0.5, 0, 0])) > 0.1, "backdrop end stop missing"
    assert overlap(base, rotate_about_x(guard_untilted.translate([0.5, 0, 0]), tilt, PIVOT)) > 0.1, \
        "guard end stop missing"
    print("  end stop engages                     OK")
    # Guard slot floor must stay >= CHANNEL_FLOOR (1.0 mm)
    guard_floor = min(z for _, z in guard_slot_points(tilt, wedge_deg))
    print(f"  guard slot min floor {guard_floor:.2f} mm (need >= {CHANNEL_FLOOR:.2f})  "
          f"{'OK' if guard_floor >= CHANNEL_FLOOR else 'FAIL'}")
    assert guard_floor >= CHANNEL_FLOOR, f"guard slot floor too thin: {guard_floor:.3f} mm"
    # Die pockets must never break into the backdrop slot: keep >= FRONT_SOLID_MIN of solid between them
    slot = slot_cutter(V3_SEATED_CLEAR)
    gaps = [die_pocket_cutter(x, y).min_gap(slot, 5.0) for x, y in die_centres(rear)]
    print(f"  die pocket -> backdrop slot min wall {min(gaps):.2f} mm (need >= {FRONT_SOLID_MIN})  "
          f"{'OK' if min(gaps) >= FRONT_SOLID_MIN else 'FAIL'}")
    assert min(gaps) >= FRONT_SOLID_MIN, f"die pocket too close to the backdrop slot: {min(gaps):.3f} mm"
    cy = die_centres(rear)[0][1]
    a = DIE_SIZE / 2 + DIE_CLEAR
    print(f"  die pocket {2 * a:.1f} sq x {DIE_POCKET_DEPTH} deep | floor {BASE_TOP - DIE_POCKET_DEPTH:.1f}"
          f" | rear wall {cy - a - rear:.2f} | to backdrop slot {TAIL_Y0 - V3_TIP_CLEAR - (cy + a):.2f}"
          f" | die stands {DIE_SIZE - DIE_POCKET_DEPTH:.1f} above the base")


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    out = Path(args[0]) if args else Path(__file__).resolve().parent
    out.mkdir(parents=True, exist_ok=True)

    solved, lean = solve_guard_tilt(GUARD_TOUCH_STACK)
    tilt = GUARD_TILT_DEG if GUARD_TILT_DEG is not None else solved
    wedge = guard_wedge_deg(tilt)
    print(f"front card lean {lean:.1f}° | guard tilt {tilt:.2f}° (solved {solved:.2f}° for a {GUARD_TOUCH_STACK} mm hand)"
          f" | guard wedge {wedge:.2f}° -> 45.0° in tilted base, {wedge:.2f}° ({90 - wedge:.2f}° overhang) in straight base")

    backdrop = build_backdrop()
    guard_u = build_guard_untilted(tilt)
    guard_s = rotate_about_x(guard_u, tilt, PIVOT)
    base, rear, front = build_base(tilt, wedge)
    base_straight, rear_s, front_s = build_base(0.0, wedge, rear=rear)
    print(f"tilted base   Y {rear:.2f} .. {front:.2f} (depth {front - rear:.2f} mm, rear foot {-rear:.2f} mm)")
    print(f"straight base Y {rear_s:.2f} .. {front_s:.2f} (depth {front_s - rear_s:.2f} mm, rear foot {-rear_s:.2f} mm)")

    base_p = to_bed(base)
    base_straight_p = to_bed(base_straight)
    backdrop_p = backdrop_print(backdrop)
    guard_p = guard_print(guard_u)
    plate = build_plate(base_p, backdrop_p, guard_p)
    plate_straight = build_plate(base_straight_p, backdrop_p, guard_p)

    files = [
        (plate, "card_holder_plate.stl", "Hanabi card holder: backdrop + guard + base"),
        (plate_straight, "card_holder_straight_plate.stl", "Hanabi card holder (straight guard): backdrop + guard + base"),
        (base_p, "card_holder_base.stl", "Hanabi card holder base (upright)"),
        (base_straight_p, "card_holder_base_straight.stl", "Hanabi card holder base with straight guard slot (upright)"),
        (backdrop_p, "card_holder_backdrop.stl", "Hanabi card holder backdrop (front face down)"),
        (guard_p, "card_holder_guard.stl", "Hanabi card holder front guard (card side down)"),
    ]
    print("checks (tilted base):")
    verify(base, backdrop, guard_s, guard_u, tilt, rear, wedge)
    print("checks (straight base):")
    verify(base_straight, backdrop, guard_u, guard_u, 0.0, rear_s, wedge)
    print("parts:")
    for solid, name, header in files:
        stats(name, solid)
        write_binary_stl(solid, out / name, header)
    print(f"assembled holder (tilted)   {(base.volume() + backdrop.volume() + guard_u.volume()) / 1000 * PLA_DENSITY:.2f} g")
    print(f"assembled holder (straight) {(base_straight.volume() + backdrop.volume() + guard_u.volume()) / 1000 * PLA_DENSITY:.2f} g")
    print(f"Wrote STLs to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
