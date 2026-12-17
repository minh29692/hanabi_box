#!/usr/bin/env python3
"""Render clean 3D studio images and exact annotated 2D cross-sections for ergo_box.

Uses pure NumPy/PIL vectorized rendering and manifold3d analytical slicing.
Outputs PNG assets to ergo_box/assets/.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from generate_box import (
    BoxParams,
    build_base,
    build_dice_tray,
    build_dummy_components,
    build_lid,
    orient_for_print,
)


# ---------------------------------------------------------------------------
# Typography & Colors
# ---------------------------------------------------------------------------

FONT_REG_PATH = "/System/Library/Fonts/Helvetica.ttc"
FONT_BOLD_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_MONO_PATH = "/System/Library/Fonts/Menlo.ttc"


def load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_MONO_PATH if mono else (FONT_BOLD_PATH if bold else FONT_REG_PATH)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


# Studio Palette (RGB 0..255)
COL_BASE = (71, 85, 105)         # Slate charcoal PLA
COL_LID = (148, 163, 184)        # Cool light silver-slate PLA
COL_LID_GHOST = (176, 190, 206)  # Lighter lid tone
COL_TRAY = (217, 119, 6)         # Warm amber/terracotta accent tray
COL_DECK = (248, 245, 236)       # Ivory poker cards
COL_HOLDER = (120, 82, 54)       # Warm walnut card holders
COL_TOKEN = (20, 148, 136)       # Teal wooden tokens
COL_DICE = (241, 245, 249)       # Crisp pearl dice
COL_BED = (232, 236, 242)        # Build plate surface
COL_BG_TOP = (248, 250, 252)
COL_BG_BOT = (229, 234, 241)


# ---------------------------------------------------------------------------
# Fast Vectorized 3D Studio Rasterizer (NumPy Z-Buffer + Sharp Crease Edges)
# ---------------------------------------------------------------------------

def extract_mesh_arrays(
    solid: m3d.Manifold,
    color: tuple[int, int, int],
    crease_deg: float = 24.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Extract verts (V,3), tris (T,3), tri_colors (T,3), tri_normals (T,3), crease_edges (E,2)."""
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    tris = np.asarray(mesh.tri_verts, dtype=np.int32)

    p0 = verts[tris[:, 0]]
    p1 = verts[tris[:, 1]]
    p2 = verts[tris[:, 2]]
    cross = np.cross(p1 - p0, p2 - p0)
    lens = np.linalg.norm(cross, axis=1, keepdims=True)
    normals = cross / np.where(lens > 1e-12, lens, 1.0)
    tri_colors = np.tile(np.array(color, dtype=np.float64), (len(tris), 1))

    # Find sharp crease edges where dihedral angle between adjacent triangles > crease_deg
    # Build sorted edge -> list of triangle indices
    e0 = np.stack([np.minimum(tris[:, 0], tris[:, 1]), np.maximum(tris[:, 0], tris[:, 1])], axis=1)
    e1 = np.stack([np.minimum(tris[:, 1], tris[:, 2]), np.maximum(tris[:, 1], tris[:, 2])], axis=1)
    e2 = np.stack([np.minimum(tris[:, 2], tris[:, 0]), np.maximum(tris[:, 2], tris[:, 0])], axis=1)
    all_e = np.concatenate([e0, e1, e2], axis=0)
    tri_ids = np.tile(np.arange(len(tris), dtype=np.int32), 3)

    # Sort edges lexically to pair adjacent triangles in O(E log E)
    keys = all_e[:, 0].astype(np.int64) * 10_000_000 + all_e[:, 1].astype(np.int64)
    order = np.argsort(keys)
    sk = keys[order]
    se = all_e[order]
    st = tri_ids[order]

    cos_thresh = math.cos(math.radians(crease_deg))
    same = sk[:-1] == sk[1:]
    t_a = st[:-1][same]
    t_b = st[1:][same]
    dots = np.sum(normals[t_a] * normals[t_b], axis=1)
    sharp_mask = dots < cos_thresh
    crease_edges = se[:-1][same][sharp_mask]

    return verts, tris, tri_colors, normals, crease_edges


def look_at_matrix(eye: np.ndarray, target: np.ndarray, up: np.ndarray = np.array([0.0, 0.0, 1.0])) -> np.ndarray:
    """Return 3x3 world->camera rotation matrix (right, up, forward)."""
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    cam_up = np.cross(right, fwd)
    return np.stack([right, cam_up, fwd], axis=0)


def render_scene_3d(
    items: Sequence[tuple[m3d.Manifold, tuple[int, int, int], float]],
    out_path: Path,
    eye: Sequence[float],
    target: Sequence[float],
    width: int = 1600,
    height: int = 1100,
    ortho_scale: float | None = None,
    title: str = "",
    subtitle: str = "",
    bed_rects: Sequence[tuple[float, float, float, float, str]] = (),
) -> None:
    """Render a list of (Manifold, RGB_color, alpha_1_or_less) to an anti-aliased PNG."""
    ss = 2  # 2x supersampling for crisp anti-aliased edges
    W, H = width * ss, height * ss

    eye_v = np.array(eye, dtype=np.float64)
    tgt_v = np.array(target, dtype=np.float64)
    R = look_at_matrix(eye_v, tgt_v)

    # Background vertical gradient
    grad_y = np.linspace(0.0, 1.0, H)[:, None, None]
    bg = (1.0 - grad_y) * np.array(COL_BG_TOP) + grad_y * np.array(COL_BG_BOT)
    img = np.broadcast_to(bg, (H, W, 3)).copy()
    zbuf = np.full((H, W), 1e12, dtype=np.float64)

    # First compute bounding box of all geometry in camera space for automatic framing
    meshes_data = []
    all_cam_pts = []
    for solid, col, alpha in items:
        v, t, tc, n, edges = extract_mesh_arrays(solid, col)
        v_cam = (v - eye_v) @ R.T
        all_cam_pts.append(v_cam)
        meshes_data.append((v, v_cam, t, tc, n, edges, alpha))

    pts_cat = np.concatenate(all_cam_pts, axis=0)
    cx_min, cx_max = float(pts_cat[:, 0].min()), float(pts_cat[:, 0].max())
    cy_min, cy_max = float(pts_cat[:, 1].min()), float(pts_cat[:, 1].max())
    span_x = cx_max - cx_min
    span_y = cy_max - cy_min
    if ortho_scale is None:
        px_per_mm = min((W * 0.78) / max(span_x, 1e-3), (H * 0.74) / max(span_y, 1e-3))
    else:
        px_per_mm = ortho_scale * ss

    cx_mid = 0.5 * (cx_min + cx_max)
    cy_mid = 0.5 * (cy_min + cy_max)

    def project(pts_cam: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        sx = (pts_cam[:, 0] - cx_mid) * px_per_mm + W * 0.5
        sy = H * 0.52 - (pts_cam[:, 1] - cy_mid) * px_per_mm
        sz = pts_cam[:, 2]
        return sx, sy, sz

    # Optional build plate grid floor rectangles on Z = 0
    if bed_rects:
        bed_lines = []
        for bx0, by0, bx1, by1, _ in bed_rects:
            # Draw plate filled rectangle & 20 mm grid lines at z = -0.05
            z_bed = -0.05
            quad_w = np.array([
                [bx0, by0, z_bed], [bx1, by0, z_bed],
                [bx1, by1, z_bed], [bx0, by1, z_bed],
            ], dtype=np.float64)
            q_cam = (quad_w - eye_v) @ R.T
            qx, qy, qz = project(q_cam)
            # Rasterize 2 triangles for bed surface
            for tri in ([0, 1, 2], [0, 2, 3]):
                x0, x1, x2 = qx[tri]
                y0, y1, y2 = qy[tri]
                z0, z1, z2 = qz[tri]
                min_x = max(0, int(math.floor(min(x0, x1, x2))))
                max_x = min(W - 1, int(math.ceil(max(x0, x1, x2))))
                min_y = max(0, int(math.floor(min(y0, y1, y2))))
                max_y = min(H - 1, int(math.ceil(max(y0, y1, y2))))
                if max_x <= min_x or max_y <= min_y:
                    continue
                area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
                if abs(area) < 1e-6:
                    continue
                xs = np.arange(min_x, max_x + 1, dtype=np.float64)[None, :] + 0.5
                ys = np.arange(min_y, max_y + 1, dtype=np.float64)[:, None] + 0.5
                w0 = ((x1 - xs) * (y2 - ys) - (y1 - ys) * (x2 - xs)) / area
                w1 = ((x2 - xs) * (y0 - ys) - (y2 - ys) * (x0 - xs)) / area
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                z_pix = w0 * z0 + w1 * z1 + w2 * z2
                sub_z = zbuf[min_y:max_y + 1, min_x:max_x + 1]
                upd = inside & (z_pix < sub_z)
                sub_z[upd] = z_pix[upd]
                img[min_y:max_y + 1, min_x:max_x + 1][upd] = np.array(COL_BED)
            # Grid lines every 20 mm
            for gx in np.arange(bx0, bx1 + 0.1, 20.0):
                is_border = abs(gx - bx0) < 0.1 or abs(gx - bx1) < 0.1
                bed_lines.append(([gx, by0, z_bed + 0.02], [gx, by1, z_bed + 0.02], is_border))
            for gy in np.arange(by0, by1 + 0.1, 20.0):
                is_border = abs(gy - by0) < 0.1 or abs(gy - by1) < 0.1
                bed_lines.append(([bx0, gy, z_bed + 0.02], [bx1, gy, z_bed + 0.02], is_border))

        for p_a, p_b, is_b in bed_lines:
            pa_c = (np.array(p_a) - eye_v) @ R.T
            pb_c = (np.array(p_b) - eye_v) @ R.T
            sx, sy, sz = project(np.stack([pa_c, pb_c], axis=0))
            steps = max(2, int(math.hypot(sx[1] - sx[0], sy[1] - sy[0])) + 1)
            ts = np.linspace(0.0, 1.0, steps)
            px = np.clip(np.round(sx[0] + ts * (sx[1] - sx[0])).astype(int), 0, W - 1)
            py = np.clip(np.round(sy[0] + ts * (sy[1] - sy[0])).astype(int), 0, H - 1)
            pz = sz[0] + ts * (sz[1] - sz[0])
            col_line = np.array([100, 116, 139] if is_b else [203, 213, 225], dtype=np.float64)
            thick = 2 if is_b else 1
            for dy in range(-thick + 1, thick):
                for dx in range(-thick + 1, thick):
                    qx = np.clip(px + dx, 0, W - 1)
                    qy = np.clip(py + dy, 0, H - 1)
                    vis = pz <= zbuf[qy, qx] + 0.5
                    img[qy[vis], qx[vis]] = col_line

    # Studio 3-point directional lighting in world space
    key_dir = np.array([-0.45, -0.55, 0.70]); key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([0.70, -0.25, 0.45]); fill_dir /= np.linalg.norm(fill_dir)
    rim_dir = np.array([0.20, 0.85, 0.48]); rim_dir /= np.linalg.norm(rim_dir)
    view_dir = -R[2]  # points toward camera eye

    # Rasterize opaque triangles first, then semi-transparent (if any)
    opaque = [m for m in meshes_data if m[6] >= 0.999]
    transp = [m for m in meshes_data if m[6] < 0.999]

    for pass_list in (opaque, transp):
        for v_world, v_cam, tris, tc, normals, edges, alpha in pass_list:
            sx, sy, sz = project(v_cam)
            # Lighting per triangle
            diff_key = np.maximum(0.0, normals @ key_dir)
            diff_fill = np.maximum(0.0, normals @ fill_dir)
            diff_rim = np.maximum(0.0, normals @ rim_dir)
            # Subtle specular highlight on key light
            half_v = key_dir + view_dir
            half_v /= np.linalg.norm(half_v)
            spec = np.power(np.maximum(0.0, normals @ half_v), 28.0) * 0.14
            # Mild vertical AO boost (upward faces brighter, deep valleys slightly darker)
            ao = 0.86 + 0.14 * np.clip(normals[:, 2] * 0.5 + 0.5, 0.0, 1.0)
            shade = (0.34 + 0.54 * diff_key + 0.22 * diff_fill + 0.14 * diff_rim) * ao
            shaded_col = np.clip(tc * shade[:, None] + spec[:, None] * 255.0, 0.0, 255.0)

            # Backface culling in orthographic view (normals dotted with view_dir > 0)
            facing = (normals @ view_dir) > -0.02
            for ti in np.where(facing)[0]:
                i0, i1, i2 = tris[ti]
                x0, x1, x2 = sx[i0], sx[i1], sx[i2]
                y0, y1, y2 = sy[i0], sy[i1], sy[i2]
                z0, z1, z2 = sz[i0], sz[i1], sz[i2]
                area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
                if abs(area) < 1e-4:
                    continue
                min_x = max(0, int(math.floor(min(x0, x1, x2))))
                max_x = min(W - 1, int(math.ceil(max(x0, x1, x2))))
                min_y = max(0, int(math.floor(min(y0, y1, y2))))
                max_y = min(H - 1, int(math.ceil(max(y0, y1, y2))))
                if max_x < min_x or max_y < min_y:
                    continue
                xs = np.arange(min_x, max_x + 1, dtype=np.float64)[None, :] + 0.5
                ys = np.arange(min_y, max_y + 1, dtype=np.float64)[:, None] + 0.5
                w0 = ((x1 - xs) * (y2 - ys) - (y1 - ys) * (x2 - xs)) / area
                w1 = ((x2 - xs) * (y0 - ys) - (y2 - ys) * (x0 - xs)) / area
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not np.any(inside):
                    continue
                z_pix = w0 * z0 + w1 * z1 + w2 * z2
                sub_z = zbuf[min_y:max_y + 1, min_x:max_x + 1]
                upd = inside & (z_pix < sub_z)
                if np.any(upd):
                    if alpha >= 0.999:
                        sub_z[upd] = z_pix[upd]
                        img[min_y:max_y + 1, min_x:max_x + 1][upd] = shaded_col[ti]
                    else:
                        sub_img = img[min_y:max_y + 1, min_x:max_x + 1]
                        sub_img[upd] = (1.0 - alpha) * sub_img[upd] + alpha * shaded_col[ti]

            # Draw depth-tested sharp CAD crease edges!
            if len(edges) > 0 and alpha >= 0.999:
                edge_col = np.clip(tc[0] * 0.28, 12.0, 75.0)
                ex0, ex1 = sx[edges[:, 0]], sx[edges[:, 1]]
                ey0, ey1 = sy[edges[:, 0]], sy[edges[:, 1]]
                ez0, ez1 = sz[edges[:, 0]], sz[edges[:, 1]]
                for k in range(len(edges)):
                    dist = math.hypot(ex1[k] - ex0[k], ey1[k] - ey0[k])
                    if dist < 0.8:
                        continue
                    steps = int(dist) + 1
                    ts = np.linspace(0.0, 1.0, steps)
                    px = np.clip(np.round(ex0[k] + ts * (ex1[k] - ex0[k])).astype(int), 0, W - 1)
                    py = np.clip(np.round(ey0[k] + ts * (ey1[k] - ey0[k])).astype(int), 0, H - 1)
                    pz = ez0[k] + ts * (ez1[k] - ez0[k])
                    vis = pz <= zbuf[py, px] + 0.35
                    if np.any(vis):
                        img[py[vis], px[vis]] = 0.25 * img[py[vis], px[vis]] + 0.75 * edge_col

    # Downsample 2x2 with LANCZOS for clean anti-aliasing
    pil_hi = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode="RGB")
    pil_out = pil_hi.resize((width, height), Image.Resampling.LANCZOS)

    # Crisp HUD header & bed labels
    draw = ImageDraw.Draw(pil_out)
    if title:
        f_title = load_font(28, bold=True)
        f_sub = load_font(18)
        draw.text((36, 26), title, fill=(15, 23, 42), font=f_title)
        if subtitle:
            draw.text((36, 62), subtitle, fill=(71, 85, 105), font=f_sub)

    if bed_rects:
        f_bed = load_font(17, bold=True)
        for bx0, by0, bx1, by1, label in bed_rects:
            pt_cam = (np.array([0.5 * (bx0 + bx1), by0 - 8.0, 0.0]) - eye_v) @ R.T
            lx, ly, _ = project(pt_cam[None, :])
            draw.text((float(lx[0]) / ss - 120, float(ly[0]) / ss), label, fill=(51, 65, 85), font=f_bed)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    pil_out.save(out_path, optimize=True)


# ---------------------------------------------------------------------------
# Exact Analytical 2D Cross-Section Drawing Utilities
# ---------------------------------------------------------------------------

def slice_xz(m: m3d.Manifold, y_val: float) -> m3d.CrossSection:
    return m.rotate([-90.0, 0.0, 0.0]).slice(-y_val)


def slice_yz(m: m3d.Manifold, x_val: float) -> m3d.CrossSection:
    return m.rotate([0.0, 0.0, -90.0]).rotate([-90.0, 0.0, 0.0]).slice(x_val)


def draw_cross_section_panel(
    canvas: Image.Image,
    rect_px: tuple[int, int, int, int],
    layers: Sequence[tuple[m3d.CrossSection, tuple[int, int, int], tuple[int, int, int], bool]],
    world_bounds: tuple[float, float, float, float],
    title: str,
    x_label: str,
    y_label: str,
    annotations: Sequence[dict],
) -> None:
    """Draw exact CrossSection polygons with optional 45-deg hatching & technical callouts.

    layers: list of (CrossSection, fill_rgb, stroke_rgb, hatch_bool)
    world_bounds: (u_min, v_min, u_max, v_max) in mm
    """
    x0_px, y0_px, x1_px, y1_px = rect_px
    pw = x1_px - x0_px
    ph = y1_px - y0_px
    u_min, v_min, u_max, v_max = world_bounds

    pad_l, pad_r, pad_t, pad_b = 75, 45, 78, 65
    avail_w = pw - pad_l - pad_r
    avail_h = ph - pad_t - pad_b
    scale = min(avail_w / (u_max - u_min), avail_h / (v_max - v_min))
    ox = x0_px + pad_l + 0.5 * (avail_w - (u_max - u_min) * scale)
    oy = y0_px + pad_t + 0.5 * (avail_h - (v_max - v_min) * scale)

    def w2p(u: float, v: float) -> tuple[float, float]:
        return ox + (u - u_min) * scale, oy + (v_max - v) * scale

    draw = ImageDraw.Draw(canvas)
    # Panel frame
    draw.rectangle([x0_px, y0_px, x1_px, y1_px], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((x0_px + 24, y0_px + 18), title, fill=(15, 23, 42), font=load_font(22, bold=True))

    # Subtle 10 mm background reference grid
    u_step = 10.0
    for ug in np.arange(math.ceil(u_min / u_step) * u_step, u_max + 0.1, u_step):
        gx, gy0 = w2p(float(ug), v_max)
        _, gy1 = w2p(float(ug), v_min)
        draw.line([(gx, gy0), (gx, gy1)], fill=(241, 245, 249), width=1)
    for vg in np.arange(math.ceil(v_min / u_step) * u_step, v_max + 0.1, u_step):
        gx0, gy = w2p(u_min, float(vg))
        gx1, _ = w2p(u_max, float(vg))
        draw.line([(gx0, gy), (gx1, gy)], fill=(241, 245, 249), width=1)

    # Render each exact CrossSection using C++ triangulation (handles holes accurately!)
    for cs, fill_rgb, stroke_rgb, do_hatch in layers:
        if cs.is_empty():
            continue
        polys = cs.to_polygons()
        if not polys:
            continue
        # Flatten vertices in polygon order matching triangulate() indices
        all_pts = np.concatenate([np.asarray(p, dtype=np.float64) for p in polys], axis=0)
        tris = m3d.triangulate(polys)

        # Render solid fill onto a panel mask so we can overlay crisp 45-deg hatch lines
        mask = Image.new("L", (pw, ph), 0)
        mdraw = ImageDraw.Draw(mask)
        px_pts = [w2p(float(pt[0]), float(pt[1])) for pt in all_pts]
        local_pts = [(p[0] - x0_px, p[1] - y0_px) for p in px_pts]
        for t in tris:
            mdraw.polygon([local_pts[t[0]], local_pts[t[1]], local_pts[t[2]]], fill=255)

        fill_layer = Image.new("RGB", (pw, ph), fill_rgb)
        if do_hatch:
            hdraw = ImageDraw.Draw(fill_layer)
            hatch_col = tuple(max(0, c - 36) for c in fill_rgb)
            spacing = 9
            for d in range(-ph, pw + ph, spacing):
                hdraw.line([(d, ph), (d + ph, 0)], fill=hatch_col, width=1)
        canvas.paste(fill_layer, (x0_px, y0_px), mask)

        # Crisp dark boundary contour outlines
        for poly in polys:
            p_arr = np.asarray(poly, dtype=np.float64)
            loop = [w2p(float(pt[0]), float(pt[1])) for pt in p_arr]
            loop.append(loop[0])
            draw.line(loop, fill=stroke_rgb, width=2, joint="curve")

    # Axis ticks & labels
    f_tick = load_font(13, mono=True)
    draw.text((x0_px + pw * 0.5 - 50, y1_px - 28), x_label, fill=(71, 85, 105), font=load_font(15, bold=True))
    draw.text((x0_px + 14, y0_px + 52), y_label, fill=(71, 85, 105), font=load_font(15, bold=True))

    # Technical dimension arrows & leader callouts
    f_ann = load_font(15, bold=True)
    f_ann_sub = load_font(13)
    for ann in annotations:
        kind = ann["type"]
        col = ann.get("color", (185, 28, 28))
        if kind == "dim":
            p1 = w2p(*ann["p1"])
            p2 = w2p(*ann["p2"])
            off = ann.get("offset_px", (0, 0))
            q1 = (p1[0] + off[0], p1[1] + off[1])
            q2 = (p2[0] + off[0], p2[1] + off[1])
            # Witness lines
            draw.line([p1, q1], fill=(148, 163, 184), width=1)
            draw.line([p2, q2], fill=(148, 163, 184), width=1)
            # Dimension line
            draw.line([q1, q2], fill=col, width=2)
            # Arrowheads
            dx, dy = q2[0] - q1[0], q2[1] - q1[1]
            dlen = max(1e-6, math.hypot(dx, dy))
            ux, uy = dx / dlen, dy / dlen
            nx, ny = -uy, ux
            ah, aw = 9.0, 4.0
            draw.polygon([q1, (q1[0] + ux * ah + nx * aw, q1[1] + uy * ah + ny * aw),
                          (q1[0] + ux * ah - nx * aw, q1[1] + uy * ah - ny * aw)], fill=col)
            draw.polygon([q2, (q2[0] - ux * ah + nx * aw, q2[1] - uy * ah + ny * aw),
                          (q2[0] - ux * ah - nx * aw, q2[1] - uy * ah - ny * aw)], fill=col)
            mx, my = 0.5 * (q1[0] + q2[0]), 0.5 * (q1[1] + q2[1])
            tx, ty = mx + ann.get("text_off", (0, -20))[0], my + ann.get("text_off", (0, -20))[1]
            txt = ann["text"]
            bb = draw.textbbox((0, 0), txt, font=f_ann)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            draw.rectangle([tx - tw / 2 - 4, ty - th / 2 - 2, tx + tw / 2 + 4, ty + th / 2 + 3],
                           fill=(255, 255, 255), outline=(226, 232, 240))
            draw.text((tx - tw / 2, ty - th / 2 - 1), txt, fill=col, font=f_ann)

        elif kind == "callout":
            px, py = w2p(*ann["point"])
            lx, ly = px + ann["label_off"][0], py + ann["label_off"][1]
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
            draw.line([(px, py), (lx, ly)], fill=col, width=2)
            txt = ann["text"]
            sub = ann.get("sub", "")
            align_r = ann["label_off"][0] < 0
            bb1 = draw.textbbox((0, 0), txt, font=f_ann)
            bb2 = draw.textbbox((0, 0), sub, font=f_ann_sub) if sub else (0, 0, 0, 0)
            tw = max(bb1[2] - bb1[0], bb2[2] - bb2[0])
            tx = (lx - tw - 8) if align_r else (lx + 8)
            draw.rectangle([tx - 5, ly - 13, tx + tw + 5, ly + (26 if sub else 10)],
                           fill=(255, 255, 255), outline=(226, 232, 240))
            draw.text((tx, ly - 10), txt, fill=col, font=f_ann)
            if sub:
                draw.text((tx, ly + 8), sub, fill=(71, 85, 105), font=f_ann_sub)


# ---------------------------------------------------------------------------
# Asset Generation Suite
# ---------------------------------------------------------------------------

def render_all(assets_dir: Path | None = None) -> None:
    if assets_dir is None:
        assets_dir = Path(__file__).resolve().parent / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    p = BoxParams()
    base = build_base(p)
    tray = build_dice_tray(p)
    lid = build_lid(p)
    comps = build_dummy_components(p)

    comp_items = (
        [(d, COL_DECK, 1.0) for d in comps["deck"]]
        + [(h, COL_HOLDER, 1.0) for h in comps["holders"]]
        + [(t, COL_TOKEN, 1.0) for t in comps["tokens"]]
        + [(di, COL_DICE, 1.0) for di in comps["dice"]]
    )

    wu = p.base_upper_wall
    wo = wu + p.lid_offset_per_side
    x_out0, x_out1 = -wo, p.inner_w + wo
    y_out0, y_out1 = -wo, p.inner_l + wo
    all_dice = m3d.Manifold.batch_boolean(comps["dice"], m3d.OpType.Add)
    all_holders = m3d.Manifold.batch_boolean(comps["holders"], m3d.OpType.Add)
    all_tokens = m3d.Manifold.batch_boolean(comps["tokens"], m3d.OpType.Add)
    ctr = [p.inner_w / 2.0, p.inner_l / 2.0]

    # 1. Hero: assembled & loaded, lid lifted
    render_scene_3d(
        [(base, COL_BASE, 1.0), (tray, COL_TRAY, 1.0), *comp_items, (lid.translate([0.0, 0.0, 50.0]), COL_LID, 1.0)],
        assets_dir / "01_hero_assembled_open.png",
        eye=[ctr[0] + 190.0, ctr[1] - 230.0, 230.0], target=[ctr[0], ctr[1], 30.0],
        title="ErgoBox Rev 3 — Assembled & Loaded, Lid Lifted",
        subtitle="Deck | 4 Card Holders | 11 On-Edge Tokens + 18 Dice in a 2x5x2 Pull-Tab Tray — everything runs front-to-back",
    )
    print("  [OK] 01_hero_assembled_open.png")

    # 2. Empty base + exploded tray
    render_scene_3d(
        [(base, COL_BASE, 1.0), (tray.translate([30.0, 0.0, 40.0]), COL_TRAY, 1.0)],
        assets_dir / "02_base_and_tray_empty.png",
        eye=[ctr[0] + 190.0, ctr[1] - 230.0, 230.0], target=[ctr[0] + 10.0, ctr[1], 20.0],
        title="Base & Removable Dice Tray",
        subtitle="Front/back U-cutouts for every item, deck finger well, R13.2 token cradle, raised tray pull tab",
    )
    print("  [OK] 02_base_and_tray_empty.png")

    # 3. Lid underside in print orientation
    render_scene_3d(
        [(orient_for_print(lid, flip_z=True), COL_LID, 1.0)],
        assets_dir / "03_lid_underside.png",
        eye=[ctr[0] + 190.0, ctr[1] - 210.0, 200.0], target=[ctr[0], ctr[1], 10.0],
        title="Lid Underside (Print Orientation, Support-Free)",
        subtitle=f"Retention plateaus ({p.vert_clear:.1f} mm above each item), side detent grooves, R9.0 front / R3.5 back corners",
    )
    print("  [OK] 03_lid_underside.png")

    # 4. Closed box
    render_scene_3d(
        [(base, COL_BASE, 1.0), (lid, COL_LID, 1.0)],
        assets_dir / "04_closed_box_render.png",
        eye=[ctr[0] + 190.0, ctr[1] - 230.0, 160.0], target=[ctr[0], ctr[1], 15.0],
        title=f"Closed Box — {p.box_outer_w:.1f} x {p.box_outer_l:.1f} x {p.box_total_h:.1f} mm",
        subtitle=f"Lid seats on the Z = {p.plinth_h:.1f} mm plinth, hiding all finger cutouts; side grip ledges + snap detents",
    )
    print("  [OK] 04_closed_box_render.png")

    BASE_C = ((195, 208, 224), (30, 41, 59), True)
    LID_C = ((218, 226, 236), (51, 65, 85), True)
    TRAY_C = ((254, 215, 170), (154, 52, 18), True)
    DECK_C = ((248, 245, 236), (100, 116, 139), False)
    HOLD_C = ((222, 198, 174), (120, 82, 54), False)
    TOK_C = ((153, 246, 228), (15, 118, 110), False)
    DICE_C = ((226, 232, 240), (71, 85, 105), False)

    def L(cs, style):
        return (cs, *style)

    # 5. Section A-A (XZ @ Y = 60): deck | holders | dice tray
    y_cut = 60.0
    c_xz = Image.new("RGB", (1850, 950), (248, 250, 252))
    draw_cross_section_panel(
        c_xz, (25, 25, 1825, 925),
        layers=[
            L(slice_xz(base, y_cut), BASE_C), L(slice_xz(lid, y_cut), LID_C), L(slice_xz(tray, y_cut), TRAY_C),
            L(slice_xz(comps["deck"][0], y_cut), DECK_C), L(slice_xz(all_holders, y_cut), HOLD_C),
            L(slice_xz(all_dice, y_cut), DICE_C),
        ],
        world_bounds=(-30.0, -10.0, 162.0, 46.0),
        title=f"Section A-A (XZ @ Y = {y_cut:.0f} mm): Deck | Card Holders | Dice Tray side by side",
        x_label="X (mm)", y_label="Z (mm)",
        annotations=[
            {"type": "dim", "p1": (x_out0, 0.0), "p2": (x_out1, 0.0), "offset_px": (0, 38), "text": f"{p.box_outer_w:.1f} mm outer width", "color": (15, 23, 42)},
            {"type": "dim", "p1": (p.deck_cx, p.deck_top_z), "p2": (p.deck_cx, p.lid_inner_ceiling_z), "offset_px": (-60, 0), "text": f"{p.vert_clear:.1f} mm", "color": (3, 105, 161)},
            {"type": "dim", "p1": (p.holder_cx, p.holder_top_z), "p2": (p.holder_cx, p.holder_top_z + p.vert_clear), "offset_px": (55, 0), "text": f"{p.vert_clear:.1f} mm", "color": (3, 105, 161)},
            {"type": "callout", "point": (p.deck_cx, 16.0), "label_off": (-20, -150), "text": "Poker deck", "sub": "sits on 2.0 mm floor", "color": (30, 41, 59)},
            {"type": "callout", "point": (p.holder_cx, 14.0), "label_off": (10, -150), "text": "4 card holders", "sub": "100 mm runs front-to-back", "color": (120, 82, 54)},
            {"type": "callout", "point": (p.col_cx, 20.0), "label_off": (30, -150), "text": "2x5x2 dice tray", "sub": "18 of 20 places used", "color": (180, 83, 9)},
            {"type": "callout", "point": (-wu - 0.3, p.detent_z_center), "label_off": (-30, -60), "text": "Snap detent", "sub": "left & right walls", "color": (185, 28, 28)},
            {"type": "callout", "point": (x_out0, 6.0), "label_off": (-20, 60), "text": "Lid grip ledge", "sub": f"{p.grip_depth:.1f} mm, 45° bevel", "color": (3, 105, 161)},
        ],
    )
    c_xz.save(assets_dir / "05_section_xz_cards_dice.png", optimize=True)
    print("  [OK] 05_section_xz_cards_dice.png")

    # 6. Sections B-B (deck centre) and C-C (right column centre)
    c_yz = Image.new("RGB", (1900, 1000), (248, 250, 252))
    xb = p.deck_cx
    draw_cross_section_panel(
        c_yz, (25, 25, 938, 975),
        layers=[L(slice_yz(base, xb), BASE_C), L(slice_yz(lid, xb), LID_C), L(slice_yz(comps["deck"][0], xb), DECK_C)],
        world_bounds=(-14.0, -10.0, 118.0, 46.0),
        title=f"Section B-B (YZ @ X = {xb:.1f} mm): Deck end-to-end pinch",
        x_label="Y (mm)", y_label="Z (mm)",
        annotations=[
            {"type": "dim", "p1": (p.card_bay_l, 12.0), "p2": (p.inner_l, 12.0), "offset_px": (0, -30), "text": f"{p.inner_l - p.card_bay_l:.1f} mm well", "color": (185, 28, 28)},
            {"type": "callout", "point": (-wu / 2.0, p.plinth_h + 0.2), "label_off": (10, 70), "text": "Front cutout", "sub": "thumb on deck's south end", "color": (185, 28, 28)},
            {"type": "callout", "point": (p.inner_l + wu / 2.0, p.plinth_h + 0.2), "label_off": (-20, 70), "text": "Back cutout + well", "sub": "finger on north end", "color": (185, 28, 28)},
            {"type": "callout", "point": (45.0, p.lid_inner_ceiling_z), "label_off": (0, -80), "text": f"Lid ceiling {p.vert_clear:.1f} mm above deck", "sub": "", "color": (3, 105, 161)},
        ],
    )
    xc = p.col_cx
    draw_cross_section_panel(
        c_yz, (962, 25, 1875, 975),
        layers=[
            L(slice_yz(base, xc), BASE_C), L(slice_yz(lid, xc), LID_C), L(slice_yz(tray, xc), TRAY_C),
            L(slice_yz(all_dice, xc), DICE_C), L(slice_yz(all_tokens, xc), TOK_C),
        ],
        world_bounds=(-14.0, -10.0, 118.0, 46.0),
        title=f"Section C-C (YZ @ X = {xc:.1f} mm): Tokens | Dice tray",
        x_label="Y (mm)", y_label="Z (mm)",
        annotations=[
            {"type": "callout", "point": (p.token_y1 / 2.0, 6.0), "label_off": (-10, 75), "text": "R13.2 token cradle", "sub": "top half of each token exposed", "color": (15, 118, 110)},
            {"type": "callout", "point": (-wu / 2.0, 8.0), "label_off": (-10, -150), "text": "Front cutout", "sub": "push/pinch the stack", "color": (185, 28, 28)},
            {"type": "callout", "point": (p.inner_l - 1.5, p.tab_top_z), "label_off": (-60, -60), "text": "Pull tab", "sub": "thumb via back cutout", "color": (180, 83, 9)},
            {"type": "callout", "point": (44.0, 26.0), "label_off": (20, -110), "text": "2 empty places", "sub": "18 dice in 20", "color": (71, 85, 105)},
        ],
    )
    c_yz.save(assets_dir / "06_section_yz_dual.png", optimize=True)
    print("  [OK] 06_section_yz_dual.png")

    # 7. Plan section D-D (XY @ detent height)
    z_plan = p.detent_z_center
    c_xy = Image.new("RGB", (1750, 1150), (248, 250, 252))
    draw_cross_section_panel(
        c_xy, (25, 25, 1725, 1125),
        layers=[
            L(base.slice(z_plan), BASE_C), L(lid.slice(z_plan), LID_C), L(tray.slice(z_plan), TRAY_C),
            L(comps["deck"][0].slice(z_plan), DECK_C), L(all_holders.slice(z_plan), HOLD_C),
            L(all_tokens.slice(z_plan), TOK_C), L(all_dice.slice(z_plan), DICE_C),
        ],
        world_bounds=(-34.0, -24.0, 172.0, 126.0),
        title=f"Plan Section D-D (XY @ Z = {z_plan:.1f} mm): all items front-to-back, cutouts on front & back walls",
        x_label="X (mm)", y_label="Y (mm)",
        annotations=[
            {"type": "dim", "p1": (x_out0, y_out0), "p2": (x_out1, y_out0), "offset_px": (0, 40), "text": f"{p.box_outer_w:.1f} mm", "color": (15, 23, 42)},
            {"type": "dim", "p1": (x_out0, y_out0), "p2": (x_out0, y_out1), "offset_px": (-60, 0), "text": f"{p.box_outer_l:.1f} mm", "color": (15, 23, 42)},
            {"type": "callout", "point": (p.deck_cx, 45.0), "label_off": (-150, 0), "text": "Poker deck", "sub": "88.9 x 62.5 (R3)", "color": (30, 41, 59)},
            {"type": "callout", "point": (p.deck_cx, 96.0), "label_off": (-160, -40), "text": "Deck finger well", "sub": f"{p.deck_well_w:.0f} x {p.inner_l - p.card_bay_l:.1f} mm", "color": (185, 28, 28)},
            {"type": "callout", "point": (p.holder_cx, 50.0), "label_off": (40, -230), "text": "4 card holders", "sub": "pinched end-to-end", "color": (120, 82, 54)},
            {"type": "callout", "point": (p.col_cx, 17.0), "label_off": (90, 0), "text": "11 tokens", "sub": "on edge, axis front-back", "color": (15, 118, 110)},
            {"type": "callout", "point": (p.col_cx, 70.0), "label_off": (90, 0), "text": "Dice tray", "sub": f"{p.dice_tray_outer_w:.1f} x {p.dice_tray_outer_l:.1f}", "color": (180, 83, 9)},
            {"type": "callout", "point": (p.inner_w + wu + 0.3, p.inner_l / 2.0), "label_off": (60, 60), "text": "Snap detent", "sub": "both side walls", "color": (185, 28, 28)},
        ],
    )
    c_xy.save(assets_dir / "07_section_xy_layout_plan.png", optimize=True)
    print("  [OK] 07_section_xy_layout_plan.png")

    # 8. Print plates
    p_base = orient_for_print(base)
    p_tray = orient_for_print(orient_for_print(tray).rotate([0.0, 0.0, 90.0]))
    p_lid = orient_for_print(lid, flip_z=True)
    bb_b, bb_t, bb_l = p_base.bounding_box(), p_tray.bounding_box(), p_lid.bounding_box()
    total_y = bb_b[4] + 8.0 + bb_t[4]
    y0 = (200.0 - total_y) / 2.0
    plate1_base = p_base.translate([(200.0 - bb_b[3]) / 2.0, y0, 0.0])
    plate1_tray = p_tray.translate([(200.0 - bb_t[3]) / 2.0, y0 + bb_b[4] + 8.0, 0.0])
    plate2_lid = p_lid.translate([225.0 + (200.0 - bb_l[3]) / 2.0, (200.0 - bb_l[4]) / 2.0, 0.0])
    render_scene_3d(
        [(plate1_base, COL_BASE, 1.0), (plate1_tray, COL_TRAY, 1.0), (plate2_lid, COL_LID, 1.0)],
        assets_dir / "08_print_plates.png",
        eye=[212.0, -100.0, 520.0], target=[212.0, 95.0, 10.0],
        title="Support-Free Print Plates (0.4 mm nozzle / 0.2 mm layers)",
        subtitle="All parts: 0 overhangs > 45° and fit standard 200 x 200 mm beds",
        bed_rects=[
            (0.0, 0.0, 200.0, 200.0, f"Plate 1: Base + Tray ({bb_b[3]:.1f} x {total_y:.1f})"),
            (225.0, 0.0, 425.0, 200.0, f"Plate 2: Lid upside-down ({bb_l[3]:.1f} x {bb_l[4]:.1f})"),
        ],
    )
    print("  [OK] 08_print_plates.png")


if __name__ == "__main__":
    print("=== Rendering Studio 3D Views & Annotated 2D Cross-Sections ===")
    render_all()
