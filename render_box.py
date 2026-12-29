"""Renders the main-box images in assets/ that show the inner box (used by DESIGN_RENDERS.md).

2D cross-sections (sliced straight from the box.py geometry):
  - render_sec_xy_lower.png : top-down plan, lower tier (Z = 12 mm)
  - render_sec_xy_upper.png : top-down plan, upper tier (Z = 35 mm)
  - render_sec_xz.png       : longitudinal cutaway (Y = 18 mm)
  - render_sec_card_caddy.png : card caddy plan (Z = 15 mm) & X-Z slice (Y = 0), print orientation
  - render_lid_engraving.png  : flat top view of the lid's 2-colour text inlay
3D views (orthographic, flat-shaded software z-buffer renderer):
  - render_box.png, render_corner_posts.png, render_loaded_open.png, render_exploded.png
  - render_card_caddy.png   : card caddy + poker deck, print orientation

The other images in assets/ (token caddy, lid, closed box, snap section) don't depend on the box
or card caddy cutouts and are left untouched.

Usage:
    .venv/bin/python render_box.py [out_dir]     (default: ./assets)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "test_box"))
import box as bx  # noqa: E402
from test_box import _draw_callout, _draw_dashed_poly, _draw_polygons, _load_font, _new_2d_canvas, _slice_xz  # noqa: E402

# ---------------------------------------------------------------------------
# Colours (fill, outline) shared by 2D and 3D views
# ---------------------------------------------------------------------------
C_BOX = ((116, 158, 192), (34, 68, 98))
C_LID = ((216, 162, 108), (124, 74, 30))
C_CARD_CADDY = ((92, 168, 172), (24, 82, 86))
C_TOKEN_CADDY = ((102, 168, 116), (30, 86, 44))
C_HOLDER = ((224, 196, 160), (128, 88, 44))
C_DECK = ((245, 232, 198), (150, 120, 60))
C_DICE = ((214, 174, 250), (112, 54, 178))
C_TOKEN = ((252, 214, 214), (205, 42, 42))

C3_BOX = (40, 72, 100)
C3_LID = (150, 96, 52)
C3_CARD_CADDY = (40, 112, 118)
C3_TOKEN_CADDY = (56, 104, 68)
C3_HOLDER = (140, 96, 56)
C3_DECK = (186, 166, 120)
C3_DICE = (128, 72, 168)
C3_TOKEN = (172, 54, 50)


# ---------------------------------------------------------------------------
# Assembled geometry
# ---------------------------------------------------------------------------

def _block(x0, x1, y0, y1, z0, z1, r=0.0) -> m3d.Manifold:
    if r <= 0:
        return m3d.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
    return bx.loft_rings([(z0, bx.rounded_rect_ring(x0, x1, y0, y1, r)), (z1, bx.rounded_rect_ring(x0, x1, y0, y1, r))])


def _cyl(h, r, cx, cy, z0) -> m3d.Manifold:
    return m3d.Manifold.cylinder(h, r, r, 64).translate([cx, cy, z0])


def build_scene() -> dict:
    box = bx.build_box()
    card_caddy = bx.build_card_caddy().translate([bx.CARD_CADDY_CX, 0.0, bx.FLOOR + 12.002])
    token_caddy = bx.build_token_caddy().translate([bx.TOKEN_CADDY_CX, 0.0, bx.DICE_TOP_Z + 0.001])
    # 3D/section views show the lid with its text inlay filled in (the inlay has its own flat 2D view)
    lid = (bx.build_lid() + bx.build_lid_text()).rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, bx.CLOSED_HEIGHT + 0.001])

    ix0 = -bx.INNER_LEN / 2.0
    holders = [
        _block(ix0 + 0.4, ix0 + 100.4, y0, y0 + 33.0, bx.FLOOR + z0, bx.FLOOR + z0 + 6.0, 1.5)
        for y0 in (-33.0, 0.0) for z0 in (0.0, 6.0)
    ]
    deck_x0 = bx.DECK_CENTER_X - 88.9 / 2.0
    deck_z0 = bx.FLOOR + 12.002 + bx.CARD_CADDY_FLOOR + 0.001
    deck = _block(deck_x0, deck_x0 + 88.9, -31.25, 31.25, deck_z0, deck_z0 + 29.0, 3.0)

    dp_x0 = ix0 + bx.HOLDER_LEN + bx.LOWER_DIVIDER + (bx.DICE_POCKET_LEN - 24.0) / 2.0
    dice = []  # (x0, y0, z0) of each 12 mm die
    for ix in range(2):
        for iy in range(5):
            for iz in range(2):
                dice.append((dp_x0 + ix * 12.0, -30.0 + iy * 12.0, bx.DICE_FLOOR + iz * 12.0))

    tok_z0 = bx.DICE_TOP_Z + bx.CADDY_FLOOR + 0.002
    tokens = []  # (cy, z0) of each 3 mm token
    for cy, n in ((+bx.CADDY_WELL_CY, 6), (-bx.CADDY_WELL_CY, 5)):
        for k in range(n):
            tokens.append((cy, tok_z0 + 3.0 * k))
    return dict(
        box=box, card_caddy=card_caddy, token_caddy=token_caddy, lid=lid, holders=holders, deck=deck,
        dice=dice, tokens=tokens, dice_x0=dp_x0,
    )


# ---------------------------------------------------------------------------
# 2D cross-sections
# ---------------------------------------------------------------------------

def _plan_frame(title):
    W, H = 1400, 820
    img, draw = _new_2d_canvas(title, W, H)
    sc, ox, oy = 6.17, W / 2.0, 415.0
    to_px = lambda x, y: (ox + x * sc, oy - y * sc)
    for x in range(-75, 76, 5):
        draw.line([to_px(x, -45), to_px(x, 45)], fill=(235, 240, 246), width=1)
    for y in range(-45, 46, 5):
        draw.line([to_px(-75, y), to_px(75, y)], fill=(235, 240, 246), width=1)
    return img, draw, to_px, W, H


def _legend(draw, H, items, step):
    f_leg = _load_font(15, bold=True)
    lx, ly = 24, H - 35
    for (fill, out), lbl in items:
        draw.rectangle([lx, ly, lx + 18, ly + 18], fill=fill, outline=out, width=2)
        draw.text((lx + 26, ly), lbl, fill=(24, 32, 44), font=f_leg)
        lx += step


def _dice_rects(draw, to_px, pts, sc_r=4):
    for x0, y0 in pts:
        p0, p1 = to_px(x0 + 0.3, y0 + 11.7), to_px(x0 + 11.7, y0 + 0.3)
        draw.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=sc_r, fill=C_DICE[0], outline=C_DICE[1], width=2)


def render_sec_xy_lower(sc_: dict) -> Image.Image:
    z = 12.0
    img, draw, to_px, W, H = _plan_frame(f"Top-Down Plan Cross-Section — Lower Tier (Z = {z:.1f} mm, 5 mm grid)")
    f, fb = _load_font(14), _load_font(14, bold=True)
    _draw_polygons(draw, sc_["lid"].slice(z).to_polygons(), to_px, *C_LID)
    for h in sc_["holders"]:
        _draw_polygons(draw, h.slice(z).to_polygons(), to_px, *C_HOLDER)
    _dice_rects(draw, to_px, sorted({(d[0], d[1]) for d in sc_["dice"]}))
    _draw_polygons(draw, sc_["box"].slice(z).to_polygons(), to_px, *C_BOX)

    iy1 = bx.INNER_WIDTH / 2.0
    _draw_callout(draw, to_px(bx.CARD_CUTOUT_CX, iy1 + 1.0), (360, 117),
                  [f"{bx.CARD_CUTOUT_W:.1f} mm front & back card/holder cutouts", "100% covered & dust-sealed by 1.6 mm lid wall"], f, fb)
    _draw_callout(draw, to_px(bx.DICE_POCKET_CX, iy1 + 1.0), (1040, 117),
                  [f"{bx.DICE_SIDE_CUTOUT_W:.1f} mm front & back dice cutouts",
                   f"straddle 2-row seam ({bx.DICE_SIDE_CUTOUT_W + 2 * bx.DICE_CUTOUT_TOP_R:.1f} mm mouth, from Z = {bx.CUTOUT_BOT_Z:.1f})"], f, fb)
    _draw_callout(draw, to_px(bx.INNER_LEN / 2.0 + 1.0, bx.CADDY_WELL_CY), (1250, 305),
                  [f"Twin {bx.DICE_END_CUTOUT_W:.1f} mm right cutouts", f"(y = ±18.0 mm) from Z = {bx.DICE_END_CUTOUT_BOT_Z:.1f} mm,",
                   "centered on Die 1|2 & 4|5 seams;", f"S-curve → {bx.DICE_END_TOKEN_CUT_W:.0f} mm from Z = {bx.DICE_END_TRANS_Z:.1f}"], f, fb)
    _draw_callout(draw, to_px(-15.0, -16.5), (145, 520),
                  ["4 card holders (2×2)", "100 × 66 mm inside", "100.8 × 67.0 mm bay"], f, fb)
    _draw_callout(draw, to_px(bx.INNER_LEN / 2.0 - 1.4, -32.0), (1250, 562),
                  ["3.1 mm lower side ledges", "snug 60.8 mm for 60 mm", "5-die row (+0.8 mm Y!)"], f, fb)
    _draw_callout(draw, to_px(-bx.INNER_LEN / 2.0 + bx.HOLDER_LEN + 0.6, -25.0), (745, 712),
                  ["1.2 mm divider + snug 24.8 × 60.8 mm 20-dice pocket (0.8 X / 0.8 Y / 0.4 Z play)"], f, fb)
    _legend(draw, H, [(C_BOX, "Inner box (2.0 mm wall)"), (C_LID, "Symmetric lid (1.6 mm wall)"),
                      (C_HOLDER, "4 card holders (100×66 mm)"), (C_DICE, "20× 12 mm dice (2×5×2)")], 305)
    return img


def render_sec_xy_upper(sc_: dict) -> Image.Image:
    z = 35.0
    img, draw, to_px, W, H = _plan_frame(f"Top-Down Plan Cross-Section — Upper Tier (Z = {z:.1f} mm, 5 mm grid)")
    f, fb = _load_font(14), _load_font(14, bold=True)
    _draw_polygons(draw, sc_["lid"].slice(z).to_polygons(), to_px, *C_LID)
    _draw_polygons(draw, sc_["card_caddy"].slice(z).to_polygons(), to_px, *C_CARD_CADDY)
    _draw_polygons(draw, sc_["deck"].slice(z).to_polygons(), to_px, *C_DECK)
    _draw_polygons(draw, sc_["token_caddy"].slice(z).to_polygons(), to_px, *C_TOKEN_CADDY)
    for cy in (+bx.CADDY_WELL_CY, -bx.CADDY_WELL_CY):
        p0, p1 = to_px(bx.TOKEN_CADDY_CX - 12.5, cy + 12.5), to_px(bx.TOKEN_CADDY_CX + 12.5, cy - 12.5)
        draw.ellipse([p0[0], p0[1], p1[0], p1[1]], fill=C_TOKEN[0], outline=C_TOKEN[1], width=2)
    _draw_polygons(draw, sc_["box"].slice(z).to_polygons(), to_px, *C_BOX)

    iy1 = bx.INNER_WIDTH / 2.0
    _draw_callout(draw, to_px(bx.CARD_CUTOUT_CX, iy1 + 1.0), (360, 117),
                  [f"{bx.CARD_CUTOUT_W:.1f} mm box / {bx.CARD_CADDY_SIDE_CUT_W:.1f} mm caddy card cutouts",
                   "centered together; 89.5 × 63.8 mm well (1.3 mm walls)"], f, fb)
    _draw_callout(draw, to_px(bx.DICE_POCKET_CX, iy1 + 1.0), (1040, 117),
                  [f"{bx.DICE_SIDE_CUTOUT_W:.1f} mm front & back cutouts",
                   f"{bx.DICE_SIDE_CUTOUT_W + 2 * bx.DICE_CUTOUT_TOP_R:.1f} mm mouth over token caddy"], f, fb)
    _draw_callout(draw, to_px(bx.INNER_LEN / 2.0 + 1.0, bx.CADDY_WELL_CY), (1250, 305),
                  [f"Twin {bx.DICE_END_TOKEN_CUT_W:.1f} mm right cutouts", "(token level) dead-centered", "on both Ø25 mm stacks &",
                   "flush w/ 14 mm +X U-slots!"], f, fb)
    _draw_callout(draw, to_px(bx.TOKEN_CADDY_CX, 0.0), (1250, 560),
                  ["23.0 × 6.2 mm grip pocket", "14 mm -X U-slots flush w/", "50 mm card slot (y = ±25)"], f, fb)
    _draw_callout(draw, to_px(-bx.OUTER_LEN / 2.0 + 1.2, -36.2), (150, 565),
                  ["Closed: 134.5 × 74.7 mm", "uniform R4.0 symmetric", "0.25 mm/side lid gap"], f, fb)
    _draw_callout(draw, to_px(bx.CARD_CUTOUT_CX, -iy1 - 1.0), (680, 712),
                  ["Card caddy (97.1 × 66.4 mm, 1.6 mm floor) + Token caddy (28.8 × 66.4 mm, 1.2 mm floor)"], f, fb)
    _legend(draw, H, [(C_BOX, "Inner box"), (C_LID, "Symmetric lid"), (C_CARD_CADDY, "Card caddy"),
                      (C_TOKEN_CADDY, "Token caddy"), (C_DECK, "Poker deck"), (C_TOKEN, "11 tokens (6+5)")], 220)
    return img


def render_sec_xz(sc_: dict) -> Image.Image:
    yp = bx.CADDY_WELL_CY
    W, H = 1400, 820
    img, draw = _new_2d_canvas(f"Longitudinal Cutaway (Y = {yp:.1f} mm through Token Well, Die Seam & Right Cutout, 5 mm grid)", W, H)
    f, fb = _load_font(14), _load_font(14, bold=True)
    sc, ox, oy = 8.6, W / 2.0, 625.0
    pt = lambda x, z: (ox + x * sc, oy - z * sc)
    for x in range(-75, 76, 5):
        draw.line([pt(x, -5), pt(x, 60)], fill=(235, 240, 246), width=1)
    for z in range(-5, 61, 5):
        draw.line([pt(-75, z), pt(75, z)], fill=(235, 240, 246), width=1)
    draw.line([pt(-75, 0), pt(75, 0)], fill=(70, 82, 98), width=2)

    for h in sc_["holders"]:
        _draw_polygons(draw, _slice_xz(h, yp - 0.01), pt, *C_HOLDER)
    _draw_polygons(draw, _slice_xz(sc_["deck"], yp), pt, *C_DECK)
    x0 = sc_["dice_x0"]
    for ix in range(2):
        for iz in range(2):
            dx0, dz0 = x0 + ix * 12.0, bx.DICE_FLOOR + iz * 12.0
            p0, p1 = pt(dx0 + 0.3, dz0 + 11.7), pt(dx0 + 11.7, dz0 + 0.3)
            draw.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=4, fill=C_DICE[0], outline=C_DICE[1], width=2)
    for cy, z0 in sc_["tokens"]:
        if cy > 0:
            p0, p1 = pt(bx.TOKEN_CADDY_CX - 12.5, z0 + 3.0), pt(bx.TOKEN_CADDY_CX + 12.5, z0)
            draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=C_TOKEN[0], outline=C_TOKEN[1], width=2)
    _draw_polygons(draw, _slice_xz(sc_["card_caddy"], yp), pt, *C_CARD_CADDY)
    _draw_polygons(draw, _slice_xz(sc_["token_caddy"], yp), pt, *C_TOKEN_CADDY)
    _draw_polygons(draw, _slice_xz(sc_["box"], yp), pt, *C_BOX)
    _draw_polygons(draw, _slice_xz(sc_["lid"], yp), pt, *C_LID)

    xr = bx.INNER_LEN / 2.0 + 1.0
    _draw_callout(draw, pt(-20.0, bx.CLOSED_HEIGHT - 0.9), (290, 132),
                  ["100% symmetric flat telescoping lid", "1.1 mm over deck / 0.9 mm over tokens!"], f, fb)
    _draw_callout(draw, pt(10.0, bx.FLOOR + 12.6), (745, 132),
                  ["Flat-base card caddy (1.6 mm floor)", "flush 50 mm right slot clears token U-slots!"], f, fb)
    _draw_callout(draw, pt(bx.TOKEN_CADDY_CX, 44.0), (1160, 132),
                  ["Minimal 19.4 mm token caddy (1.2 mm floor)", "overhangs 3.1 mm over divider (6+5 flat!)"], f, fb)
    _draw_callout(draw, pt(xr, bx.DICE_END_CUTOUT_BOT_Z + 4.0), (1325, 330),
                  ["+X cutout", f"{bx.DICE_END_CUTOUT_W:.0f} mm ≥ Z {bx.DICE_END_CUTOUT_BOT_Z:.0f}",
                   f"→{bx.DICE_END_TOKEN_CUT_W:.0f} mm @ Z {bx.DICE_END_TRANS_Z:.1f}", "lid covers it"], f, fb)
    _draw_callout(draw, pt(-bx.OUTER_LEN / 2.0 + 0.8, 5.0), (255, 712),
                  ["Closed: 134.5 × 74.7 × 47.5 mm", "100% dust-seals all 6 finger cutouts!"], f, fb)
    _draw_callout(draw, pt(-17.0, 8.0), (675, 712),
                  ["4 card holders on rigid 2.0 mm floor", "2.5 mm plinth seats big lid flush"], f, fb)
    _draw_callout(draw, pt(x0 + 12.0, 13.2), (1130, 712),
                  ["20x 12 mm dice on 1.2 mm boxed floor",
                   f"{bx.DICE_SIDE_CUTOUT_W:.1f} mm front/back + {bx.DICE_END_CUTOUT_W:.0f}→{bx.DICE_END_TOKEN_CUT_W:.0f} mm right cutouts"], f, fb)
    _legend(draw, H, [(C_BOX, "Inner box"), (C_CARD_CADDY, "Card caddy"), (C_TOKEN_CADDY, "Token caddy"),
                      (C_LID, "Symmetric lid"), (C_DICE, "20x 12mm dice"), (C_TOKEN, "11 tokens (6+5)")], 205)
    return img


def _card_caddy_local() -> tuple[m3d.Manifold, m3d.Manifold]:
    """Card caddy in print orientation (Z = 0 on bed) plus the poker deck sitting in its well."""
    caddy = bx.build_card_caddy()
    dcx = bx.DECK_CENTER_X - bx.CARD_CADDY_CX
    deck = _block(dcx - 88.9 / 2.0, dcx + 88.9 / 2.0, -31.25, 31.25,
                  bx.CARD_CADDY_FLOOR + 0.001, bx.CARD_CADDY_FLOOR + 29.0, 3.0)
    return caddy, deck


def render_sec_card_caddy() -> Image.Image:
    caddy = bx.build_card_caddy()
    W, H = 1400, 820
    img, draw = _new_2d_canvas("Flat-Base Card Caddy 2D Cross-Sections (Print Orientation, Z = 0 on Bed)", W, H)
    f, fb = _load_font(14), _load_font(14, bold=True)
    f_sub = _load_font(17, bold=True)
    draw.line([(720, 57), (720, H - 51)], fill=(208, 218, 228), width=2)
    chx, chy = bx.CARD_CADDY_LEN / 2.0, bx.CARD_CADDY_WIDTH / 2.0
    box_cut_cx = bx.CARD_CUTOUT_CX - bx.CARD_CADDY_CX        # box card cutout centre in caddy coords
    cut_cx, cut_w = box_cut_cx, bx.CARD_CADDY_SIDE_CUT_W
    C_FLOOR = ((188, 226, 228), (64, 134, 138))

    # --- A. Top-down plan: floor (Z = 0.6 mm) + walls (Z = 15 mm) ---
    z = 15.0
    draw.text((22, 74), f"A. Top-Down Plan (Floor Z = 0.6 mm & Walls Z = {z:.0f} mm, 5 mm grid)", fill=(20, 28, 38), font=f_sub)
    sc, ox, oy = 6.0, 360.0, 435.0
    to_px = lambda x, y: (ox + x * sc, oy - y * sc)
    for x in range(-55, 56, 5):
        draw.line([to_px(x, -40), to_px(x, 40)], fill=(235, 240, 246), width=1)
    for y in range(-40, 41, 5):
        draw.line([to_px(-55, y), to_px(55, y)], fill=(235, 240, 246), width=1)
    _draw_polygons(draw, caddy.slice(0.6).to_polygons(), to_px, *C_FLOOR)
    _draw_polygons(draw, caddy.slice(z).to_polygons(), to_px, *C_CARD_CADDY)
    # Box 22 mm card cutout edges (dashed red) for alignment reference
    for sgn in (+1, -1):
        for ex in (box_cut_cx - bx.CARD_CUTOUT_W / 2.0, box_cut_cx + bx.CARD_CUTOUT_W / 2.0):
            _draw_dashed_poly(draw, [to_px(ex, sgn * (chy - 2.5)), to_px(ex, sgn * (chy + 3.5))],
                              (205, 42, 42), width=2, dash=5, gap=3, closed=False)

    _draw_callout(draw, to_px(cut_cx, chy - bx.CARD_CADDY_SIDE_WALL - bx.CARD_CADDY_FLOOR_NOTCH_D), (195, 140),
                  [f"{cut_w:.1f} mm cutouts + {bx.CARD_CADDY_FLOOR_NOTCH_D:.0f} mm floor notches",
                   f"centered on box {bx.CARD_CUTOUT_W:.0f} mm cutout (red dash)",
                   f"through {bx.CARD_CADDY_FLOOR:.1f} mm floor for bottom-card lift"], f, fb)
    _draw_callout(draw, to_px(chx - bx.CARD_CADDY_BUMPER_X / 2.0, chy - bx.CARD_CADDY_BUMPER_Y / 2.0), (545, 140),
                  [f"{bx.CARD_CADDY_BUMPER_X:.1f} × {bx.CARD_CADDY_BUMPER_Y:.1f} mm flush corner bumpers",
                   f"kiss token caddy ({bx.CARD_CADDY_CLEARANCE:.1f} mm) — flush at y = ±25"], f, fb)
    _draw_callout(draw, to_px(-chx + 0.6, -20.0), (165, 725),
                  [f"{bx.CARD_CADDY_SIDE_WALL:.1f} mm side / {bx.CARD_CADDY_END_WALL:.1f} mm end walls",
                   f"{bx.CARD_BAY_LEN:.1f} × {bx.CARD_CADDY_WIDTH - 2 * bx.CARD_CADDY_SIDE_WALL:.1f} mm well (R3 corners)"], f, fb)
    _draw_callout(draw, to_px(chx - bx.CARD_CADDY_BUMPER_X - 0.8, 0.0), (545, 725),
                  [f"{bx.CARD_CADDY_RIGHT_SLOT_W:.1f} mm right thumb-push slot (y = ±25)",
                   "clears BOTH token caddy -X U-slots!"], f, fb)

    # --- B. X-Z section at Y = 0, with the side wall (Y = 32.5) dashed ---
    draw.text((742, 74), "B. X-Z Section at Y = 0 (5 mm grid)", fill=(20, 28, 38), font=f_sub)
    sc2, ox2, oz2 = 6.0, 1060.0, 560.0
    pt = lambda x, zz: (ox2 + x * sc2, oz2 - zz * sc2)
    for x in range(-50, 51, 5):
        draw.line([pt(x, -5), pt(x, 40)], fill=(235, 240, 246), width=1)
    for zz in range(-5, 41, 5):
        draw.line([pt(-50, zz), pt(50, zz)], fill=(235, 240, 246), width=1)
    draw.line([pt(-50, 0), pt(50, 0)], fill=(70, 82, 98), width=2)
    _draw_polygons(draw, _slice_xz(caddy, 0.0), pt, *C_CARD_CADDY)
    wall_y = chy - bx.CARD_CADDY_SIDE_WALL / 2.0
    for p in _slice_xz(caddy, wall_y):
        _draw_dashed_poly(draw, [pt(x, zz) for x, zz in p], (24, 48, 60), width=2)

    _draw_callout(draw, pt(-chx + bx.CARD_CADDY_END_WALL / 2.0, bx.CARD_CADDY_HEIGHT), (880, 205),
                  [f"{bx.CARD_CADDY_HEIGHT:.1f} mm tall ({bx.CARD_CADDY_LEN:.1f} × {bx.CARD_CADDY_WIDTH:.1f} mm)",
                   f"29.0 mm deck sits {bx.CARD_CADDY_HEIGHT - bx.CARD_CADDY_FLOOR - 29.0:.1f} mm below rim"], f, fb)
    _draw_callout(draw, pt(chx - bx.CARD_CADDY_BUMPER_X / 2.0, 8.0), (1235, 205),
                  [f"{bx.CARD_CADDY_RIGHT_SLOT_W:.0f} mm right U-slot (Z = 8.0 mm)",
                   f"dashed: {bx.CARD_CADDY_BUMPER_X:.1f} mm corner bumper ({bx.CARD_CADDY_HEIGHT:.1f} mm)"], f, fb)
    _draw_callout(draw, pt(box_cut_cx, bx.CARD_CADDY_FLOOR), (1060, 675),
                  [f"100% flat {bx.CARD_CADDY_FLOOR:.1f} mm Layer-1 baseplate — 0.0° max overhang, "
                   f"~{caddy.volume() / 1000.0 * 1.24:.1f} g PLA"], f, fb)

    _legend(draw, H, [(C_CARD_CADDY, "Card caddy walls (Z = 15)"), (C_FLOOR, f"Floor (Z = 0.6, {bx.CARD_CADDY_FLOOR_NOTCH_D:.0f} mm notches)")], 280)
    lx, ly = 640, H - 26
    _draw_dashed_poly(draw, [(lx, ly), (lx + 34, ly)], (24, 48, 60), width=2, closed=False)
    draw.text((lx + 44, ly - 9), f"Side wall (Y = {wall_y:.1f}): {cut_w:.0f} mm cutout & bumper", fill=(24, 32, 44), font=_load_font(15, bold=True))
    lx2 = 1100
    _draw_dashed_poly(draw, [(lx2, ly), (lx2 + 34, ly)], (205, 42, 42), width=2, closed=False)
    draw.text((lx2 + 44, ly - 9), f"Box {bx.CARD_CUTOUT_W:.0f} mm card cutout", fill=(24, 32, 44),
              font=_load_font(15, bold=True))
    return img


def render_lid_engraving() -> Image.Image:
    """Flat top view of the closed lid with the 2-colour LID_TEXT inlay (sliced 0.3 mm below the lid top)."""
    flip = lambda s: s.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, bx.CLOSED_HEIGHT])   # print -> closed pose
    z = bx.CLOSED_HEIGHT - bx.LID_TEXT_DEPTH / 2.0
    lid_polys = flip(bx.build_lid()).slice(z).to_polygons()
    text_polys = flip(bx.build_lid_text()).slice(z).to_polygons()

    W, H = 1400, 820
    img, draw = _new_2d_canvas(f"Lid Top View — Flush 2-Colour \"{bx.LID_TEXT}\" Inlay (closed box seen from above)", W, H)
    f, fb = _load_font(14), _load_font(14, bold=True)
    sc, ox, oy = 7.0, W / 2.0, 410.0
    to_px = lambda x, y: (ox + x * sc, oy - y * sc)
    C_TEXT = ((250, 246, 236), (120, 96, 60))
    _draw_polygons(draw, lid_polys, to_px, *C_LID)
    # top-edge chamfer line
    hx, hy, ch = bx.OUTER_LEN / 2.0, bx.OUTER_WIDTH / 2.0, bx.LID_TOP_CHAMFER
    ring = bx.rounded_rect_ring(-hx + ch, hx - ch, -hy + ch, hy - ch, bx.OUTER_CORNER_R - ch)
    draw.line([to_px(x, y) for x, y in ring] + [to_px(*ring[0])], fill=C_LID[1], width=1)
    # Draw inlay polygons: outer shapes in 2nd filament, counter holes (inside 'a', 'b') in lid colour
    from test_box import _poly_area
    for p in sorted(text_polys, key=lambda q: abs(_poly_area(q)), reverse=True):
        pts = [to_px(x, y) for x, y in p]
        draw.polygon(pts, fill=C_TEXT[0] if _poly_area(p) >= 0 else C_LID[0])
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=C_TEXT[1], width=2)

    tb = bx.build_lid_text().bounding_box()
    tw, th = tb[3] - tb[0], tb[4] - tb[1]
    ty0, ty1 = bx.LID_TEXT_CY - th / 2.0, bx.LID_TEXT_CY + th / 2.0

    def dim_h(x0, x1, y, label):
        p0, p1 = to_px(x0, y), to_px(x1, y)
        draw.line([p0, p1], fill=(35, 45, 58), width=2)
        for p in (p0, p1):
            draw.line([(p[0], p[1] - 7), (p[0], p[1] + 7)], fill=(35, 45, 58), width=2)
        bb = draw.textbbox((0, 0), label, font=fb)
        draw.text(((p0[0] + p1[0]) / 2 - (bb[2] - bb[0]) / 2, p0[1] - 24), label, fill=(24, 32, 44), font=fb)

    def dim_v(x, y0, y1, label):
        p0, p1 = to_px(x, y0), to_px(x, y1)
        draw.line([p0, p1], fill=(35, 45, 58), width=2)
        for p in (p0, p1):
            draw.line([(p[0] - 7, p[1]), (p[0] + 7, p[1])], fill=(35, 45, 58), width=2)
        draw.text((p0[0] + 12, (p0[1] + p1[1]) / 2 - 9), label, fill=(24, 32, 44), font=fb)

    dim_h(-hx, hx, hy + 6.0, f"{bx.OUTER_LEN:.1f} mm")
    dim_v(hx + 5.0, -hy, hy, f"{bx.OUTER_WIDTH:.1f} mm")

    _draw_callout(draw, to_px(-48.0, -21.0), (260, 728),
                  [f"Flush inlay, {bx.LID_TEXT_DEPTH:.1f} mm deep ({bx.LID_TEXT_DEPTH / 0.2:.0f} layers @ 0.2 mm)",
                   "printed face-down -> first layers, glass-smooth",
                   f"single-colour lid.stl prints as a {bx.LID_TEXT_DEPTH:.1f} mm deboss"], f, fb)
    _draw_callout(draw, to_px(bx.LID_FW_CX, bx.LID_FW_CY - 16.0), (1100, 728),
                  ["lid.stl (recess) + lid_text.stl (inlay)",
                   "Bambu Studio: load both as one multi-part object,",
                   "assign 2nd filament to lid_text (>= 1.4 mm features)"], f, fb)
    _legend(draw, H, [(C_LID, "Lid (main filament)"), (C_TEXT, f"\"{bx.LID_TEXT}\" + firework (2nd filament)")], 310)
    draw.text((665, H - 35), f"Font: {bx.LID_TEXT_FONT.stem} (SIL OFL)  ·  0.4 mm nozzle friendly",
              fill=(24, 32, 44), font=_load_font(15, bold=True))
    return img


# ---------------------------------------------------------------------------
# 3D software renderer (orthographic, z-buffer, flat Lambert shading)
# ---------------------------------------------------------------------------

def _mesh_arrays(solid: m3d.Manifold):
    mesh = solid.to_mesh()
    v = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    t = np.asarray(mesh.tri_verts, dtype=np.int64)
    return v, t


def _view_basis(azim_deg=50.0, elev_deg=35.0):
    a, e = math.radians(azim_deg), math.radians(elev_deg)
    d = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])  # towards the camera
    right = np.cross([0.0, 0.0, 1.0], d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    return right, up, d


def render_3d(parts: list[tuple[m3d.Manifold, tuple]], title: str, W=1280, H=800, ss=2, fill_frac=0.70) -> Image.Image:
    right, up, d = _view_basis()
    light = d * 0.55 + np.array([-0.35, -0.25, 0.75])
    light /= np.linalg.norm(light)

    meshes = [(*_mesh_arrays(s), np.array(col, dtype=np.float64)) for s, col in parts]
    allv = np.vstack([v for v, _, _ in meshes])
    sx, sy = allv @ right, allv @ up
    span = max((sx.max() - sx.min()) / W, (sy.max() - sy.min()) / (H - 80))
    scale = fill_frac / span * ss
    cx, cy = (sx.max() + sx.min()) / 2.0, (sy.max() + sy.min()) / 2.0
    Ws, Hs = W * ss, H * ss
    oy_px = (H / 2.0 + 25) * ss

    zbuf = np.full((Hs, Ws), -np.inf)
    rgb = np.empty((Hs, Ws, 3))
    rgb[:] = (245, 247, 249)
    for v, t, col in meshes:
        px = (v @ right - cx) * scale + Ws / 2.0
        py = oy_px - (v @ up - cy) * scale
        pz = v @ d
        tri_n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        ln = np.linalg.norm(tri_n, axis=1)
        ok = ln > 1e-12
        tri_n[ok] /= ln[ok, None]
        shade = 0.52 + 0.55 * np.clip(tri_n @ light, 0.0, 1.0)
        for k in np.nonzero(ok & (tri_n @ d > 0))[0]:
            i0, i1, i2 = t[k]
            x = np.array([px[i0], px[i1], px[i2]])
            y = np.array([py[i0], py[i1], py[i2]])
            z = np.array([pz[i0], pz[i1], pz[i2]])
            xa, xb = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), Ws - 1)
            ya, yb = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), Hs - 1)
            if xa > xb or ya > yb:
                continue
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-12:
                continue
            gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
            w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            depth = w0 * z[0] + w1 * z[1] + w2 * z[2]
            sub = zbuf[ya:yb + 1, xa:xb + 1]
            win = inside & (depth > sub)
            sub[win] = depth[win]
            rgb[ya:yb + 1, xa:xb + 1][win] = col * shade[k]

    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    ImageDraw.Draw(img).text((20, 19), title, fill=(30, 38, 50), font=_load_font(17))
    return img


def _dice_solid(dice) -> m3d.Manifold:
    return m3d.Manifold.batch_boolean(
        [_block(x0 + 0.15, x0 + 11.85, y0 + 0.15, y0 + 11.85, z0 + 0.15, z0 + 11.85, 1.0) for x0, y0, z0 in dice],
        m3d.OpType.Add,
    )


def _token_solid(tokens, dz=0.0) -> m3d.Manifold:
    return m3d.Manifold.batch_boolean(
        [_cyl(2.85, 12.5, bx.TOKEN_CADDY_CX, cy, z0 + dz) for cy, z0 in tokens], m3d.OpType.Add
    )


def render_all_3d(sc_: dict, out: Path) -> None:
    box, dice = sc_["box"], _dice_solid(sc_["dice"])
    holders = m3d.Manifold.batch_boolean(sc_["holders"], m3d.OpType.Add)
    sw, ec, et = bx.DICE_SIDE_CUTOUT_W, bx.DICE_END_CUTOUT_W, bx.DICE_END_TOKEN_CUT_W

    render_3d([(box, C3_BOX)],
              f"1. Compact Inner Box (134.5 x 74.7 x 45.4 mm) — {sw:.1f} mm Front/Back & Twin {ec:.0f}→{et:.0f} mm Right Cutouts, Symmetric Snaps"
              ).save(out / "render_box.png")
    render_3d([(box, C3_BOX), (holders, C3_HOLDER), (dice, C3_DICE)],
              f"2. 20-Dice Pocket (1.2 mm Floor) — {sw:.1f} mm Front/Back & Twin {ec:.0f} mm Right Cutouts (from Z = {bx.DICE_END_CUTOUT_BOT_Z:.0f} mm, {et:.0f} mm at Token Level)"
              ).save(out / "render_corner_posts.png")

    loaded = [(box, C3_BOX), (holders, C3_HOLDER), (dice, C3_DICE), (sc_["card_caddy"], C3_CARD_CADDY),
              (sc_["deck"], C3_DECK), (sc_["token_caddy"], C3_TOKEN_CADDY), (_token_solid(sc_["tokens"]), C3_TOKEN)]
    render_3d(loaded, "8. Open Box Loaded — Card Caddy + Deck, 20 Stacked Dice & Minimal 6+5 Token Caddy"
              ).save(out / "render_loaded_open.png")

    dz_c, dz_l = 26.0, 94.0
    flip_lid = lambda s: s.rotate([180.0, 0.0, 0.0]).translate([0.0, 0.0, bx.CLOSED_HEIGHT + 0.001 + dz_l])
    exploded = [(box, C3_BOX), (holders, C3_HOLDER), (dice, C3_DICE),
                (sc_["card_caddy"].translate([0, 0, dz_c]), C3_CARD_CADDY), (sc_["deck"].translate([0, 0, dz_c]), C3_DECK),
                (sc_["token_caddy"].translate([0, 0, dz_c]), C3_TOKEN_CADDY), (_token_solid(sc_["tokens"], dz_c), C3_TOKEN),
                (flip_lid(bx.build_lid()), C3_LID), (flip_lid(bx.build_lid_text()), (236, 228, 208))]
    render_3d(exploded, "9. Exploded Assembly — Inner Box, Card & Token Caddies, Symmetric Lid",
              W=860, H=880, fill_frac=0.90).save(out / "render_exploded.png")

    caddy = bx.build_card_caddy()
    render_3d([(caddy, C3_CARD_CADDY)],
              f"3. Flat-Base Card Caddy ({bx.CARD_CADDY_LEN:.1f} x {bx.CARD_CADDY_WIDTH:.1f} x {bx.CARD_CADDY_HEIGHT:.1f} mm, "
              f"{bx.CARD_CADDY_FLOOR:.1f} mm Floor) — {bx.CARD_CADDY_SIDE_CUT_W:.0f} mm Cutouts w/ {bx.CARD_CADDY_FLOOR_NOTCH_D:.0f} mm Floor Notches & "
              f"{bx.CARD_CADDY_RIGHT_SLOT_W:.0f} mm Right Slot", fill_frac=0.62).save(out / "render_card_caddy.png")

    tc = bx.build_token_caddy()
    tc_tokens = m3d.Manifold.batch_boolean(
        [_cyl(2.85, 12.5, 0.0, cy, bx.CADDY_FLOOR + 0.002 + 3.0 * k)
         for cy, n in ((+bx.CADDY_WELL_CY, 6), (-bx.CADDY_WELL_CY, 5)) for k in range(n)],
        m3d.OpType.Add,
    )
    render_3d([(tc, C3_TOKEN_CADDY)],
              f"4. Minimal Token Caddy ({bx.TOKEN_CADDY_LEN:.1f} x {bx.INNER_WIDTH - 2*bx.CADDY_CLEARANCE:.1f} x {bx.CADDY_HEIGHT:.1f} mm) — "
              f"14 mm Floor-Through U-Slots ({bx.CADDY_FLOOR_NOTCH_D:.0f} mm Relief)", fill_frac=0.65).save(out / "render_caddy.png")
    render_3d([(tc, C3_TOKEN_CADDY), (tc_tokens, C3_TOKEN)],
              "5. Loaded Token Caddy — 11 Round Tokens (6+5 Flat) w/ Full-Depth Floor Finger Notches",
              fill_frac=0.65).save(out / "render_caddy_loaded.png")


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT_DIR / "assets"
    out.mkdir(parents=True, exist_ok=True)
    sc_ = build_scene()
    render_sec_xy_lower(sc_).save(out / "render_sec_xy_lower.png")
    render_sec_xy_upper(sc_).save(out / "render_sec_xy_upper.png")
    render_sec_xz(sc_).save(out / "render_sec_xz.png")
    render_sec_card_caddy().save(out / "render_sec_card_caddy.png")
    render_lid_engraving().save(out / "render_lid_engraving.png")
    render_all_3d(sc_, out)
    print(f"Wrote renders to {out}")


if __name__ == "__main__":
    main()
