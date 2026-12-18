#!/usr/bin/env python3
"""Render the annotated overview cross-section (die_pocket_section.png) for design.md.

Usage:
  .venv/bin/python card_holder/render_section.py [out.png]
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_holder as c  # noqa: E402

SS = 2                      # supersampling
S = 16 * SS                 # px per mm
W, H = 1368 * SS, 720 * SS
X_REF = 350 * SS            # base rear edge sits at x = 350 px
Z_TABLE = 655 * SS
SECTION_X = 12.5            # centre of the first die pocket
POST_X = c.GUARD_POST + (c.LENGTH - c.GUARD_POST) / c.GUARD_WINDOWS - c.GUARD_POST / 2  # first guard post
CARD_TOP_Z = 40.0
CARD_T = 0.3


def load_font(size: int):
    for path in (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT = load_font(15 * SS)
FONT_SMALL = load_font(13 * SS)
BLUE, ORANGE, GREEN = (160, 210, 255), (255, 200, 140), (185, 225, 160)
PALE_GREEN, PALE_OUTLINE = (232, 245, 225), (170, 205, 150)
DIE = (235, 235, 235)


def main(out: Path) -> None:
    tilt, lean = c.solve_guard_tilt(c.GUARD_TOUCH_STACK)
    base, rear, _ = c.build_base(tilt)
    backdrop = c.build_backdrop()
    guard = c.rotate_about_x(c.build_guard_untilted(tilt), tilt, c.PIVOT)

    def P(y: float, z: float) -> tuple[float, float]:
        return (X_REF + (y - rear) * S, Z_TABLE - z * S)

    def section(solid, x: float):
        """Y-Z polygons of solid cut at X = x."""
        cs = solid.translate([-x, 0, 0]).rotate([0, -90, 0]).slice(0.0)
        return [[P(p[1], -p[0]) for p in poly] for poly in cs.to_polygons()]

    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    lw = SS

    # guard beyond the section plane (at a post), then the parts cut at the pocket centre
    for poly in section(guard, POST_X):
        d.polygon(poly, fill=PALE_GREEN, outline=PALE_OUTLINE, width=lw)
    for solid, col in ((base, BLUE), (backdrop, ORANGE), (guard, GREEN)):
        for poly in section(solid, SECTION_X):
            d.polygon(poly, fill=col)

    # 12 mm die seated in the pocket
    cy = c.die_centres(rear)[0][1]
    z0 = c.BASE_TOP - c.DIE_POCKET_DEPTH
    h = c.DIE_SIZE / 2
    x0, y0 = P(cy - h, z0 + c.DIE_SIZE)
    x1, y1 = P(cy + h, z0)
    d.rounded_rectangle([x0, y0, x1, y1], radius=1.2 * S, fill=DIE, outline=(90, 90, 90), width=lw)
    for py, pz in ((-3, 3), (3, 3), (0, 0), (-3, -3), (3, -3)):  # five pips
        px_, pz_ = P(cy + py, z0 + h + pz)
        r = 0.9 * S
        d.ellipse([px_ - r, pz_ - r, px_ + r, pz_ + r], fill=(60, 60, 60))

    # 5 unsleeved cards: front card's bottom against the channel front wall, leaning `lean` degrees
    a = math.radians(lean)
    dvec, nvec = (-math.sin(a), math.cos(a)), (-math.cos(a), -math.sin(a))
    by, bz = c.CHANNEL_Y1, c.CHANNEL_FLOOR
    length = (CARD_TOP_Z - bz) / math.cos(a)
    for k in range(6):
        sy, sz = by + nvec[0] * k * CARD_T, bz + nvec[1] * k * CARD_T
        d.line([P(sy, sz), P(sy + dvec[0] * length, sz + dvec[1] * length)], fill="black", width=lw)

    # guard top contact point (card-side face, below the rounded top edge)
    reach = c.GUARD_TOP - c.BASE_TOP - c.TOP_EDGE_R
    gy = c.PIVOT[0] - reach * math.sin(math.radians(tilt))
    gz = c.PIVOT[1] + reach * math.cos(math.radians(tilt))

    def card_point(z: float, k: float = 2.5) -> tuple[float, float]:
        t = (z - bz - nvec[1] * k * CARD_T) / dvec[1]
        return (by + nvec[0] * k * CARD_T + dvec[0] * t, z)

    def guard_mid(z: float) -> tuple[float, float]:
        """Point in the middle of the guard plate at height z."""
        t = math.radians(tilt)
        return (c.PIVOT[0] - (z - c.PIVOT[1]) * math.tan(t) + c.V3_PLATE / 2 / math.cos(t), z)

    wall_y = (cy + h + c.DIE_CLEAR + c.TAIL_Y0 - c.V3_TIP_CLEAR) / 2
    gap = min(c.die_pocket_cutter(x, y).min_gap(c.slot_cutter(c.V3_SEATED_CLEAR), 5.0)
              for x, y in c.die_centres(rear))
    left_x, right_x = P(rear - 1.7, 0)[0], P(20.0, 0)[0]
    labels = [
        # text, side, text z, target (y, z), optional elbow Y
        ("backdrop (27 mm)", "L", 31, (c.PLATE_YR, 26.5), None),
        (f"min. {gap:.2f} mm wall to the backdrop slot", "L", 22, (wall_y, 1.6), wall_y),
        (f"12 mm d6, {c.DIE_POCKET_DEPTH:g} mm deep in its pocket", "L", 15, (cy - 3, 8.5), None),
        (f"{-rear:.2f} mm rear foot", "L", 6, (rear + 1.5, 2.0), None),
        ("5 unsleeved cards", "R", 37, card_point(34.0), None),
        ("guard top just touches the front card", "R", 31, (gy, gz), None),
        (f"front guard (26.45 mm), tilted {tilt:.1f}° back", "R", 24.5, guard_mid(25.0), None),
        ("guard window (pale: guard beyond this section)", "R", 16, guard_mid(15.0), None),
        ("tilted guard slot (45° base overhang)", "R", 9, (15.2, 2.2), None),
    ]
    for text, side, tz, (ty, tzt), elbow in labels:
        _, ty_px = P(0, tz)
        w = d.textlength(text, font=FONT)
        if side == "L":
            tx = left_x - w
            start = (left_x + 6 * SS, ty_px)
        else:
            tx = right_x
            start = (right_x - 6 * SS, ty_px)
        d.text((tx, ty_px), text, font=FONT, fill="black", anchor="lm")
        pts = [start]
        if elbow is not None:
            pts.append(P(elbow, tz))
        pts.append(P(ty, tzt))
        d.line(pts, fill="black", width=lw)

    d.text((20 * SS, H - 18 * SS),
           f"Cross-section through a die pocket (X = {SECTION_X:g} mm; base {c.V3_BASE_DEPTH:g} mm deep); "
           "rear (owner) left, players right. 16 px/mm. Cards drawn to 40 mm.",
           font=FONT_SMALL, fill=(90, 90, 90), anchor="lm")

    im.resize((W // SS, H // SS), Image.LANCZOS).save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "die_pocket_section.png")
