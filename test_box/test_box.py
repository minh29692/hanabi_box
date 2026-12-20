"""Parametric CAD generator & 2D cross-section renderer for the compact Hanabi Test Box.

Ultra-compact dice-cavity-only 1:1 mechanical verification print (32.5 x 74.7 x 27.7 mm closed)
importing all shared wall thicknesses, clearances, corners, cutout profiles, and snap tolerances
directly from ../box.py.

Differences vs full box:
  - Shortened to 27.7 mm closed (BOX_HEIGHT = 25.6 mm, flush with 2-high dice ledges; lid = 23.2 mm)
  - Twin 11 mm right (+X) cutouts omitted so all 4 symmetric snaps sit cleanly on solid +/-X walls
    at y = +/-18.0 mm (offset away from the centered y = 0 bottom thumb cutouts!)

Generates:
  - test_box.stl      : inner test box (32.5 x 74.7 x 25.6 mm, upright)
  - test_lid.stl      : 180° symmetric telescoping lid (32.5 x 74.7 x 23.2 mm, upside down)
  - test_plate.stl    : both parts arranged side-by-side on one 73.0 x 74.7 mm build plate
  - sec_top_down.png  : 2D top-down plan cross-section (Z = 13.5 mm)
  - sec_side.png      : 2D side cross-section (Y = 18.0 mm) + 1 mm snap/plinth zoom

Usage:
    .venv/bin/python test_box/test_box.py
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
import box as bx  # noqa: E402

# ---------------------------------------------------------------------------
# Derived test-box dimensions (shared tolerances 1:1 with ../box.py)
# ---------------------------------------------------------------------------

TEST_INNER_LEN = bx.DICE_POCKET_LEN                             # 24.80 mm
TEST_INNER_WIDTH = bx.INNER_WIDTH                               # 67.00 mm
TEST_BOX_BODY_LEN = TEST_INNER_LEN + 2.0 * bx.BOX_WALL          # 28.80 mm
TEST_BOX_BODY_WIDTH = TEST_INNER_WIDTH + 2.0 * bx.BOX_WALL      # 71.00 mm
TEST_OUTER_LEN = TEST_BOX_BODY_LEN + 2.0 * bx.LID_STEP          # 32.50 mm
TEST_OUTER_WIDTH = TEST_BOX_BODY_WIDTH + 2.0 * bx.LID_STEP      # 74.70 mm

# Compact height: inner box rim flush with Z = 25.6 mm dice top -> 27.7 mm closed!
TEST_BOX_HEIGHT = bx.DICE_TOP_Z                                 # 25.60 mm
TEST_LID_CEIL_Z = TEST_BOX_HEIGHT + bx.LID_TOP_GAP              # 25.90 mm (0.7 mm above 2-high dice)
TEST_CLOSED_HEIGHT = TEST_LID_CEIL_Z + bx.LID_PLATE             # 27.70 mm
TEST_LID_H = TEST_CLOSED_HEIGHT - bx.PLINTH_H                   # 23.20 mm

# 4x symmetric snap detents on solid +/-X walls, offset from centered y = 0 thumb cutouts!
# Thumb cutout spans y = -8.5 .. +8.5 mm (mouth); snap grooves span +/-12.7 .. +/-23.3 mm (4.2 mm clear!)
TEST_SNAP_Y_OFFSET = 18.0


# ---------------------------------------------------------------------------
# 1. Test Inner Box (32.5 x 74.7 x 25.6 mm, upright on bed at Z = 0)
# ---------------------------------------------------------------------------

def build_test_box() -> m3d.Manifold:
    ohx = TEST_OUTER_LEN / 2.0           # 16.25
    ohy = TEST_OUTER_WIDTH / 2.0         # 37.35
    bhx = TEST_BOX_BODY_LEN / 2.0        # 14.40
    bhy = TEST_BOX_BODY_WIDTH / 2.0      # 35.50
    ix0 = -TEST_INNER_LEN / 2.0          # -12.40
    ix1 = +TEST_INNER_LEN / 2.0          # +12.40
    iy0 = -TEST_INNER_WIDTH / 2.0        # -33.50
    iy1 = +TEST_INNER_WIDTH / 2.0        # +33.50

    # 1. Bottom plinth (Z = 0 .. 4.5 mm) matching lid footprint flush + 0.5 mm bed chamfer
    plinth = bx.loft_rings([
        (0.0, bx.rounded_rect_ring(
            -ohx + bx.BOTTOM_CHAMFER, ohx - bx.BOTTOM_CHAMFER,
            -ohy + bx.BOTTOM_CHAMFER, ohy - bx.BOTTOM_CHAMFER,
            bx.OUTER_CORNER_R - bx.BOTTOM_CHAMFER,
        )),
        (bx.BOTTOM_CHAMFER, bx.rounded_rect_ring(-ohx, ohx, -ohy, ohy, bx.OUTER_CORNER_R)),
        (bx.PLINTH_H, bx.rounded_rect_ring(-ohx, ohx, -ohy, ohy, bx.OUTER_CORNER_R)),
    ])

    # 2. Inner box body (Z = 4.0 .. 25.6 mm) with 0.6 mm top lead-in chamfer for lid
    top_ch = 0.6
    body = bx.loft_rings([
        (bx.PLINTH_H - 0.5, bx.rounded_rect_ring(-bhx, bhx, -bhy, bhy, bx.BODY_CORNER_R)),
        (TEST_BOX_HEIGHT - top_ch, bx.rounded_rect_ring(-bhx, bhx, -bhy, bhy, bx.BODY_CORNER_R)),
        (TEST_BOX_HEIGHT, bx.rounded_rect_ring(
            -bhx + top_ch, bhx - top_ch,
            -bhy + top_ch, bhy - top_ch,
            bx.BODY_CORNER_R - top_ch,
        )),
    ])
    box = plinth + body

    # 3. Cut snug 20-dice pocket (24.8 x 61.2 mm, Z = 1.2 .. 25.6 mm, R1.2 corners)
    #    Leaves full-height 4.9 mm (2.0 wall + 2.9 ledge) front & back walls!
    dy0 = iy0 + bx.DICE_LEDGE_Y          # -30.60
    dy1 = iy1 - bx.DICE_LEDGE_Y          # +30.60
    dice_cavity = bx.loft_rings([
        (bx.DICE_FLOOR, bx.rounded_rect_ring(ix0, ix1, dy0, dy1, bx.DICE_POCKET_CORNER_R)),
        (TEST_BOX_HEIGHT + 1.0, bx.rounded_rect_ring(ix0, ix1, dy0, dy1, bx.DICE_POCKET_CORNER_R)),
    ])
    box = box - dice_cavity

    # 4. Cut front & back (+/-Y) 11.0 mm anti-fallout dice finger U-cutouts (Z = 5.0 .. 25.6 mm)
    #    Twin right (+X) cutouts are omitted on this test print so +/-X walls host 4 clean snaps.
    dice_side_poly = bx.u_notch_poly(
        0.0, bx.DICE_SIDE_CUTOUT_W, bx.CUTOUT_BOT_Z, TEST_BOX_HEIGHT,
        bx.DICE_CUTOUT_BOT_R, bx.DICE_CUTOUT_TOP_R,
    )
    cutouts = [
        bx.extrude_xz(dice_side_poly, dy1 - 0.5, bhy + 1.0),
        bx.extrude_xz(dice_side_poly, -bhy - 1.0, dy0 + 0.5),
    ]
    box = box - m3d.Manifold.batch_boolean(cutouts, m3d.OpType.Add)

    # 5. Add 4x symmetric 45° snap detent bumps at y = +/-18.0 mm on solid +/-X walls (Z = 8.5 .. 10.6)
    bz0 = bx.SNAP_Z_BOT
    bz3 = bx.SNAP_Z_BOT + bx.SNAP_HEIGHT
    flank = bx.SNAP_PROUD
    bz1 = bz0 + flank
    bz2 = bz3 - flank
    bump_pos_x = [
        (bhx - 0.4, bz0),
        (bhx, bz0),
        (bhx + bx.SNAP_PROUD, bz1),
        (bhx + bx.SNAP_PROUD, bz2),
        (bhx, bz3),
        (bhx - 0.4, bz3),
    ]
    bump_neg_x = [(-x, z) for (x, z) in reversed(bump_pos_x)]
    bumps = []
    for sy in (-TEST_SNAP_Y_OFFSET, +TEST_SNAP_Y_OFFSET):
        bumps.append(bx.extrude_xz(bump_pos_x, sy - bx.SNAP_LEN / 2.0, sy + bx.SNAP_LEN / 2.0))
        bumps.append(bx.extrude_xz(bump_neg_x, sy - bx.SNAP_LEN / 2.0, sy + bx.SNAP_LEN / 2.0))
    box = m3d.Manifold.batch_boolean([box, *bumps], m3d.OpType.Add)
    return box


# ---------------------------------------------------------------------------
# 2. Symmetric Test Telescoping Lid (32.5 x 74.7 x 23.2 mm, print upside down)
# ---------------------------------------------------------------------------

def build_test_lid() -> m3d.Manifold:
    ohx = TEST_OUTER_LEN / 2.0           # 16.25
    ohy = TEST_OUTER_WIDTH / 2.0         # 37.35
    ihx = ohx - bx.LID_WALL              # 14.65 (0.25 mm clear of 14.40 box body)
    ihy = ohy - bx.LID_WALL              # 35.75 (0.25 mm clear of 35.50 box body)
    lid_h = TEST_LID_H                   # 23.20

    # 1. Outer telescoping hood (uniform R4.0 corners, 0.6 mm top chamfer)
    outer = bx.loft_rings([
        (0.0, bx.rounded_rect_ring(
            -ohx + bx.LID_TOP_CHAMFER, ohx - bx.LID_TOP_CHAMFER,
            -ohy + bx.LID_TOP_CHAMFER, ohy - bx.LID_TOP_CHAMFER,
            bx.OUTER_CORNER_R - bx.LID_TOP_CHAMFER,
        )),
        (bx.LID_TOP_CHAMFER, bx.rounded_rect_ring(-ohx, ohx, -ohy, ohy, bx.OUTER_CORNER_R)),
        (lid_h, bx.rounded_rect_ring(-ohx, ohx, -ohy, ohy, bx.OUTER_CORNER_R)),
    ])

    # 2. Inner cavity (1.8 mm rigid flat top plate, 0.5 mm root fillet, 0.4 mm mouth lead-in)
    cavity_rings: list[tuple[float, np.ndarray]] = []
    for k in range(bx.FILLET_STEPS + 1):
        theta = (math.pi / 2.0) * (k / bx.FILLET_STEPS)
        z = bx.LID_PLATE + bx.LID_ROOT_FILLET * (1.0 - math.cos(theta))
        inset = bx.LID_ROOT_FILLET * (1.0 - math.sin(theta))
        cavity_rings.append((
            z,
            bx.rounded_rect_ring(-ihx + inset, ihx - inset, -ihy + inset, ihy - inset, bx.LID_INNER_R - inset),
        ))
    mouth_ch = 0.4
    cavity_rings.append((lid_h - mouth_ch, bx.rounded_rect_ring(-ihx, ihx, -ihy, ihy, bx.LID_INNER_R)))
    cavity_rings.append((
        lid_h + 0.5,
        bx.rounded_rect_ring(
            -ihx - mouth_ch, ihx + mouth_ch,
            -ihy - mouth_ch, ihy + mouth_ch,
            bx.LID_INNER_R + mouth_ch,
        ),
    ))
    lid = outer - bx.loft_rings(cavity_rings)

    # 3. Cut 4x symmetric snap grooves inside +/-X inner walls at y = +/-18.0 mm
    rz_lo = TEST_CLOSED_HEIGHT - (bx.SNAP_Z_BOT + bx.SNAP_HEIGHT) - bx.RECESS_CLEAR_Z
    rz_hi = TEST_CLOSED_HEIGHT - bx.SNAP_Z_BOT + bx.RECESS_CLEAR_Z
    rf = bx.RECESS_DEPTH
    rec_pos_x = [
        (ihx - 0.5, rz_lo - rf),
        (ihx, rz_lo - rf),
        (ihx + bx.RECESS_DEPTH, rz_lo),
        (ihx + bx.RECESS_DEPTH, rz_hi),
        (ihx, rz_hi + rf),
        (ihx - 0.5, rz_hi + rf),
    ]
    rec_neg_x = [(-x, z) for (x, z) in reversed(rec_pos_x)]
    recesses = []
    for sy in (-TEST_SNAP_Y_OFFSET, +TEST_SNAP_Y_OFFSET):
        recesses.append(bx.extrude_xz(rec_pos_x, sy - bx.RECESS_LEN / 2.0, sy + bx.RECESS_LEN / 2.0))
        recesses.append(bx.extrude_xz(rec_neg_x, sy - bx.RECESS_LEN / 2.0, sy + bx.RECESS_LEN / 2.0))

    # 4. Cut 2x shallow 14.0 x 4.5 mm bottom thumb cutouts centered at y = 0 on +/-X walls
    lid_notch_poly = bx.u_notch_poly(
        cx=0.0,
        width=bx.LID_NOTCH_W,
        z_bot=lid_h - bx.LID_NOTCH_H,
        z_top=lid_h,
        r_bot=bx.LID_NOTCH_BOT_R,
        r_top=bx.LID_NOTCH_TOP_R,
    )
    lid_notches = [
        bx.extrude_yz(lid_notch_poly, ihx - 1.0, ohx + 1.0),
        bx.extrude_yz(lid_notch_poly, -ohx - 1.0, -ihx + 1.0),
    ]

    lid = lid - m3d.Manifold.batch_boolean([*recesses, *lid_notches], m3d.OpType.Add)
    return lid


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def verify_test_assembly(tbox: m3d.Manifold, tlid: m3d.Manifold) -> None:
    lid_closed = tlid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, TEST_CLOSED_HEIGHT + 0.001])
    ov = (tbox ^ lid_closed).volume()
    assert ov < 1e-6, f"test_box/test_lid overlap: {ov}"

    lid_180 = lid_closed.rotate([0.0, 0.0, 180.0])
    ov_180 = (tbox ^ lid_180).volume()
    assert ov_180 < 1e-6, f"180° symmetric lid overlap: {ov_180}"

    closed_all = tbox + lid_closed
    cb = closed_all.bounding_box()
    print(
        f"{'closed assembly':16s} | size={cb[3]-cb[0]:.2f} x {cb[4]-cb[1]:.2f} x {cb[5]-cb[2]:.2f} mm | "
        f"ov={ov:.6f} | 180° lid sym ov={ov_180:.6f} (OK)"
    )

    for nm, s in (("test_box", tbox), ("test_lid", tlid)):
        ovh = bx.max_overhang_deg(s)
        assert ovh <= 45.5, f"{nm} overhang {ovh:.1f}° > 45.5°!"

    # Verify 20x 12 mm d6 dice (2 x 5 x 2) inside pocket with 0.000000 overlap
    dice_list = []
    for ix in range(2):
        dx = -12.0 + ix * 12.0 + 0.001
        for iy in range(5):
            dy = -30.0 + iy * 12.0 + 0.001
            for iz in range(2):
                dz = bx.DICE_FLOOR + iz * 12.0 + 0.001
                dice_list.append(m3d.Manifold.cube([11.998, 11.998, 11.998]).translate([dx, dy, dz]))
    dice_all = m3d.Manifold.batch_boolean(dice_list, m3d.OpType.Add)
    ov_dice = (dice_all ^ closed_all).volume()
    assert ov_dice < 1e-6, f"20 dice overlap: {ov_dice}"
    print(f"{'contents fit':16s} | 20x 12mm d6 dice (2x5x2, ov={ov_dice:.6f}, OK)")


# ---------------------------------------------------------------------------
# 2D Cross-Section Rendering (Top-Down + Side Cutaway, no 3D renders)
# ---------------------------------------------------------------------------

def _load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                idx = 1 if (bold and p.endswith("HelveticaNeue.ttc")) else 0
                return ImageFont.truetype(p, size=size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def _poly_area(p) -> float:
    a = 0.0
    for i in range(len(p)):
        x0, y0 = p[i]
        x1, y1 = p[(i + 1) % len(p)]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def _draw_polygons(draw, polys, to_px, fill, outline, width=2):
    for p in sorted(polys, key=lambda q: abs(_poly_area(q)), reverse=True):
        pts = [to_px(x, y) for x, y in p]
        f = fill if _poly_area(p) >= 0 else (255, 255, 255)
        draw.polygon(pts, fill=f)
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=width)


def _draw_dashed_poly(draw, pts, fill, width=2, dash=7, gap=4, closed=True):
    n = len(pts)
    for i in range(n if closed else n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist < 1e-6:
            continue
        dx, dy = (x1 - x0) / dist, (y1 - y0) / dist
        pos = 0.0
        while pos < dist:
            e = min(pos + dash, dist)
            draw.line([(x0 + dx * pos, y0 + dy * pos), (x0 + dx * e, y0 + dy * e)], fill=fill, width=width)
            pos += dash + gap


def _draw_callout(draw, pt, box_center, lines, font, font_bold, accent=(205, 42, 42)):
    pad_x, pad_y, line_gap = 10, 7, 4
    widths, heights = [], []
    for i, line in enumerate(lines):
        f = font_bold if i == 0 else font
        bb = draw.textbbox((0, 0), line, font=f)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])
    bw = max(widths) + 2 * pad_x
    bh = sum(heights) + line_gap * (len(lines) - 1) + 2 * pad_y
    bx0, by0 = box_center[0] - bw / 2, box_center[1] - bh / 2
    bx1, by1 = bx0 + bw, by0 + bh
    lx = min(max(pt[0], bx0 + 12), bx1 - 12)
    ly = by1 if pt[1] > by1 else (by0 if pt[1] < by0 else pt[1])
    draw.line([(lx, ly), pt], fill=(35, 45, 58), width=2)
    r = 4.5
    draw.ellipse([pt[0] - r - 1.5, pt[1] - r - 1.5, pt[0] + r + 1.5, pt[1] + r + 1.5], fill=(255, 255, 255))
    draw.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=accent)
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=5, fill=(255, 255, 255), outline=(110, 125, 145), width=1)
    cy = by0 + pad_y
    for i, line in enumerate(lines):
        draw.text((bx0 + pad_x, cy), line, fill=(24, 32, 44), font=(font_bold if i == 0 else font))
        cy += heights[i] + line_gap


def _new_2d_canvas(title: str, W=1320, H=860):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 56], fill=(242, 246, 250))
    draw.line([(0, 56), (W, 56)], fill=(208, 218, 228), width=2)
    draw.text((24, 15), title, fill=(20, 28, 38), font=_load_font(21, bold=True))
    draw.rectangle([0, H - 50, W, H], fill=(242, 246, 250))
    draw.line([(0, H - 50), (W, H - 50)], fill=(208, 218, 228), width=2)
    return img, draw


def _slice_xz(solid: m3d.Manifold, y_plane: float):
    polys = solid.rotate([90.0, 0.0, 0.0]).slice(y_plane).to_polygons()
    return [[(x, -ny) for x, ny in reversed(p)] for p in polys]


def render_sec_top_down(tbox: m3d.Manifold, tlid: m3d.Manifold) -> Image.Image:
    W, H = 1320, 860
    z_snap_mid = bx.SNAP_Z_BOT + bx.SNAP_HEIGHT / 2.0  # 9.55 mm
    img, draw = _new_2d_canvas(
        f"Test Box Top-Down 2D Cross-Section (Z = {z_snap_mid:.2f} mm: 4x ±X Snaps, 20-Dice Pocket & ±Y Cutouts, 5 mm grid)",
        W, H,
    )
    f_lbl, f_lbl_b, f_leg = _load_font(14), _load_font(14, bold=True), _load_font(15, bold=True)

    sc, ox, oy = 8.4, W / 2.0, 440.0
    to_px = lambda x, y: (ox + x * sc, oy - y * sc)

    for x in range(-60, 61, 5):
        draw.line([to_px(x, -45), to_px(x, 45)], fill=(235, 240, 246), width=1)
    for y in range(-45, 46, 5):
        draw.line([to_px(-60, y), to_px(60, y)], fill=(235, 240, 246), width=1)

    lid_closed = tlid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, TEST_CLOSED_HEIGHT])

    # Draw lid FIRST so its interior white cutout never covers box or dice!
    _draw_polygons(draw, lid_closed.slice(z_snap_mid).to_polygons(), to_px, (216, 162, 108), (124, 74, 30))

    # Redraw interior grid lightly inside lid hole
    for x in range(-15, 16, 5):
        draw.line([to_px(x, -35), to_px(x, 35)], fill=(238, 242, 247), width=1)
    for y in range(-35, 36, 5):
        draw.line([to_px(-15, y), to_px(15, y)], fill=(238, 242, 247), width=1)

    # Draw 2 x 5 layer of 12 mm d6 dice centered inside 24.8 x 61.2 mm pocket
    for ix in range(2):
        for iy in range(5):
            dx0, dy0 = -12.0 + ix * 12.0, -30.0 + iy * 12.0
            p0, p1 = to_px(dx0 + 0.3, dy0 + 11.7), to_px(dx0 + 11.7, dy0 + 0.3)
            draw.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=4, fill=(214, 174, 250), outline=(112, 54, 178), width=2)

    # Draw inner test box section on top
    _draw_polygons(draw, tbox.slice(z_snap_mid).to_polygons(), to_px, (116, 158, 192), (34, 68, 98))

    # Overlay dashed markers for the centered y = 0 bottom thumb cutouts (Z = 4.5..9.0 mm below this slice)
    for sx in (-1.0, +1.0):
        x_in = sx * (TEST_OUTER_LEN / 2.0 - bx.LID_WALL)
        x_out = sx * (TEST_OUTER_LEN / 2.0)
        _draw_dashed_poly(
            draw,
            [to_px(x_in, -7.0), to_px(x_out, -7.0), to_px(x_out, +7.0), to_px(x_in, +7.0)],
            fill=(170, 42, 24), width=3, dash=5, gap=3, closed=True,
        )

    _draw_callout(
        draw, to_px(0.0, 33.5), (305, 125),
        ["Front & back 11.0 mm cutouts (Z = 5..25.6 mm)", "narrower than 12 mm die -> anti-fallout!"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, to_px(-9.0, 32.0), (240, 245),
        ["2.9 mm front & back ledges (full height)", "narrows Y: 67.0 -> 61.2 mm (zero rattle)"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, to_px(-14.65, 18.0), (235, 375),
        ["4x symmetric ±X snaps (y = ±18.0 mm)", "0.50 mm bump / 0.35 mm groove", "1.25 mm solid lid wall behind"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, to_px(-15.45, 0.0), (240, 525),
        ["Bottom thumb cutouts (y = -7..+7 mm)", "Z = 4.5..9.0 mm — offset 4.2 mm from snaps!"],
        f_lbl, f_lbl_b, accent=(170, 42, 24),
    )
    _draw_callout(
        draw, to_px(-15.45, -28.0), (245, 675),
        ["Telescoping lid (32.5 × 74.7 × 23.2 mm)", "1.6 mm wall + 0.25 mm sliding gap", "uniform R4.0 symmetric corners"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, to_px(14.65, 18.0), (1055, 290),
        ["Solid ±X walls (right cutouts omitted)", "clean 4-snap engagement away from", "both thumb cutouts & R4.0 corners"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, to_px(6.0, -14.0), (1055, 585),
        ["20× 12 mm d6 dice (2 × 5 × 2)", "24.8 × 61.2 × 24.4 mm snug pocket", "0.8 mm X / 1.2 mm Y / 0.7 mm Z play"],
        f_lbl, f_lbl_b,
    )

    lx, ly = 24, H - 35
    for fill, out, lbl in [
        ((116, 158, 192), (34, 68, 98), "Test inner box (2.0 mm)"),
        ((216, 162, 108), (124, 74, 30), "Symmetric lid (1.6 mm)"),
        ((214, 174, 250), (112, 54, 178), "20× 12 mm d6 dice"),
    ]:
        draw.rectangle([lx, ly, lx + 18, ly + 18], fill=fill, outline=out, width=2)
        draw.text((lx + 26, ly), lbl, fill=(24, 32, 44), font=f_leg)
        lx += 290
    _draw_dashed_poly(draw, [(lx, ly + 9), (lx + 34, ly + 9)], fill=(170, 42, 24), width=3, dash=5, gap=3, closed=False)
    draw.text((lx + 42, ly), "Bottom thumb cutouts (Z = 4.5..9.0 mm)", fill=(24, 32, 44), font=f_leg)
    return img


def render_sec_side(tbox: m3d.Manifold, tlid: m3d.Manifold) -> Image.Image:
    W, H = 1400, 820
    img, draw = _new_2d_canvas(
        "Test Box Side 2D Cross-Section (X-Z at Y = 18.0 mm through Snaps; 27.7 mm Closed Height)",
        W, H,
    )
    f_sub = _load_font(17, bold=True)
    f_lbl, f_lbl_b, f_leg = _load_font(14), _load_font(14, bold=True), _load_font(15, bold=True)

    split_x = 735
    draw.line([(split_x, 56), (split_x, H - 50)], fill=(215, 223, 232), width=2)

    lid_closed = tlid.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, TEST_CLOSED_HEIGHT])

    # ---- Panel A: Full X-Z Side Section at Y = 18.0 mm (right through the snaps!) ----
    draw.text((22, 72), "A. Full Side Section (Y = 18.0 mm through Snaps, 5 mm grid)", fill=(22, 30, 42), font=f_sub)
    sc_a, ox_a, oy_a = 11.4, 368.0, 615.0
    pt_a = lambda x, z: (ox_a + x * sc_a, oy_a - z * sc_a)

    for x in range(-25, 26, 5):
        draw.line([pt_a(x, -5), pt_a(x, 35)], fill=(235, 240, 246), width=1)
    for z in range(-5, 36, 5):
        draw.line([pt_a(-25, z), pt_a(25, z)], fill=(235, 240, 246), width=1)
    draw.line([pt_a(-25, 0), pt_a(25, 0)], fill=(70, 82, 98), width=2)

    # 2 x 2 stacked 12 mm dice inside 24.8 mm pocket
    for ix in range(2):
        for iz in range(2):
            dx0 = -12.0 + ix * 12.0
            dz0 = bx.DICE_FLOOR + iz * 12.0
            p0, p1 = pt_a(dx0 + 0.3, dz0 + 11.7), pt_a(dx0 + 11.7, dz0 + 0.3)
            draw.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=4, fill=(214, 174, 250), outline=(112, 54, 178), width=2)

    # Actual slices at Y = 18.0 mm
    _draw_polygons(draw, _slice_xz(tbox, TEST_SNAP_Y_OFFSET), pt_a, (116, 158, 192), (34, 68, 98))
    _draw_polygons(draw, _slice_xz(lid_closed, TEST_SNAP_Y_OFFSET), pt_a, (216, 162, 108), (124, 74, 30))

    # Overlay dashed bottom thumb cutout line (at Y = 0.0 mm, Z = 9.0 mm)
    for sx in (-1.0, +1.0):
        x_in = sx * (TEST_OUTER_LEN / 2.0 - bx.LID_WALL)
        x_out = sx * (TEST_OUTER_LEN / 2.0)
        _draw_dashed_poly(
            draw, [pt_a(x_in, 9.0), pt_a(x_out, 9.0)],
            fill=(170, 42, 24), width=3, dash=4, gap=3, closed=False,
        )

    z_snap_mid = bx.SNAP_Z_BOT + bx.SNAP_HEIGHT / 2.0
    _draw_callout(
        draw, pt_a(0.0, 26.8), (368, 165),
        ["1.8 mm rigid lid plate + 0.30 mm rim gap", "27.7 mm closed (0.7 mm over 2-high dice!)"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, pt_a(-15.4, 22.0), (100, 320),
        ["1.6 mm lid wall", "0.25 mm gap", "2.0 mm box wall"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, pt_a(-14.6, z_snap_mid), (96, 495),
        ["4x ±X snaps", "y = ±18.0 mm", f"Z = {bx.SNAP_Z_BOT:.1f}..{bx.SNAP_Z_BOT + bx.SNAP_HEIGHT:.1f}"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        draw, pt_a(15.45, 9.0), (642, 500),
        ["Thumb cutout", "at y = 0 (Z = 9)", "offset from snaps"],
        f_lbl, f_lbl_b, accent=(170, 42, 24),
    )
    _draw_callout(
        draw, pt_a(0.0, 0.6), (368, 705),
        ["1.2 mm dice floor (Z = 0..1.2 mm) + 4.5 mm flush plinth (32.5 mm outer)"],
        f_lbl, f_lbl_b,
    )

    # ---- Panel B: 1 mm Detail Zoom of Right Wall (Plinth, Snap & Offset Thumb Notch) ----
    draw.text((split_x + 22, 72), "B. Right-Wall Detail Zoom at Y = 18.0 mm (1 mm grid)", fill=(22, 30, 42), font=f_sub)
    sub_w, sub_h = W - split_x - 30, H - 175
    sub = Image.new("RGB", (sub_w, sub_h), (255, 255, 255))
    sd = ImageDraw.Draw(sub)
    sc_s = 22.0
    pt_s = lambda x, z: (36.0 + (x - 9.0) * sc_s, sub_h - 38.0 - z * sc_s)

    for x in range(9, 25):
        col = (222, 230, 240) if x % 5 == 0 else (240, 244, 248)
        sd.line([pt_s(x, -1), pt_s(x, 29)], fill=col, width=1)
    for z in range(0, 30):
        col = (222, 230, 240) if z % 5 == 0 else (240, 244, 248)
        sd.line([pt_s(9, z), pt_s(24, z)], fill=col, width=1)
    sd.line([pt_s(9, 0), pt_s(24, 0)], fill=(70, 82, 98), width=2)

    # Right dice column edge inside zoom
    for iz in range(2):
        dz0 = bx.DICE_FLOOR + iz * 12.0
        p0, p1 = pt_s(0.3, dz0 + 11.7), pt_s(11.7, dz0 + 0.3)
        sd.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=6, fill=(214, 174, 250), outline=(112, 54, 178), width=2)

    _draw_polygons(sd, _slice_xz(tbox, TEST_SNAP_Y_OFFSET), pt_s, (116, 158, 192), (34, 68, 98))
    _draw_polygons(sd, _slice_xz(lid_closed, TEST_SNAP_Y_OFFSET), pt_s, (216, 162, 108), (124, 74, 30))

    # Overlay dashed bottom thumb cutout line (at Y = 0.0 mm, Z = 9.0 mm)
    _draw_dashed_poly(
        sd, [pt_s(14.65, 9.0), pt_s(16.25, 9.0)],
        fill=(170, 42, 24), width=3, dash=5, gap=3, closed=False,
    )

    _draw_callout(
        sd, pt_s(14.4, 25.75), (430, 100),
        ["0.30 mm top rim gap + 0.6 mm lead-in", "0.5 mm inner lid root fillet"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        sd, pt_s(14.9, z_snap_mid), (430, 260),
        ["0.50 mm bump (45° flanks, y = ±18)", "0.25 mm interference, 0.35 mm groove", "1.25 mm solid lid wall behind (4 mm up)"],
        f_lbl, f_lbl_b,
    )
    _draw_callout(
        sd, pt_s(16.25, 9.0), (430, 420),
        ["14.0 × 4.5 mm thumb cutout (at y = 0)", "offset 4.2 mm horizontally from snaps!"],
        f_lbl, f_lbl_b, accent=(170, 42, 24),
    )
    _draw_callout(
        sd, pt_s(15.45, 4.5), (430, 545),
        ["4.5 mm plinth + 0.4 mm lid mouth lead-in", "2.0 mm box + 0.25 mm gap + 1.6 mm lid"],
        f_lbl, f_lbl_b,
    )

    img.paste(sub, (split_x + 15, 110))
    draw.rectangle([split_x + 15, 110, split_x + 15 + sub_w, 110 + sub_h], outline=(205, 215, 225), width=1)

    lx, ly = 24, H - 35
    for fill, out, lbl in [
        ((116, 158, 192), (34, 68, 98), "Test inner box (25.6 mm)"),
        ((216, 162, 108), (124, 74, 30), "Symmetric test lid (23.2 mm)"),
        ((214, 174, 250), (112, 54, 178), "20× 12 mm d6 dice"),
    ]:
        draw.rectangle([lx, ly, lx + 18, ly + 18], fill=fill, outline=out, width=2)
        draw.text((lx + 26, ly), lbl, fill=(24, 32, 44), font=f_leg)
        lx += 295
    _draw_dashed_poly(draw, [(lx, ly + 9), (lx + 34, ly + 9)], fill=(170, 42, 24), width=3, dash=5, gap=3, closed=False)
    draw.text((lx + 42, ly), "Bottom thumb cutout top (y = 0, Z = 9.0 mm)", fill=(24, 32, 44), font=f_leg)
    return img


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)

    tbox = build_test_box()
    tlid = build_test_lid()

    bx.report_part("test_box", tbox)
    bx.report_part("test_lid", tlid)

    # Combined single build plate (side-by-side along X, 73.0 x 74.7 mm)
    b_box = tbox.bounding_box()
    b_lid = tlid.bounding_box()
    box_p = tbox.translate([-b_box[0], -b_box[1], -b_box[2]])
    lid_p = tlid.translate([(b_box[3] - b_box[0]) + bx.PLATE_GAP - b_lid[0], -b_lid[1], -b_lid[2]])
    plate = m3d.Manifold.batch_boolean([box_p, lid_p], m3d.OpType.Add)
    bx.report_part("test_plate", plate)

    verify_test_assembly(tbox, tlid)

    bx.write_binary_stl(tbox, out_dir / "test_box.stl")
    bx.write_binary_stl(tlid, out_dir / "test_lid.stl")
    bx.write_binary_stl(plate, out_dir / "test_plate.stl")
    print(f"Wrote STLs to {out_dir}")

    img_top = render_sec_top_down(tbox, tlid)
    img_top.save(out_dir / "sec_top_down.png")
    img_side = render_sec_side(tbox, tlid)
    img_side.save(out_dir / "sec_side.png")
    print(f"Wrote 2D cross-sections to {out_dir / 'sec_top_down.png'} and {out_dir / 'sec_side.png'}")


if __name__ == "__main__":
    main()
