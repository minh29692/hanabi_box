#!/usr/bin/env python3
"""Parametric 3D-printable ergonomic board game storage box generator using manifold3d.

Generates watertight, zero-overlap, 100% support-free FDM PLA binary STL files
for a clean-slate ergonomic storage system holding:
  - 1 deck of poker cards: 88.9 x 62.5 x 29.0 mm (R3.0 corners)
  - 4 disassembled card holders: 100.0 x 33.0 x 6.0 mm each
  - 11 round tokens: dia 25.0 x 3.0 mm each
  - 18 d6 dice: 12.0 x 12.0 x 12.0 mm each
"""

from __future__ import annotations

import math
import os
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import manifold3d as m3d
import numpy as np


# Increase circular quality so arcs and fillets look smooth on 0.4 mm FDM prints
m3d.set_circular_segments(48)


@dataclass(frozen=True)
class BoxParams:
    """All dimensional and tolerance parameters in millimeters (FDM 0.4 mm nozzle, 0.2 mm layers).

    Layout (Rev 3, "all items run front-to-back"): X = east, Y = north (front wall at Y = 0).

        X:  [ deck 64.1 ] wall [ holders 34.8 ] wall [ column 30.2 ]
        column (south -> north): tokens on edge (axis Y) | wall | dice tray (2 x 5 x 2)

    Every item is pinched through U-cutouts in the FRONT and BACK outer walls, so the box
    needs no internal finger valley.
    """

    # --- Component nominal dimensions ---
    card_len: float = 88.9
    card_wid: float = 62.5
    card_h: float = 29.0
    card_corner_r: float = 3.0

    holder_len: float = 100.0
    holder_wid: float = 33.0
    holder_h: float = 6.0
    holder_count: int = 4

    token_dia: float = 25.0
    token_thk: float = 3.0
    token_count: int = 11

    die_size: float = 12.0
    die_count: int = 18

    # --- Clearances & FDM print tolerances ---
    card_xy_clear: float = 1.6       # +0.8 mm per side
    holder_xy_clear: float = 1.8     # +0.9 mm per side
    token_rad_clear: float = 0.7     # +0.7 mm radial in the semicircular cradle
    token_axial_clear: float = 1.4   # +1.4 mm total axial slack for the 11-token stack
    dice_clear: float = 2.0          # total X slack across the 2 dice columns
    dice_clear_l: float = 1.2        # total Y slack along the 5 dice rows
    tray_fit_clear: float = 0.5      # gap between dice tray and its bay (per side)
    lid_xy_clear: float = 0.30       # sliding clearance between base and lid (per side)
    vert_clear: float = 1.0          # vertical clearance from items to lid ceiling/plateaus

    # --- Structure (multiples of 0.2 mm layers / 0.4 mm lines) ---
    base_floor: float = 2.0          # 10 layers; items sit directly on it
    plinth_h: float = 4.0            # outer stepped plinth the lid seats on
    plinth_chamfer: float = 1.0
    base_upper_wall: float = 2.0     # 5 perimeters
    inner_wall: float = 1.6          # 4 perimeters
    wall_top_z: float = 26.0         # height of every base wall (lid plateaus cap the items)
    token_floor_z: float = 2.6       # bottom of the token cradle

    # --- Finger access ---
    deck_well_w: float = 30.0        # X-width of the deck's north finger well & both deck cutouts
    holder_cut_w: float = 22.0       # front/back cutouts at the holder ends
    token_cut_w: float = 16.0        # front cutout at the token stack's end
    tray_cut_w: float = 22.0         # back cutout behind the tray pull tab

    # --- Removable dice tray (2 wide x 5 long x 2 high = 20 places for 18 dice) ---
    dice_cols: int = 2
    dice_rows: int = 5
    dice_layers: int = 2
    dice_tray_wall: float = 1.6
    dice_tray_floor: float = 1.6
    tab_w: float = 20.0              # raised pull tab on the tray's north wall
    tab_h: float = 3.4

    # --- Lid & Poka-Yoke closure ---
    lid_wall: float = 2.0
    lid_roof: float = 2.0
    lid_top_chamfer: float = 1.0
    front_outer_r: float = 9.0       # front corners
    back_outer_r: float = 3.5        # back corners (reversed lid cannot fit)

    # --- Snap detents on the (cutout-free) left & right walls ---
    detent_z_center: float = 14.0
    detent_h: float = 3.6
    detent_len: float = 40.0
    detent_bead_protrude: float = 0.45   # 0.15 mm net interference across the 0.30 mm gap
    detent_groove_depth: float = 0.55

    # --- Lid side finger-lift ledges ---
    grip_len: float = 50.0
    grip_z_top: float = 8.0
    grip_depth: float = 0.8

    # ---------------- Derived: item pockets ----------------
    @property
    def card_bay_w(self) -> float:
        return self.card_wid + self.card_xy_clear  # 64.1

    @property
    def card_bay_l(self) -> float:
        return self.card_len + self.card_xy_clear  # 90.5

    @property
    def card_bay_r(self) -> float:
        return self.card_corner_r + self.card_xy_clear / 2.0  # 3.8

    @property
    def holder_bay_w(self) -> float:
        return self.holder_wid + self.holder_xy_clear  # 34.8 (X)

    @property
    def holder_bay_l(self) -> float:
        return self.holder_len + self.holder_xy_clear  # 101.8 (Y)

    @property
    def token_cradle_r(self) -> float:
        return self.token_dia / 2.0 + self.token_rad_clear  # 13.2

    @property
    def token_cradle_l(self) -> float:
        return self.token_thk * self.token_count + self.token_axial_clear  # 34.4

    @property
    def dice_tray_inner_w(self) -> float:
        return self.dice_cols * self.die_size + self.dice_clear  # 26.0

    @property
    def dice_tray_inner_l(self) -> float:
        return self.dice_rows * self.die_size + self.dice_clear_l  # 61.2

    @property
    def dice_tray_inner_h(self) -> float:
        return self.dice_layers * self.die_size  # 24.0

    @property
    def dice_tray_outer_w(self) -> float:
        return self.dice_tray_inner_w + 2.0 * self.dice_tray_wall  # 29.2

    @property
    def dice_tray_outer_l(self) -> float:
        return self.dice_tray_inner_l + 2.0 * self.dice_tray_wall  # 64.4

    @property
    def dice_tray_outer_h(self) -> float:
        return self.dice_tray_inner_h + self.dice_tray_floor  # 25.6

    @property
    def dice_bay_w(self) -> float:
        return self.dice_tray_outer_w + 2.0 * self.tray_fit_clear  # 30.2

    @property
    def dice_bay_l(self) -> float:
        return self.dice_tray_outer_l + 2.0 * self.tray_fit_clear  # 65.4

    # ---------------- Derived: X layout ----------------
    @property
    def holder_x0(self) -> float:
        return self.card_bay_w + self.inner_wall  # 65.7

    @property
    def holder_x1(self) -> float:
        return self.holder_x0 + self.holder_bay_w  # 100.5

    @property
    def col_x0(self) -> float:
        return self.holder_x1 + self.inner_wall  # 102.1

    @property
    def col_w(self) -> float:
        return max(self.dice_bay_w, 2.0 * self.token_cradle_r + 2.0)  # 30.2

    @property
    def inner_w(self) -> float:
        return self.col_x0 + self.col_w  # 132.3

    @property
    def col_cx(self) -> float:
        return self.col_x0 + self.col_w / 2.0

    # ---------------- Derived: Y layout ----------------
    @property
    def inner_l(self) -> float:
        return self.holder_bay_l  # 101.8 (the holders set the length)

    @property
    def token_y1(self) -> float:
        return self.token_cradle_l  # 34.4

    @property
    def tray_bay_y0(self) -> float:
        return self.inner_l - self.dice_bay_l  # 36.4 (2.0 mm wall after the 34.4 token cradle)

    @property
    def deck_cx(self) -> float:
        return self.card_bay_w / 2.0

    @property
    def holder_cx(self) -> float:
        return 0.5 * (self.holder_x0 + self.holder_x1)

    # ---------------- Derived: Z datums ----------------
    @property
    def item_floor_z(self) -> float:
        return self.base_floor  # 2.0

    @property
    def token_center_z(self) -> float:
        return self.token_floor_z + self.token_cradle_r  # 15.8

    @property
    def deck_top_z(self) -> float:
        return self.item_floor_z + self.card_h  # 31.0

    @property
    def holder_top_z(self) -> float:
        return self.item_floor_z + self.holder_h * self.holder_count  # 26.0

    @property
    def token_top_z(self) -> float:
        return self.token_center_z + self.token_dia / 2.0  # 28.3

    @property
    def tray_top_z(self) -> float:
        return self.item_floor_z + self.dice_tray_outer_h  # 27.6

    @property
    def tab_top_z(self) -> float:
        return self.tray_top_z + self.tab_h  # 31.0

    @property
    def lid_inner_ceiling_z(self) -> float:
        return max(self.deck_top_z, self.tab_top_z) + self.vert_clear  # 32.0

    @property
    def box_total_h(self) -> float:
        return self.lid_inner_ceiling_z + self.lid_roof  # 34.0

    @property
    def lid_offset_per_side(self) -> float:
        return self.lid_xy_clear + self.lid_wall  # 2.3

    @property
    def box_outer_w(self) -> float:
        return self.inner_w + 2.0 * (self.base_upper_wall + self.lid_offset_per_side)

    @property
    def box_outer_l(self) -> float:
        return self.inner_l + 2.0 * (self.base_upper_wall + self.lid_offset_per_side)

# ---------------------------------------------------------------------------
# Geometry Primitives
# ---------------------------------------------------------------------------

def cs_rounded_rect(
    x0: float, y0: float, x1: float, y1: float,
    r_fl: float, r_fr: float | None = None,
    r_br: float | None = None, r_bl: float | None = None,
    segs: int = 48,
) -> m3d.CrossSection:
    """Exact 2D rounded rectangle using convex hull of corner circles."""
    if r_fr is None:
        r_fr = r_fl
    if r_br is None:
        r_br = r_fl
    if r_bl is None:
        r_bl = r_fl
    w = x1 - x0
    h = y1 - y0
    assert w > 0 and h > 0
    corners = [
        (x0 + r_fl, y0 + r_fl, r_fl),
        (x1 - r_fr, y0 + r_fr, r_fr),
        (x1 - r_br, y1 - r_br, r_br),
        (x0 + r_bl, y1 - r_bl, r_bl),
    ]
    shapes = []
    for cx, cy, r in corners:
        if r > 1e-6:
            shapes.append(m3d.CrossSection.circle(r, segs).translate([cx, cy]))
        else:
            shapes.append(m3d.CrossSection.square([0.02, 0.02], center=True).translate([cx, cy]))
    return m3d.CrossSection.batch_hull(shapes)


def extrude_z(cs: m3d.CrossSection, z0: float, z1: float) -> m3d.Manifold:
    """Extrude a CrossSection along Z from z0 to z1."""
    assert z1 > z0
    return m3d.Manifold.extrude(cs, z1 - z0).translate([0.0, 0.0, z0])


def chamfered_prism_bottom(
    cs: m3d.CrossSection, z0: float, z1: float, c_bot: float,
) -> m3d.Manifold:
    """Extrude convex CrossSection from z0..z1 with a 45-deg bottom chamfer."""
    assert c_bot > 0 and z1 > z0 + c_bot
    cs_in = cs.offset(-c_bot, m3d.JoinType.Round)
    chamfer = m3d.Manifold.batch_hull([
        extrude_z(cs_in, z0, z0 + 0.01),
        extrude_z(cs, z0 + c_bot - 0.01, z0 + c_bot),
    ])
    body = extrude_z(cs, z0 + c_bot - 0.01, z1)
    return chamfer + body


def chamfered_prism_top(
    cs: m3d.CrossSection, z0: float, z1: float, c_top: float,
) -> m3d.Manifold:
    """Extrude convex CrossSection from z0..z1 with a 45-deg top chamfer."""
    assert c_top > 0 and z1 > z0 + c_top
    cs_in = cs.offset(-c_top, m3d.JoinType.Round)
    body = extrude_z(cs, z0, z1 - c_top + 0.01)
    chamfer = m3d.Manifold.batch_hull([
        extrude_z(cs, z1 - c_top, z1 - c_top + 0.01),
        extrude_z(cs_in, z1 - 0.01, z1),
    ])
    return body + chamfer


def pocket_lead_in(cs: m3d.CrossSection, z_top: float, c: float = 1.0) -> m3d.Manifold:
    """Create a 45-deg flared subtractive funnel at z_top for easy component insertion."""
    return m3d.Manifold.batch_hull([
        extrude_z(cs, z_top - c, z_top - c + 0.01),
        extrude_z(cs.offset(c, m3d.JoinType.Round), z_top + 0.49, z_top + 0.50),
    ])


def u_cutout_solid(
    width: float, z_bot: float, z_top: float, depth_span: float,
    bottom_r: float = 6.0, top_flare: float = 2.0, axis: str = "x",
) -> m3d.Manifold:
    """Create a smooth U-shaped finger cutout cutter (opening upward) along X or Y.

    axis='x' means cutout width is along X and cuts through a Y-normal wall.
    axis='y' means cutout width is along Y and cuts through an X-normal wall.
    """
    h = (z_top + 2.0) - z_bot
    assert width > 2.0 * bottom_r and (z_top - z_bot) >= bottom_r + top_flare
    # Build 2D profile in (U, Z) plane where U is [-width/2, width/2], Z is [z_bot, z_top+2]
    # Rounded bottom corners (bottom_r) and top flare for ergonomic entry
    profile = cs_rounded_rect(
        -width / 2.0, z_bot, width / 2.0, z_top + 5.0,
        r_fl=bottom_r, r_fr=bottom_r, r_br=0.0, r_bl=0.0,
    )
    # Add 45 deg top flares near z_top - top_flare extending cleanly past z_top (+2 mm) so no coplanar kink at wall top
    over = 2.0
    flare_w = width / 2.0 + top_flare + over
    flare_pts = [
        [-width / 2.0, z_top - top_flare],
        [width / 2.0, z_top - top_flare],
        [flare_w, z_top + over],
        [flare_w, z_top + 5.0],
        [-flare_w, z_top + 5.0],
        [-flare_w, z_top + over],
    ]
    profile = profile + m3d.CrossSection([flare_pts])
    # Extrude along Z_local (depth_span), centered at 0
    cutter = m3d.Manifold.extrude(profile, depth_span).translate([0.0, 0.0, -depth_span / 2.0])
    if axis == "x":
        # Map (U->X, Z->Z, extrusion->Y): rotate around X by +90 deg
        return cutter.rotate([90.0, 0.0, 0.0])
    elif axis == "y":
        # Map (U->Y, Z->Z, extrusion->X): rotate X +90 then Z +90
        return cutter.rotate([90.0, 0.0, 90.0])
    raise ValueError(f"Unknown axis: {axis}")


def detent_ridge(
    length: float, height: float, protrude: float,
    end_taper: float = 2.0, axis: str = "x",
) -> m3d.Manifold:
    """Create a 3D tapered triangular-profile snap detent bead/groove cutter.

    Centered at origin; protrudes along +normal direction when positive.
    axis='x' means ridge runs along X and protrudes in +Y (or -Y if rotated).
    """
    # Cross-section in (depth_Y, Z) plane: triangle from (-0.5, -h/2), (protrude, 0), (-0.5, +h/2)
    base_embed = 0.6
    tri = m3d.CrossSection([[
        [-base_embed, -height / 2.0],
        [protrude, 0.0],
        [-base_embed, height / 2.0],
    ]])
    # Build tapered ends via hull of center extruded bar and short zero-protrude caps
    core_len = length - 2.0 * end_taper
    assert core_len > 0
    center_bar = extrude_z(tri, -core_len / 2.0, core_len / 2.0)
    cap_tri = m3d.CrossSection([[
        [-base_embed, -height / 2.0],
        [0.0, 0.0],
        [-base_embed, height / 2.0],
    ]])
    left_cap = extrude_z(cap_tri, -length / 2.0, -length / 2.0 + 0.01)
    right_cap = extrude_z(cap_tri, length / 2.0 - 0.01, length / 2.0)
    ridge_z = m3d.Manifold.batch_hull([left_cap, center_bar, right_cap])
    # Currently: X=protrude, Y=Z_box, Z=length!
    if axis == "x":
        # Map local X(protrude)->+Y, local Y(Z_box)->+Z, local Z(length)->+X
        # Rotate: first Y->Z (+90 around X), then Z->X (+90 around Y)? Let's verify via matrix or simple rotations:
        # Step 1: rotate([-90, 0, 0]) -> (x, z, -y)
        # Better: rotate([90, 0, 0]) -> (x, -z, y) -> now X=protrude, Y=-length, Z=Z_box.
        # Then rotate([0, 0, 90]) -> (-Y, X, Z) -> (length, protrude, Z_box)!
        return ridge_z.rotate([90.0, 0.0, 90.0])
    elif axis == "y":
        # Map local X(protrude)->+X, local Y(Z_box)->+Z, local Z(length)->+Y
        # rotate([90, 0, 0]) -> (x, -z, y) => X=protrude, Y=length, Z=Z_box!
        return ridge_z.rotate([90.0, 0.0, 0.0])
    raise ValueError(axis)


# ---------------------------------------------------------------------------
# Main Assembly Builders
# ---------------------------------------------------------------------------

def _corner_radii(p: BoxParams, inset: float) -> tuple[float, float]:
    """Front / back corner radii of a rounded outline inset `inset` mm from the outer skin."""
    return p.front_outer_r - inset, p.back_outer_r - inset


def _outline(p: BoxParams, grow: float, inset_from_outer: float) -> m3d.CrossSection:
    """Box outline grown `grow` mm beyond the interior, with corners concentric to the outer skin."""
    rf, rb = _corner_radii(p, inset_from_outer)
    return cs_rounded_rect(
        -grow, -grow, p.inner_w + grow, p.inner_l + grow,
        r_fl=rf, r_fr=rf, r_br=rb, r_bl=rb,
    )


def build_base(p: BoxParams) -> m3d.Manifold:
    """Base: plinth + walls, four front-to-back pockets, front/back finger cutouts, side detents."""
    w, l = p.inner_w, p.inner_l
    wu = p.base_upper_wall
    wo = wu + p.lid_offset_per_side

    plinth = chamfered_prism_bottom(_outline(p, wo, 0.0), 0.0, p.plinth_h, p.plinth_chamfer)
    upper = extrude_z(_outline(p, wu, p.lid_offset_per_side), p.plinth_h - 0.1, p.wall_top_z)
    body = plinth + upper

    top = p.wall_top_z + 2.0
    cutters: list[m3d.Manifold] = []

    # 1. Poker deck pocket (flush to the front wall) + north finger well in the spare length
    cs_deck = cs_rounded_rect(0.0, 0.0, p.card_bay_w, p.card_bay_l, p.card_bay_r)
    cutters += [extrude_z(cs_deck, p.item_floor_z, top), pocket_lead_in(cs_deck, p.wall_top_z, 1.0)]
    cs_well = m3d.CrossSection.square([p.deck_well_w, l - (p.card_bay_l - 1.0)]).translate(
        [p.deck_cx - p.deck_well_w / 2.0, p.card_bay_l - 1.0])
    cutters.append(extrude_z(cs_well, p.item_floor_z, top))

    # 2. Card holders pocket: 100 mm long axis runs front-to-back, ends meet both outer walls
    cs_hold = cs_rounded_rect(p.holder_x0, 0.0, p.holder_x1, l, 1.5)
    cutters += [extrude_z(cs_hold, p.item_floor_z, top), pocket_lead_in(cs_hold, p.wall_top_z, 1.0)]

    # 3. Tokens: on-edge semicircular cradle, axis along Y, at the front of the right column
    cs_tok_air = cs_rounded_rect(p.col_x0, 0.0, w, p.token_y1, 1.5)
    cutters.append(extrude_z(cs_tok_air, p.token_center_z, top))
    cradle = (
        m3d.Manifold.cylinder(p.token_cradle_l, p.token_cradle_r + 0.02, p.token_cradle_r + 0.02, 96)
        .rotate([-90.0, 0.0, 0.0])
        .translate([p.col_cx, 0.0, p.token_center_z - 0.02])
    )
    cutters.append(cradle)

    # 4. Dice tray bay at the back of the right column
    cs_tray = cs_rounded_rect(p.col_x0, p.tray_bay_y0, w, l, 2.0)
    cutters += [extrude_z(cs_tray, p.item_floor_z, top), pocket_lead_in(cs_tray, p.wall_top_z, 1.0)]

    # 5. Front & back outer-wall U-cutouts (all hidden under the lid skirt when closed)
    z_cut = p.plinth_h + 0.2
    front_y, back_y = -wu / 2.0, l + wu / 2.0
    span = wu + 4.0
    specs = [
        # (x_center, width, z_bot, y_center)
        (p.deck_cx, p.deck_well_w, z_cut, front_y),     # deck south end
        (p.deck_cx, p.deck_well_w, z_cut, back_y),      # deck north well
        (p.holder_cx, p.holder_cut_w, z_cut, front_y),  # holder south ends
        (p.holder_cx, p.holder_cut_w, z_cut, back_y),   # holder north ends
        (p.col_cx, p.token_cut_w, 8.0, front_y),        # token stack end
        (p.col_cx, p.tray_cut_w, 14.0, back_y),         # behind the tray pull tab
    ]
    for xc, width, zb, yc in specs:
        cutters.append(
            u_cutout_solid(width, zb, p.wall_top_z, span, bottom_r=5.0, top_flare=2.0, axis="x")
            .translate([xc, yc, 0.0])
        )

    base = body - m3d.Manifold.batch_boolean(cutters, m3d.OpType.Add)

    # 6. Snap detent beads on the left & right outer walls (no cutouts there)
    beads = [
        detent_ridge(p.detent_len, p.detent_h, p.detent_bead_protrude, axis="y")
        .rotate([0.0, 0.0, 180.0]).translate([-wu, l / 2.0, p.detent_z_center]),
        detent_ridge(p.detent_len, p.detent_h, p.detent_bead_protrude, axis="y")
        .translate([w + wu, l / 2.0, p.detent_z_center]),
    ]
    return base + m3d.Manifold.batch_boolean(beads, m3d.OpType.Add)


def tray_origin(p: BoxParams) -> tuple[float, float, float]:
    x0 = p.col_x0 + (p.col_w - p.dice_tray_outer_w) / 2.0
    y0 = p.tray_bay_y0 + p.tray_fit_clear
    return x0, y0, p.item_floor_z


def build_dice_tray(p: BoxParams) -> m3d.Manifold:
    """Removable 2 x 5 x 2 dice tray with a raised pull tab on its north (back) wall."""
    x0, y0, z0 = tray_origin(p)
    x1, y1 = x0 + p.dice_tray_outer_w, y0 + p.dice_tray_outer_l
    z1 = z0 + p.dice_tray_outer_h
    t = p.dice_tray_wall

    shell = chamfered_prism_bottom(cs_rounded_rect(x0, y0, x1, y1, 2.0), z0, z1, 0.6)
    cs_in = cs_rounded_rect(x0 + t, y0 + t, x1 - t, y1 - t, 1.2)
    tray = shell - (extrude_z(cs_in, z0 + p.dice_tray_floor, z1 + 2.0) + pocket_lead_in(cs_in, z1, 0.6))

    # Pull tab: north wall rises tab_h above the rim, rounded top corners (prints upright, no supports)
    tw = p.tab_w
    prof = cs_rounded_rect(-tw / 2.0, z1 - 0.8, tw / 2.0, z1 + p.tab_h, r_fl=0.0, r_fr=0.0, r_br=2.0, r_bl=2.0)
    tab = m3d.Manifold.extrude(prof, t).rotate([90.0, 0.0, 0.0]).translate([0.5 * (x0 + x1), y1, 0.0])
    return tray + tab


def build_lid(p: BoxParams) -> m3d.Manifold:
    """Telescoping Poka-Yoke lid with retention plateaus, side detent grooves and grip ledges."""
    w, l = p.inner_w, p.inner_l
    wu = p.base_upper_wall
    wo = wu + p.lid_offset_per_side
    wi = wu + p.lid_xy_clear

    outer = chamfered_prism_top(_outline(p, wo, 0.0), p.plinth_h, p.box_total_h, p.lid_top_chamfer)
    cs_in = _outline(p, wi, p.lid_wall)
    cavity = extrude_z(cs_in, p.plinth_h - 1.0, p.lid_inner_ceiling_z)
    entry_flare = m3d.Manifold.batch_hull([
        extrude_z(cs_in.offset(0.6, m3d.JoinType.Round), p.plinth_h - 0.5, p.plinth_h + 0.01),
        extrude_z(cs_in, p.plinth_h + 0.8, p.plinth_h + 0.81),
    ])

    grooves = [
        detent_ridge(p.detent_len + 2.0, p.detent_h + 0.4, p.detent_groove_depth, axis="y")
        .rotate([0.0, 0.0, 180.0]).translate([-wi, l / 2.0, p.detent_z_center]),
        detent_ridge(p.detent_len + 2.0, p.detent_h + 0.4, p.detent_groove_depth, axis="y")
        .translate([w + wi, l / 2.0, p.detent_z_center]),
    ]

    # Side finger-lift ledges (recess + 45 deg bevel -> support-free when the lid prints upside-down)
    g_y0 = 0.5 * l - 0.5 * p.grip_len
    g_y1 = g_y0 + p.grip_len
    grips = []
    for is_right in (False, True):
        gx_out = (w + wo) if is_right else -wo
        gx_in = gx_out - p.grip_depth if is_right else gx_out + p.grip_depth
        x_lo, x_hi = (gx_in, gx_out + 1.0) if is_right else (gx_out - 1.0, gx_in)
        cs_g = cs_rounded_rect(x_lo, g_y0, x_hi, g_y1, 0.2)
        cs_g_out = cs_rounded_rect(
            gx_out - 0.05 if is_right else gx_out - 1.0, g_y0 + 2.0,
            gx_out + 1.0 if is_right else gx_out + 0.05, g_y1 - 2.0, 0.1)
        grips.append(extrude_z(cs_g, p.plinth_h - 0.5, p.grip_z_top))
        grips.append(m3d.Manifold.batch_hull([
            extrude_z(cs_g, p.grip_z_top - 0.01, p.grip_z_top),
            extrude_z(cs_g_out, p.grip_z_top + p.grip_depth - 0.01, p.grip_z_top + p.grip_depth),
        ]))

    shell = outer - m3d.Manifold.batch_boolean([cavity, entry_flare, *grooves, *grips], m3d.OpType.Add)

    # Retention plateaus: each zone's ceiling sits vert_clear above its tallest item
    zc = p.lid_inner_ceiling_z + 0.5
    big = 10.0
    zones = [
        # (x0, y0, x1, y1, z_bottom)
        (p.card_bay_w + 0.4, -big, p.col_x0 - 0.6, l + big, p.holder_top_z + p.vert_clear),  # holders
        (p.col_x0 - 0.6, -big, w + big, p.tray_bay_y0, p.token_top_z + p.vert_clear),         # tokens
        (p.col_x0 - 0.6, p.tray_bay_y0, w + big, l - 4.0, p.tray_top_z + p.vert_clear),       # tray (clear of tab)
    ]
    plats = [
        extrude_z(m3d.CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0]), zb, zc)
        for x0, y0, x1, y1, zb in zones
    ]
    plateaus = m3d.Manifold.batch_boolean(plats, m3d.OpType.Add) ^ extrude_z(cs_in, 0.0, zc)
    return shell + plateaus


# ---------------------------------------------------------------------------
# Dummy Components for Exact Clearance & Overlap Verification
# ---------------------------------------------------------------------------

def build_dummy_components(p: BoxParams) -> dict[str, list[m3d.Manifold]]:
    """Exact solids for all 34 game pieces in their stored positions."""
    z0 = p.item_floor_z
    cy_deck = p.card_bay_l / 2.0
    cs_deck = cs_rounded_rect(
        p.deck_cx - p.card_wid / 2.0, cy_deck - p.card_len / 2.0,
        p.deck_cx + p.card_wid / 2.0, cy_deck + p.card_len / 2.0, p.card_corner_r)
    deck = [extrude_z(cs_deck, z0, z0 + p.card_h)]

    cs_h = m3d.CrossSection.square([p.holder_wid, p.holder_len], center=True).translate(
        [p.holder_cx, p.inner_l / 2.0])
    holders = [extrude_z(cs_h, z0 + i * p.holder_h, z0 + (i + 1) * p.holder_h) for i in range(p.holder_count)]

    tokens = [
        m3d.Manifold.cylinder(p.token_thk, p.token_dia / 2.0, p.token_dia / 2.0, 48)
        .rotate([-90.0, 0.0, 0.0])
        .translate([p.col_cx, p.token_axial_clear / 2.0 + i * p.token_thk, p.token_center_z])
        for i in range(p.token_count)
    ]

    x0, y0, tz0 = tray_origin(p)
    ix0 = x0 + p.dice_tray_wall + (p.dice_tray_inner_w - p.dice_cols * p.die_size) / 2.0
    iy0 = y0 + p.dice_tray_wall + (p.dice_tray_inner_l - p.dice_rows * p.die_size) / 2.0
    iz0 = tz0 + p.dice_tray_floor
    slots = [(c, r, k) for k in range(p.dice_layers) for r in range(p.dice_rows) for c in range(p.dice_cols)]
    # 20 places, 18 dice: leave the two top-layer places at the front (south) end empty
    slots = [s for s in slots if not (s[2] == p.dice_layers - 1 and s[1] == 0)][: p.die_count]
    dice = [
        m3d.Manifold.cube([p.die_size] * 3).translate(
            [ix0 + c * p.die_size, iy0 + r * p.die_size, iz0 + k * p.die_size])
        for c, r, k in slots
    ]
    assert len(dice) == p.die_count

    return {"deck": deck, "holders": holders, "tokens": tokens, "dice": dice}

# ---------------------------------------------------------------------------
# Print Orientation, Plates & STL Export / Verification
# ---------------------------------------------------------------------------

def orient_for_print(part: m3d.Manifold, flip_z: bool = False) -> m3d.Manifold:
    """Shift part to sit cleanly on Z = 0, centered around XY >= 0."""
    if flip_z:
        part = part.rotate([180.0, 0.0, 0.0])
    bb = part.bounding_box()
    return part.translate([-bb[0], -bb[1], -bb[2]])


def write_binary_stl(manifold_obj: m3d.Manifold, path: Path) -> tuple[int, int]:
    """Write a manifold3d Manifold to a compact binary STL file.

    Returns (vertex_count, triangle_count).
    """
    mesh = manifold_obj.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float32)
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)

    p0 = verts[tris[:, 0]]
    p1 = verts[tris[:, 1]]
    p2 = verts[tris[:, 2]]
    cross = np.cross(p1 - p0, p2 - p0)
    norms = np.linalg.norm(cross, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    unit_normals = (cross / norms).astype(np.float32)

    # Structured numpy array for instant binary STL write (50 bytes per triangle)
    stl_dtype = np.dtype([
        ("normal", "<f4", (3,)),
        ("v0", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("attr", "<u2"),
    ])
    records = np.empty(len(tris), dtype=stl_dtype)
    records["normal"] = unit_normals
    records["v0"] = p0
    records["v1"] = p1
    records["v2"] = p2
    records["attr"] = 0

    path.parent.mkdir(parents=True, exist_ok=True)
    header = b"Binary STL generated by ergo_box/generate_box.py (manifold3d)".ljust(80, b"\x00")[:80]
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        f.write(records.tobytes())

    return len(verts), len(tris)


def verify_watertight_stl(path: Path) -> dict[str, object]:
    """Verify binary STL on disk is strictly watertight (every directed edge has exact twin)."""
    with open(path, "rb") as f:
        f.read(80)
        tri_count = struct.unpack("<I", f.read(4))[0]
        raw = f.read()
    expected_bytes = tri_count * 50
    assert len(raw) == expected_bytes, f"{path}: byte mismatch {len(raw)} != {expected_bytes}"

    stl_dtype = np.dtype([
        ("normal", "<f4", (3,)),
        ("v0", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("attr", "<u2"),
    ])
    data = np.frombuffer(raw, dtype=stl_dtype)
    v = np.stack([data["v0"], data["v1"], data["v2"]], axis=1)  # (N, 3, 3)

    # Weld exact binary STL float32 vertex coordinates
    _, inv = np.unique(v.reshape(-1, 3), axis=0, return_inverse=True)
    tri_idx = inv.reshape(-1, 3)

    # Build directed half-edges (a, b), (b, c), (c, a)
    e0 = np.stack([tri_idx[:, 0], tri_idx[:, 1]], axis=1)
    e1 = np.stack([tri_idx[:, 1], tri_idx[:, 2]], axis=1)
    e2 = np.stack([tri_idx[:, 2], tri_idx[:, 0]], axis=1)
    edges = np.concatenate([e0, e1, e2], axis=0)

    # Every undirected edge must appear exactly twice, once in each direction
    u_min = np.minimum(edges[:, 0], edges[:, 1])
    u_max = np.maximum(edges[:, 0], edges[:, 1])
    undirected = np.stack([u_min, u_max], axis=1)
    _, counts = np.unique(undirected, axis=0, return_counts=True)
    non_manifold_edges = int(np.sum(counts != 2))

    # Signed volume check via divergence theorem
    p0 = v[:, 0, :].astype(np.float64)
    p1 = v[:, 1, :].astype(np.float64)
    p2 = v[:, 2, :].astype(np.float64)
    signed_vol = float(np.sum(np.einsum("ij,ij->i", p0, np.cross(p1, p2))) / 6.0)

    return {
        "triangles": tri_count,
        "non_manifold_or_boundary_edges": non_manifold_edges,
        "signed_volume_mm3": signed_vol,
        "watertight": (non_manifold_edges == 0 and signed_vol > 0.0),
    }


def check_overhangs(part: m3d.Manifold, max_overhang_deg: float = 45.0) -> tuple[int, float]:
    """Check a print-oriented part (resting at Z=0) for unsupported downward overhangs.

    Returns (bad_triangle_count, worst_angle_deg_from_vertical).
    Downward faces resting on the build plate (z_max <= 0.05) are excluded.
    """
    mesh = part.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)
    p0 = verts[tris[:, 0]]
    p1 = verts[tris[:, 1]]
    p2 = verts[tris[:, 2]]
    cross = np.cross(p1 - p0, p2 - p0)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    norms = np.where(areas > 1e-8, 2.0 * areas, 1.0)
    nz = cross[:, 2] / norms
    z_max = np.maximum(np.maximum(p0[:, 2], p1[:, 2]), p2[:, 2])

    # A downward-facing surface has nz < 0. An overhang angle from vertical is arcsin(-nz).
    # Support-free threshold: angle from vertical <= max_overhang_deg -> nz >= -sin(max_overhang_deg)
    # Wait: vertical wall has nz = 0 (angle from vertical = 0 deg).
    # Horizontal roof facing down has nz = -1 (angle from vertical = 90 deg).
    # So overhang angle from vertical = arcsin(clip(-nz, 0, 1)).
    limit_nz = -math.sin(math.radians(max_overhang_deg)) - 1e-4
    elevated = z_max > 0.05
    tiny_area = areas > 1e-5
    bad = elevated & tiny_area & (nz < limit_nz)
    bad_count = int(np.sum(bad))
    worst_deg = 0.0
    down_mask = elevated & tiny_area & (nz < -1e-4)
    if np.any(down_mask):
        worst_deg = float(math.degrees(math.asin(min(1.0, float(np.max(-nz[down_mask]))))))
    return bad_count, worst_deg


def verify_all(p: BoxParams, base: m3d.Manifold, lid: m3d.Manifold, tray: m3d.Manifold) -> None:
    """Run exhaustive geometric, topological, interference, and printability checks."""
    print("=== Geometric & Ergonomic Verification ===")
    parts = {"base": base, "lid": lid, "dice_tray": tray}
    for name, m in parts.items():
        assert m.status() == m3d.Error.NoError, f"{name} has manifold error: {m.status()}"
        shells = m.decompose()
        assert len(shells) == 1, f"{name} is not a single connected solid ({len(shells)} shells)"
        bb = m.bounding_box()
        dims = (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2])
        print(
            f"  [OK] {name:10s}: vol={m.volume():8.1f} mm^3 | genus={m.genus()} | "
            f"dims=({dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f}) mm"
        )

    # 1. Zero-overlap checks among structural parts in assembled (closed) state
    pairs = [("base", base, "lid", lid), ("base", base, "dice_tray", tray), ("lid", lid, "dice_tray", tray)]
    for n1, m1, n2, m2 in pairs:
        inter = m1 ^ m2
        assert inter.volume() < 1e-5, f"OVERLAP detected between {n1} and {n2}: vol={inter.volume():.4f}"
        if n1 == "base":
            # Verify lifting seated part (lid or dice_tray) by 0.02 mm off its floor/plinth yields strictly empty
            assert (m1 ^ m2.translate([0.0, 0.0, 0.02])).is_empty(), f"{n1}/{n2} non-coplanar interference!"
            print(f"  [OK] Zero overlap: {n1} ^ {n2} (flush seating vol={inter.volume():.6f} mm^3, +0.02 mm lift = empty)")
        else:
            assert inter.is_empty(), f"OVERLAP detected between {n1} and {n2}: vol={inter.volume():.4f}"
            print(f"  [OK] Zero overlap: {n1} ^ {n2} = empty (0.000 mm^3)")

    # 2. Zero-overlap checks for ALL 34 dummy game components vs all 3 structural parts & each other
    comps = build_dummy_components(p)
    all_comp_solids = []
    for cname, clist in comps.items():
        for idx, cm in enumerate(clist):
            all_comp_solids.append((f"{cname}[{idx}]", cm))

    struct_union = base + lid + tray
    for label, cm in all_comp_solids:
        hit = struct_union ^ cm
        assert hit.volume() < 1e-5, f"Component {label} collides with box structure! vol={hit.volume():.4f}"
    print(f"  [OK] All {len(all_comp_solids)} dummy components clear Base + Tray + Lid (0.000 mm^3 penetration)")

    # Verify components don't penetrate each other (allowing exact coplanar face seating of stacked holders/dice)
    for i in range(len(all_comp_solids)):
        for j in range(i + 1, len(all_comp_solids)):
            l1, m1 = all_comp_solids[i]
            l2, m2 = all_comp_solids[j]
            hit = m1 ^ m2
            assert hit.volume() < 1e-5, f"Component overlap between {l1} and {l2}! vol={hit.volume():.4f}"
    print("  [OK] Zero component-to-component volumetric overlap across all 34 pieces")

    # 3. Minimum clearance telemetry (bounding gaps between components & structure)
    print(f"  [OK] Min gap base <-> dice_tray: {base.min_gap(tray, 2.0):.3f} mm")
    print(f"  [OK] Min gap lid <-> deck:       {lid.min_gap(comps['deck'][0], 3.0):.3f} mm")
    print(f"  [OK] Min gap lid <-> holder[3]:  {lid.min_gap(comps['holders'][-1], 3.0):.3f} mm")
    print(f"  [OK] Min gap lid <-> token[0]:   {lid.min_gap(comps['tokens'][0], 3.0):.3f} mm")
    print(f"  [OK] Min gap lid <-> dice_tray:  {lid.min_gap(tray, 3.0):.3f} mm")

    # 4. Poka-Yoke check: prove 180-deg reversed lid CANNOT close onto base!
    bb_l = lid.bounding_box()
    cx_l = (bb_l[0] + bb_l[3]) / 2.0
    cy_l = (bb_l[1] + bb_l[4]) / 2.0
    lid_reversed = lid.translate([-cx_l, -cy_l, 0.0]).rotate([0.0, 0.0, 180.0]).translate([cx_l, cy_l, 0.0])
    poka_hit = m3d.Manifold.batch_boolean([base, lid_reversed], m3d.OpType.Intersect)
    assert not poka_hit.is_empty(), "Poka-Yoke failed: reversed lid did not interfere!"
    print(f"  [OK] Poka-Yoke verified: reversed (180-deg) lid physically blocked (overlap={poka_hit.volume():.1f} mm^3)")

    # 5. Overhang & 200x200 build plate checks in print orientations
    print_parts = {
        "base": orient_for_print(base, flip_z=False),
        "dice_tray": orient_for_print(tray, flip_z=False),
        "lid": orient_for_print(lid, flip_z=True),
    }
    for name, pm in print_parts.items():
        bad_cnt, worst_deg = check_overhangs(pm, max_overhang_deg=45.5)
        bb = pm.bounding_box()
        dx, dy, dz = bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]
        assert dx <= 200.0 and dy <= 200.0, f"{name} exceeds 200x200 bed: {dx:.1f}x{dy:.1f}"
        assert bad_cnt == 0, f"{name} has {bad_cnt} overhang triangles > 45.5 deg (worst={worst_deg:.1f} deg)!"
        print(
            f"  [OK] Print check {name:10s}: {dx:.1f} x {dy:.1f} x {dz:.1f} mm (<=200x200) | "
            f"0 overhangs > 45 deg (max slope={worst_deg:.1f} deg)"
        )


def generate_all(out_dir: Path | None = None) -> dict[str, object]:
    """Build, verify, and export all binary STL files."""
    if out_dir is None:
        out_dir = Path(__file__).resolve().parent / "stl"
    p = BoxParams()
    base = build_base(p)
    tray = build_dice_tray(p)
    lid = build_lid(p)

    verify_all(p, base, lid, tray)

    # Orient individual printable parts cleanly on Z = 0
    p_base = orient_for_print(base, flip_z=False)
    p_tray = orient_for_print(tray, flip_z=False)
    p_lid = orient_for_print(lid, flip_z=True)

    # Build combined plate: Base + Dice Tray (tray turned 90 deg, placed in front of the base)
    bb_b = p_base.bounding_box()
    gap = 8.0
    p_tray_flat = orient_for_print(p_tray.rotate([0.0, 0.0, 90.0]))
    p_tray_shifted = p_tray_flat.translate([0.0, bb_b[4] + gap, 0.0])
    plate_base_and_tray = p_base + p_tray_shifted
    bb_pt = plate_base_and_tray.bounding_box()
    assert (bb_pt[3] - bb_pt[0]) <= 200.0 and (bb_pt[4] - bb_pt[1]) <= 200.0

    # Combined 3-part reference plate (larger build plate layout)
    p_lid_shifted = p_lid.translate([bb_pt[3] + gap, 0.0, 0.0])
    plate_all = plate_base_and_tray + p_lid_shifted

    exports = {
        "base.stl": p_base,
        "dice_tray.stl": p_tray,
        "lid.stl": p_lid,
        "plate_base_and_tray.stl": plate_base_and_tray,
        "plate_all_parts.stl": plate_all,
    }

    print("\n=== Binary STL Export & Watertightness Audit ===")
    for fname, m in exports.items():
        stl_path = out_dir / fname
        verts, tris = write_binary_stl(m, stl_path)
        audit = verify_watertight_stl(stl_path)
        assert audit["watertight"], f"{fname} failed watertight check: {audit}"
        bb = m.bounding_box()
        print(
            f"  [OK] {fname:26s}: {verts:6d} verts | {tris:6d} tris | "
            f"non-manifold={audit['non_manifold_or_boundary_edges']} | "
            f"vol={audit['signed_volume_mm3']:8.1f} mm^3 | "
            f"bbox=({bb[3]-bb[0]:.1f}x{bb[4]-bb[1]:.1f}x{bb[5]-bb[2]:.1f})"
        )

    return {
        "params": p,
        "base": base,
        "lid": lid,
        "tray": tray,
        "p_base": p_base,
        "p_lid": p_lid,
        "p_tray": p_tray,
        "plate_base_and_tray": plate_base_and_tray,
        "plate_all": plate_all,
    }


if __name__ == "__main__":
    generate_all()
