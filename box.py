#!/usr/bin/env python3
"""Parametric STL generator for the Hanabi card-holder & T-token box.

Generates exact, watertight 2-manifold meshes matching BOX_DESIGN.md:
  - box.stl         : box in print orientation (open side up)
  - lid.stl         : lid in print orientation (upside down, top face on bed)
  - box_and_lid.stl : both parts side by side on one build plate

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

# Pockets
HOLDER_LEN = 101.0
TOKEN_LEN = 22.0
POCKET_WIDTH = 66.4
POCKET_DEPTH = 12.5
POCKET_CORNER_R = 1.5

# Token pocket floor scoops (coves)
SCOOP_END_R = 6.0      # far end wall
SCOOP_DIVIDER_R = 3.0  # divider wall

# Walls, floor, divider
WALL = 2.0
DIVIDER = 1.2
FLOOR = 1.2

# Derived outer dimensions
BOX_LEN = WALL + HOLDER_LEN + DIVIDER + TOKEN_LEN + WALL  # 128.2
BOX_WIDTH = WALL + POCKET_WIDTH + WALL                    # 70.4
BOX_HEIGHT = FLOOR + POCKET_DEPTH                         # 13.7
OUTER_CORNER_R = POCKET_CORNER_R + WALL                   # 3.5
BOTTOM_CHAMFER = 0.5

# Rim & lid skirt
RIM_HEIGHT = 3.0
SKIRT_THICK = 0.85
SKIRT_CLEARANCE = 0.20
RIM_STEP = SKIRT_THICK + SKIRT_CLEARANCE                  # 1.05
RIM_TOP_CHAMFER = 0.6

# Lid plate & fillet
LID_PLATE = 1.2
LID_TOP_CHAMFER = 0.6
LID_ROOT_FILLET = 0.5
CLOSED_HEIGHT = BOX_HEIGHT + LID_PLATE                    # 14.9

# Finger notches (box) & notch-plug tabs (lid)
NOTCH_WIDTH = 22.0
NOTCH_BOTTOM_R = 4.0
NOTCH_TOP_R = 2.0

TAB_CLEARANCE = 0.20
TAB_WIDTH = NOTCH_WIDTH - 2.0 * TAB_CLEARANCE             # 21.6
TAB_THICK = WALL                                          # 2.0
TAB_HANG = 9.5                                            # stops 3.0 mm above floor
TAB_CORNER_R = 3.0

# Snap bumps (box rim) & snap recesses (lid skirt)
SNAP_X_OFFSET = 41.6   # 22.5 and 105.7 mm from either end
BUMP_LEN = 6.0
BUMP_PROUD = 0.30
BUMP_HEIGHT = 1.50     # 0.30 lower 45° flank + 0.90 flat + 0.30 upper 45° flank
BUMP_BOTTOM_Z = 0.40   # above rim shoulder

RECESS_LEN = BUMP_LEN + 2.0 * SKIRT_CLEARANCE             # 6.4
RECESS_DEPTH = 0.15
RECESS_LIP = 0.40      # flat lip below recess at full skirt thickness
RECESS_FULL_LO = 0.55  # above skirt bottom edge (0.40 + 0.15 45° flank)
RECESS_FULL_HI = 2.00  # above skirt bottom edge
RECESS_TOP = RECESS_FULL_HI + RECESS_DEPTH                # 2.15

# Combined plate layout
PLATE_GAP = 10.0

# Tessellation resolution
ARC_SEGMENTS = 16      # segments per quarter-circle (smooth to < 0.002 mm)
FILLET_STEPS = 12      # steps along the 0.5 mm skirt-root fillet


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
    """Return CCW 2D ring of (4 * (n_arc + 1)) vertices for a rounded rectangle."""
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
    """Build a closed, watertight Manifold by lofting aligned CCW 2D rings along Z.

    All rings must have the same vertex count N and strictly increasing Z.
    """
    n_rings = len(rings_with_z)
    assert n_rings >= 2
    n_pts = len(rings_with_z[0][1])

    verts: list[tuple[float, float, float]] = []
    for z, ring in rings_with_z:
        assert len(ring) == n_pts
        for x, y in ring:
            verts.append((float(x), float(y), float(z)))

    # Bottom and top center vertices for fan caps (valid since all rings are convex)
    z_bot, r_bot = rings_with_z[0]
    c_bot = r_bot.mean(axis=0)
    idx_bot_center = len(verts)
    verts.append((float(c_bot[0]), float(c_bot[1]), float(z_bot)))

    z_top, r_top = rings_with_z[-1]
    c_top = r_top.mean(axis=0)
    idx_top_center = len(verts)
    verts.append((float(c_top[0]), float(c_top[1]), float(z_top)))

    tris: list[tuple[int, int, int]] = []

    # Side walls (CCW outward)
    for k in range(n_rings - 1):
        b0 = k * n_pts
        b1 = (k + 1) * n_pts
        for i in range(n_pts):
            j = (i + 1) % n_pts
            tris.append((b0 + i, b0 + j, b1 + j))
            tris.append((b0 + i, b1 + j, b1 + i))

    # Bottom cap (normal -Z -> clockwise when viewed from +Z)
    for i in range(n_pts):
        j = (i + 1) % n_pts
        tris.append((idx_bot_center, j, i))

    # Top cap (normal +Z -> CCW when viewed from +Z)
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
    """Ensure a 2D polygon has positive (CCW) signed area for CrossSection."""
    area2 = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    return pts if area2 >= 0.0 else list(reversed(pts))


def extrude_xz(poly_xz: list[tuple[float, float]], y0: float, y1: float) -> m3d.Manifold:
    """Extrude a 2D polygon in the (X, Z) plane across Y in [y0, y1].

    Maps (u=X, v=-Z) and rotates -90° around X:
      (u, -v, t) -> (u, t, v).
    """
    pts = _ensure_ccw([(x, -z) for x, z in poly_xz])
    cs = m3d.CrossSection([pts])
    solid = cs.extrude(y1 - y0)
    solid = solid.rotate([-90.0, 0.0, 0.0])
    solid = solid.translate([0.0, y0, 0.0])
    return solid


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> m3d.Manifold:
    """Extrude a 2D polygon in the (Y, Z) plane across X in [x0, x1].

    Maps (u=-Z, v=Y) and rotates +90° around Y:
      (-v, u, t) -> (t, u, v).
    """
    pts = _ensure_ccw([(-z, y) for y, z in poly_yz])
    cs = m3d.CrossSection([pts])
    solid = cs.extrude(x1 - x0)
    solid = solid.rotate([0.0, 90.0, 0.0])
    solid = solid.translate([x0, 0.0, 0.0])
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


# ---------------------------------------------------------------------------
# Box geometry (upright, open side up, centered in X/Y, bottom at Z = 0)
# ---------------------------------------------------------------------------

def build_box() -> m3d.Manifold:
    hx = BOX_LEN / 2.0   # 64.1
    hy = BOX_WIDTH / 2.0 # 35.5
    shoulder_z = BOX_HEIGHT - RIM_HEIGHT  # 10.7

    # 1. Outer body below the rim shoulder (Z = 0 .. 10.7) with 0.5 mm bottom chamfer
    lower_body = loft_rings([
        (0.0, rounded_rect_ring(
            -hx + BOTTOM_CHAMFER, hx - BOTTOM_CHAMFER,
            -hy + BOTTOM_CHAMFER, hy - BOTTOM_CHAMFER,
            OUTER_CORNER_R - BOTTOM_CHAMFER,
        )),
        (BOTTOM_CHAMFER, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
        (shoulder_z, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
    ])

    # 2. Stepped-in rim (Z = 10.7 .. 13.7) with 0.6 mm top outer chamfer
    rhx = hx - RIM_STEP
    rhy = hy - RIM_STEP
    rr = OUTER_CORNER_R - RIM_STEP  # 2.45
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

    # 3. Holder pocket: 101 × 67 × 12.5, R1.5 vertical corners, sharp floor edges
    hp_x0 = -hx + WALL                    # -62.1
    hp_x1 = hp_x0 + HOLDER_LEN            # +38.9
    py0 = -POCKET_WIDTH / 2.0             # -33.5
    py1 = +POCKET_WIDTH / 2.0             # +33.5
    holder_pocket = loft_rings([
        (FLOOR, rounded_rect_ring(hp_x0, hp_x1, py0, py1, POCKET_CORNER_R)),
        (BOX_HEIGHT + 1.0, rounded_rect_ring(hp_x0, hp_x1, py0, py1, POCKET_CORNER_R)),
    ])
    box = box - holder_pocket

    # 4. Token pocket: 22 × 67 × 12.5, R1.5 vertical corners,
    #    R3 floor cove along divider (x0), R6 floor cove along far end wall (x1)
    tp_x0 = hp_x1 + DIVIDER               # +40.1
    tp_x1 = tp_x0 + TOKEN_LEN             # +62.1
    assert abs(tp_x1 - (hx - WALL)) < 1e-9

    token_xy = loft_rings([
        (FLOOR - 0.5, rounded_rect_ring(tp_x0, tp_x1, py0, py1, POCKET_CORNER_R)),
        (BOX_HEIGHT + 1.0, rounded_rect_ring(tp_x0, tp_x1, py0, py1, POCKET_CORNER_R)),
    ])

    # XZ profile of token pocket with R3 at (tp_x0, FLOOR) and R6 at (tp_x1, FLOOR)
    r_div = SCOOP_DIVIDER_R
    r_end = SCOOP_END_R
    token_xz_poly = (
        arc_points(tp_x0 + r_div, FLOOR + r_div, r_div, math.pi, 1.5 * math.pi)
        + arc_points(tp_x1 - r_end, FLOOR + r_end, r_end, 1.5 * math.pi, 2.0 * math.pi)
        + [(tp_x1, BOX_HEIGHT + 1.0), (tp_x0, BOX_HEIGHT + 1.0)]
    )
    token_xz = extrude_xz(token_xz_poly, py0 - 1.0, py1 + 1.0)
    token_pocket = token_xy ^ token_xz  # intersection gives exact 3D coved pocket
    box = box - token_pocket

    # 5. Finger notches: one in each long wall, centred on box length (x = 0),
    #    22 mm wide, down to floor top (Z = 1.2), R4 bottom corners, R2 top edges
    nh = NOTCH_WIDTH / 2.0     # 11.0
    rb = NOTCH_BOTTOM_R        # 4.0
    rt = NOTCH_TOP_R           # 2.0
    notch_poly = (
        # Right bottom arc: (7, 1.2) -> (11, 5.2)
        arc_points(nh - rb, FLOOR + rb, rb, -math.pi / 2.0, 0.0)
        # Right top outward arc: (11, 11.7) -> (13, 13.7)
        + arc_points(nh + rt, BOX_HEIGHT - rt, rt, math.pi, math.pi / 2.0)
        # Top overshoot above rim
        + [(nh + rt, BOX_HEIGHT + 1.0), (-(nh + rt), BOX_HEIGHT + 1.0)]
        # Left top outward arc: (-13, 13.7) -> (-11, 11.7)
        + arc_points(-(nh + rt), BOX_HEIGHT - rt, rt, math.pi / 2.0, 0.0)
        # Left bottom arc: (-11, 5.2) -> (-7, 1.2)
        + arc_points(-(nh - rb), FLOOR + rb, rb, math.pi, 1.5 * math.pi)
    )
    # Cut through both long walls (and stay clear of the interior)
    notch_front = extrude_xz(notch_poly, -hy - 1.0, py0 + 0.5)
    notch_back = extrude_xz(notch_poly, py1 - 0.5, hy + 1.0)
    box = box - notch_front - notch_back

    # 6. Snap bumps: 4 ridges on outer face of rim, 45° trapezoid profile
    #    0.3 mm proud, 1.5 mm tall (two 0.3 mm 45° flanks + 0.9 mm flat),
    #    6 mm long, bottom 0.4 mm above shoulder, centres at x = ±41.6 mm
    bz0 = shoulder_z + BUMP_BOTTOM_Z                 # 11.10
    bz1 = bz0 + BUMP_PROUD                           # 11.40
    bz2 = bz0 + BUMP_HEIGHT - BUMP_PROUD             # 12.30
    bz3 = bz0 + BUMP_HEIGHT                          # 12.60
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
# Lid geometry (print orientation: upside down, top face on bed at Z = 0)
# ---------------------------------------------------------------------------

def build_lid() -> m3d.Manifold:
    hx = BOX_LEN / 2.0   # 64.1
    hy = BOX_WIDTH / 2.0 # 35.5
    skirt_top_z = LID_PLATE + RIM_HEIGHT  # 4.2 (skirt bottom edge when closed)

    # 1. Outer shell of lid (plate + skirt) with 0.6 mm 45° chamfer on bed edge
    outer_shell = loft_rings([
        (0.0, rounded_rect_ring(
            -hx + LID_TOP_CHAMFER, hx - LID_TOP_CHAMFER,
            -hy + LID_TOP_CHAMFER, hy - LID_TOP_CHAMFER,
            OUTER_CORNER_R - LID_TOP_CHAMFER,
        )),
        (LID_TOP_CHAMFER, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
        (skirt_top_z, rounded_rect_ring(-hx, hx, -hy, hy, OUTER_CORNER_R)),
    ])

    # 2. Inner cavity of skirt with 0.5 mm concave fillet where skirt meets plate
    #    At phi = 0: z = LID_PLATE (1.2), inset = SKIRT_THICK + LID_ROOT_FILLET (1.35)
    #    At phi = pi/2: z = LID_PLATE + LID_ROOT_FILLET (1.7), inset = SKIRT_THICK (0.85)
    cavity_rings: list[tuple[float, np.ndarray]] = []
    for i in range(FILLET_STEPS + 1):
        phi = (math.pi / 2.0) * (i / FILLET_STEPS)
        z = LID_PLATE + LID_ROOT_FILLET * (1.0 - math.cos(phi))
        inset = SKIRT_THICK + LID_ROOT_FILLET * (1.0 - math.sin(phi))
        cavity_rings.append((
            z,
            rounded_rect_ring(
                -hx + inset, hx - inset,
                -hy + inset, hy - inset,
                OUTER_CORNER_R - inset,
            ),
        ))
    # Straight inner skirt wall extending past skirt_top_z for clean subtraction
    cavity_rings.append((
        skirt_top_z + 1.0,
        rounded_rect_ring(
            -hx + SKIRT_THICK, hx - SKIRT_THICK,
            -hy + SKIRT_THICK, hy - SKIRT_THICK,
            OUTER_CORNER_R - SKIRT_THICK,
        ),
    ))
    cavity = loft_rings(cavity_rings)

    lid = outer_shell - cavity

    # 3. Snap recesses: 4 matching 45° trapezoid grooves inside the skirt
    #    Height h above skirt's bottom edge maps to Z_print = skirt_top_z - h.
    #    Flat 0.4 mm lip: h = 0.00 .. 0.40  -> Z_print = 4.20 .. 3.80
    #    Lower 45° flank: h = 0.40 .. 0.55  -> Z_print = 3.80 .. 3.65
    #    Full depth 0.15: h = 0.55 .. 2.00  -> Z_print = 3.65 .. 2.20
    #    Upper 45° flank: h = 2.00 .. 2.15  -> Z_print = 2.20 .. 2.05
    inner_y = hy - SKIRT_THICK                  # 34.65
    deep_y = inner_y + RECESS_DEPTH             # 34.80
    overshoot = 0.25

    rz_top = skirt_top_z - RECESS_LIP           # 3.80 (lip boundary)
    rz_hi = skirt_top_z - RECESS_FULL_LO        # 3.65
    rz_lo = skirt_top_z - RECESS_FULL_HI        # 2.20
    rz_bot = skirt_top_z - RECESS_TOP           # 2.05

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

    # 4. Notch-plug tabs: one per long wall, 21.6 mm wide, 2.0 mm thick
    #    (flush with box wall), hanging 9.5 mm below plate (Z = 1.2 .. 10.7
    #    in print orientation) with R3 rounded bottom corners (top in print).
    th = TAB_WIDTH / 2.0                        # 10.8
    tab_top_z = LID_PLATE + TAB_HANG            # 10.7
    tr = TAB_CORNER_R                           # 3.0
    tab_base_z = LID_TOP_CHAMFER                # 0.6 (embeds cleanly into plate above chamfer)

    tab_poly = (
        [(th, tab_base_z)]
        + arc_points(th - tr, tab_top_z - tr, tr, 0.0, math.pi / 2.0)
        + arc_points(-(th - tr), tab_top_z - tr, tr, math.pi / 2.0, math.pi)
        + [(-th, tab_base_z)]
    )
    tab_front = extrude_xz(tab_poly, -hy, -hy + TAB_THICK)
    tab_back = extrude_xz(tab_poly, hy - TAB_THICK, hy)

    lid = lid + tab_front + tab_back
    return lid


def build_plate(box: m3d.Manifold, lid: m3d.Manifold) -> m3d.Manifold:
    """Place box and lid side by side along Y on the same Z = 0 build plate."""
    shift = (BOX_WIDTH + PLATE_GAP) / 2.0
    return box.translate([0.0, -shift, 0.0]) + lid.translate([0.0, +shift, 0.0])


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


def verify_closed_assembly(box: m3d.Manifold, lid: m3d.Manifold) -> None:
    """Flip the lid onto the box (closed position) and verify clearances & zero interference."""
    # Rotate lid 180° around X so top face goes from Z=0 to Z=CLOSED_HEIGHT (14.9)
    lid_closed = lid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, CLOSED_HEIGHT])
    closed = box + lid_closed
    bb = closed.bounding_box()
    closed_size = (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2])

    overlap = box ^ lid_closed
    overlap_vol = overlap.volume()
    gap = box.min_gap(lid_closed, 2.0)

    print(
        f"closed assembly  | size={closed_size[0]:.2f} x {closed_size[1]:.2f} x {closed_size[2]:.2f} mm "
        f"| overlap={overlap_vol:.6f} mm3 | min_gap={gap:.4f} mm"
    )
    assert overlap_vol == 0.0, f"Interference detected between closed box and lid: {overlap_vol} mm3"

    # Also test rotated 180° around Z (lid must fit symmetrically either way round)
    lid_closed_180 = lid_closed.rotate([0.0, 0.0, 180.0])
    overlap_180 = (box ^ lid_closed_180).volume()
    assert overlap_180 == 0.0, f"Interference when lid rotated 180°: {overlap_180} mm3"
    print("symmetry check   | lid rotated 180 deg overlap = 0.000000 mm3 (OK)")


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    out_dir = Path(args[0]) if args else Path(__file__).resolve().parent

    box = build_box()
    lid = build_lid()
    plate = build_plate(box, lid)

    print_stats("box", box)
    print_stats("lid", lid)
    print_stats("box_and_lid", plate)
    verify_closed_assembly(box, lid)

    write_binary_stl(box, out_dir / "box.stl", "Hanabi card-holder box (print orientation)")
    write_binary_stl(lid, out_dir / "lid.stl", "Hanabi card-holder lid (upside down print orientation)")
    write_binary_stl(plate, out_dir / "box_and_lid.stl", "Hanabi card-holder box and lid side by side")

    print(f"Wrote STLs to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
