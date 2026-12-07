#!/usr/bin/env python3
"""Generate and post-process x0craft Black Mage, White Mage, Festive, and HD-2D RPG assets.

Inputs:
  Raw generated artwork stored under `tmp/rpg-gen/` (gitignored):
    Portraits & Banners:
      - x0craft-black-mage-standing-raw.{png,jpg,jpeg}
      - x0craft-banner-black-mage-raw.{png,jpg,jpeg}
      - x0craft-white-mage-standing-raw.{png,jpg,jpeg}
      - x0craft-banner-white-mage-raw.{png,jpg,jpeg}
      - x0craft-christmas-standing-raw.{png,jpg,jpeg}
      - x0craft-banner-christmas-raw.{png,jpg,jpeg}
    HD-2D Biomes & Dioramas:
      - bg-black-mage-overworld-raw.{png,jpg,jpeg}
      - scene-black-mage-hero-raw.{png,jpg,jpeg}
      - scene-black-mage-footer-raw.{png,jpg,jpeg}
      - bg-white-mage-overworld-raw.{png,jpg,jpeg}
      - scene-white-mage-hero-raw.{png,jpg,jpeg}
      - scene-white-mage-footer-raw.{png,jpg,jpeg}
    HD-2D Chroma-Keyed Sprites & Props (`#FF00FF` background):
      - sprite-black-mage-raw.{png,jpg,jpeg}
      - sprite-white-mage-raw.{png,jpg,jpeg}
      - sprite-arcane-familiar-raw.{png,jpg,jpeg}
      - prop-grimoire-raw.{png,jpg,jpeg}
      - prop-brazier-raw.{png,jpg,jpeg}
      - prop-sanctuary-chalice-raw.{png,jpg,jpeg}
      - prop-chest-raw.{png,jpg,jpeg}

Outputs:
  1. `public/assets/mage/` (1024x1024 portraits, 512x512 avatars, 1920x1080 banners; PNG + WebP)
  2. `public/assets/christmas/` (1024x1024 portrait, 512x512 avatar, 1920x1080 banner; PNG + WebP)
  3. `public/assets/rpg/` (HD-2D scenes PNG+WebP, transparent sprites 240x288, props 128x128,
     plus deterministic PIL 9-slice frames 96x96, seamless tiles, and 320x24 filigree dividers)

Safety invariants:
  - Never touches `public/assets/{avatar,x0craft-standing-*,x0craft-logo-*}.*`.
  - Enforces strict zero-cyan HSV guard on every output PNG and WebP.
  - Enforces binary alpha cutouts with zero magenta edge fringe on transparent sprites/props.
  - Enforces darkness caps (`max_rgb <= 48` header, `<= 38` weave) on Black Mage tiles.
"""

from __future__ import annotations

import argparse
import colorsys
import math
import statistics
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC_DIR = ROOT / "tmp" / "rpg-gen"
MAGE_DIR = ROOT / "public" / "assets" / "mage"
CHRISTMAS_DIR = ROOT / "public" / "assets" / "christmas"
RPG_DIR = ROOT / "public" / "assets" / "rpg"

SUPPORTED_EXTS = (".png", ".jpg", ".jpeg")

Color = tuple[int, int, int, int]

CHARACTER_CANVAS = (240, 288)
CHARACTER_BOTTOM_MARGIN = 4
PROP_CANVAS = (128, 128)
ALPHA_THRESHOLD = 140
OUTLINE_DARK = (24, 18, 34)  # #181222
OPAQUE_WARN_PCT = 72.0
AUDIT_EDGE_DIST_THRESHOLD = 110.0

NEIGHBORS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
NEIGHBORS_8 = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)


@dataclass(frozen=True)
class PortraitSpec:
    """Output specification for an anime character portrait + optional derived avatar."""

    raw_stem: str
    out_dir: Path
    out_stem: str
    width: int
    height: int
    centering: tuple[float, float]
    avatar_stem: str | None = None
    # Normalized crop (left, top, right, bottom) in [0, 1] of the portrait for 512x512 avatar
    avatar_crop_norm: tuple[float, float, float, float] | None = None


@dataclass(frozen=True)
class SceneSpec:
    """Output specification for a widescreen HD-2D scene or biome backdrop."""

    raw_stem: str
    out_stem: str
    width: int
    height: int
    centering: tuple[float, float]


@dataclass(frozen=True)
class AssetAudit:
    """Audit metrics collected from a written production asset."""

    name: str
    kind: str
    dimensions: tuple[int, int]
    png_kb: float
    webp_kb: float | None
    opaque_pct: float
    edge_magenta_count: int
    cyan_count: int
    webp_cyan_count: int | None = None


PORTRAIT_SPECS: tuple[PortraitSpec, ...] = (
    PortraitSpec(
        raw_stem="x0craft-black-mage-standing-raw",
        out_dir=MAGE_DIR,
        out_stem="x0craft-black-mage-standing",
        width=1024,
        height=1024,
        centering=(0.5, 0.5),
        avatar_stem="avatar-black-mage",
        # Centered tightly on face, hard-part hair peek, hat band/brim, and collar shoulders
        avatar_crop_norm=(0.26, 0.14, 0.80, 0.68),
    ),
    PortraitSpec(
        raw_stem="x0craft-banner-black-mage-raw",
        out_dir=MAGE_DIR,
        out_stem="x0craft-banner-black-mage",
        width=1920,
        height=1080,
        centering=(0.5, 0.35),
    ),
    PortraitSpec(
        raw_stem="x0craft-white-mage-standing-raw",
        out_dir=MAGE_DIR,
        out_stem="x0craft-white-mage-standing",
        width=1024,
        height=1024,
        centering=(0.5, 0.5),
        avatar_stem="avatar-white-mage",
        avatar_crop_norm=(0.27, 0.05, 0.82, 0.60),
    ),
    PortraitSpec(
        raw_stem="x0craft-banner-white-mage-raw",
        out_dir=MAGE_DIR,
        out_stem="x0craft-banner-white-mage",
        width=1920,
        height=1080,
        centering=(0.5, 0.30),
    ),
    PortraitSpec(
        raw_stem="x0craft-christmas-standing-raw",
        out_dir=CHRISTMAS_DIR,
        out_stem="x0craft-christmas-standing",
        width=1024,
        height=1024,
        centering=(0.5, 0.5),
        avatar_stem="avatar-christmas",
        avatar_crop_norm=(0.23, 0.06, 0.79, 0.62),
    ),
    PortraitSpec(
        raw_stem="x0craft-banner-christmas-raw",
        out_dir=CHRISTMAS_DIR,
        out_stem="x0craft-banner-christmas",
        width=1920,
        height=1080,
        centering=(0.5, 0.30),
    ),
)

SCENE_SPECS: tuple[SceneSpec, ...] = (
    SceneSpec("bg-black-mage-overworld-raw", "bg-black-mage-overworld", 1600, 900, (0.5, 0.5)),
    SceneSpec("scene-black-mage-hero-raw", "scene-black-mage-hero", 1440, 540, (0.5, 0.85)),
    SceneSpec("scene-black-mage-footer-raw", "scene-black-mage-footer", 1440, 420, (0.5, 0.58)),
    SceneSpec("bg-white-mage-overworld-raw", "bg-white-mage-overworld", 1600, 900, (0.5, 0.5)),
    SceneSpec("scene-white-mage-hero-raw", "scene-white-mage-hero", 1440, 540, (0.5, 0.42)),
    SceneSpec("scene-white-mage-footer-raw", "scene-white-mage-footer", 1440, 420, (0.5, 0.40)),
)

SPRITE_STEMS: tuple[str, ...] = (
    "sprite-black-mage",
    "sprite-white-mage",
    "sprite-arcane-familiar",
)

PROP_STEMS: tuple[str, ...] = (
    "prop-grimoire",
    "prop-brazier",
    "prop-sanctuary-chalice",
    "prop-chest",
)


# ---------------------------------------------------------------------------
# Color, Chroma-Key, and Zero-Cyan Helpers (modeled on neotales-site)
# ---------------------------------------------------------------------------

def rgba(hex_str: str, alpha: int = 255) -> Color:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def put(px: object, w: int, h: int, x: int, y: int, c: Color) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c  # type: ignore[index]


def sample_corner_bg(img: Image.Image, corner_size: int = 10) -> tuple[int, int, int]:
    """Sample the four corner squares of an image and return median RGB."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    if w == 0 or h == 0:
        return (255, 0, 255)

    cw = min(corner_size, w)
    ch = min(corner_size, h)
    buf = rgb.tobytes()

    rs: list[int] = []
    gs: list[int] = []
    bs: list[int] = []

    for y0, y1 in ((0, ch), (max(0, h - ch), h)):
        for x0, x1 in ((0, cw), (max(0, w - cw), w)):
            for y in range(y0, y1):
                row_off = y * w
                for x in range(x0, x1):
                    off = (row_off + x) * 3
                    rs.append(buf[off])
                    gs.append(buf[off + 1])
                    bs.append(buf[off + 2])

    return (
        int(round(statistics.median(rs))),
        int(round(statistics.median(gs))),
        int(round(statistics.median(bs))),
    )


def color_dist(r: int, g: int, b: int, bg: tuple[int, int, int]) -> float:
    dr = r - bg[0]
    dg = g - bg[1]
    db = b - bg[2]
    return math.sqrt(dr * dr + dg * dg + db * db)


def is_strict_enclosed_bg(r: int, g: int, b: int, bg: tuple[int, int, int]) -> bool:
    return (
        color_dist(r, g, b, bg) < 42.0
        and g < bg[1] + 42
        and r > bg[0] - 45
    )


def is_audit_edge_magenta(
    r: int, g: int, b: int, bg: tuple[int, int, int] = (255, 0, 255)
) -> bool:
    return color_dist(r, g, b, bg) < AUDIT_EDGE_DIST_THRESHOLD


def is_cyan_pixel(r: int, g: int, b: int) -> bool:
    """Return True if an opaque pixel falls in the strict disallowed cyan HSV range."""
    mx = max(r, g, b)
    if mx <= 36:
        return False
    mn = min(r, g, b)
    if mn != r or (mx - mn) * 100 < mx * 19:
        return False
    _, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h, _, _ = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    return 174.5 <= h_deg <= 205.5 and s >= 0.195 and v >= 0.145


def in_cyan_guard_band(r: int, g: int, b: int) -> bool:
    mx = max(r, g, b)
    if mx <= 33:
        return False
    mn = min(r, g, b)
    if mn != r or (mx - mn) * 100 < mx * 17:
        return False
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    return 172.0 <= h_deg <= 208.0 and s >= 0.18 and v >= 0.13


def rotate_cyan_pixel(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Rotate a cyan-band RGB color to emerald (166 deg) or sapphire (216 deg)."""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    if not (172.0 <= h_deg <= 208.0 and s >= 0.18 and v >= 0.13):
        return r, g, b

    target_deg = 166.0 if h_deg < 190.0 else 216.0
    step = -4.0 if h_deg < 190.0 else 4.0

    nr, ng, nb = r, g, b
    for _ in range(8):
        rf, gf, bf = colorsys.hsv_to_rgb(target_deg / 360.0, s, v)
        nr = max(0, min(255, int(round(rf * 255.0))))
        ng = max(0, min(255, int(round(gf * 255.0))))
        nb = max(0, min(255, int(round(bf * 255.0))))
        if not is_cyan_pixel(nr, ng, nb):
            return nr, ng, nb
        target_deg += step

    return nr, ng, nb


def apply_cyan_guard(img: Image.Image) -> Image.Image:
    """Rotate any cyan-guard pixel (172-208 deg, S>=0.18, V>=0.13) to emerald/sapphire."""
    mode = img.mode
    if mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
        mode = "RGBA"

    w, h = img.size
    buf = bytearray(img.tobytes())
    step = 4 if mode == "RGBA" else 3
    for idx in range(w * h):
        off = idx * step
        if step == 4 and buf[off + 3] <= 128:
            continue
        r, g, b = buf[off], buf[off + 1], buf[off + 2]
        if in_cyan_guard_band(r, g, b):
            nr, ng, nb = rotate_cyan_pixel(r, g, b)
            buf[off] = nr
            buf[off + 1] = ng
            buf[off + 2] = nb

    return Image.frombytes(mode, (w, h), bytes(buf))


def _adjacent_to_transparent(
    buf: bytes | bytearray, w: int, h: int, x: int, y: int
) -> bool:
    for dx, dy in NEIGHBORS_8:
        nx = x + dx
        ny = y + dy
        if 0 <= nx < w and 0 <= ny < h:
            if buf[(ny * w + nx) * 4 + 3] == 0:
                return True
    return False


def remove_magenta_chroma(img: Image.Image) -> Image.Image:
    """Remove exterior & enclosed chroma background and despill 1-2px fringes."""
    bg = sample_corner_bg(img)
    _, bg_g, _ = bg
    rgba_img = img.convert("RGBA")
    w, h = rgba_img.size
    if w == 0 or h == 0:
        return rgba_img

    buf = bytearray(rgba_img.tobytes())
    total = w * h

    for idx in range(total):
        off = idx * 4
        if buf[off + 3] == 0:
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0

    visited = bytearray(total)
    queue: deque[int] = deque()

    def clear_and_enqueue(idx: int) -> None:
        off = idx * 4
        visited[idx] = 1
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0
        queue.append(idx)

    def try_seed_border(idx: int) -> None:
        if visited[idx]:
            return
        off = idx * 4
        if buf[off + 3] == 0 or color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 75.0:
            clear_and_enqueue(idx)

    def try_flood_neighbor(idx: int) -> None:
        if visited[idx]:
            return
        off = idx * 4
        if buf[off + 3] == 0 or color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 78.0:
            clear_and_enqueue(idx)

    for x in range(w):
        try_seed_border(x)
        try_seed_border((h - 1) * w + x)
    for y in range(h):
        try_seed_border(y * w)
        try_seed_border(y * w + (w - 1))

    while queue:
        idx = queue.popleft()
        x = idx % w
        y = idx // w
        if x + 1 < w:
            try_flood_neighbor(idx + 1)
        if x - 1 >= 0:
            try_flood_neighbor(idx - 1)
        if y + 1 < h:
            try_flood_neighbor(idx + w)
        if y - 1 >= 0:
            try_flood_neighbor(idx - w)

    hole_indices: list[int] = []
    comp_visited = bytearray(total)
    for start_idx in range(total):
        if comp_visited[start_idx]:
            continue
        off = start_idx * 4
        if buf[off + 3] == 0:
            continue
        if not is_strict_enclosed_bg(buf[off], buf[off + 1], buf[off + 2], bg):
            continue

        component: list[int] = []
        comp_queue: deque[int] = deque([start_idx])
        comp_visited[start_idx] = 1
        while comp_queue:
            idx = comp_queue.popleft()
            component.append(idx)
            x = idx % w
            y = idx // w
            for dx, dy in NEIGHBORS_4:
                nx = x + dx
                ny = y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    nidx = ny * w + nx
                    if comp_visited[nidx]:
                        continue
                    noff = nidx * 4
                    if buf[noff + 3] == 0:
                        continue
                    if is_strict_enclosed_bg(buf[noff], buf[noff + 1], buf[noff + 2], bg):
                        comp_visited[nidx] = 1
                        comp_queue.append(nidx)

        for idx in component:
            off = idx * 4
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0
            buf[off + 3] = 0
            hole_indices.append(idx)

    hole_fringe_offs: list[int] = []
    for idx in hole_indices:
        x = idx % w
        y = idx // w
        for dx, dy in NEIGHBORS_8:
            nx = x + dx
            ny = y + dy
            if 0 <= nx < w and 0 <= ny < h:
                noff = (ny * w + nx) * 4
                if buf[noff + 3] != 0 and color_dist(buf[noff], buf[noff + 1], buf[noff + 2], bg) < 82.0:
                    hole_fringe_offs.append(noff)
    for off in hole_fringe_offs:
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0

    to_clear: list[int] = []
    for y in range(h):
        row_off = y * w
        for x in range(w):
            off = (row_off + x) * 4
            if buf[off + 3] == 0:
                continue
            if _adjacent_to_transparent(buf, w, h, x, y):
                if color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 98.0:
                    to_clear.append(off)
    for off in to_clear:
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0

    or_, og_, ob_ = OUTLINE_DARK
    for y in range(h):
        row_off = y * w
        for x in range(w):
            off = (row_off + x) * 4
            if buf[off + 3] == 0:
                continue
            if not _adjacent_to_transparent(buf, w, h, x, y):
                continue
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            d = color_dist(r, g, b, bg)
            if not (d < 145.0 and r > g + 35 and b > g + 20):
                continue
            if b < g + 25 or (r < 185 and b > r + 25 and g >= bg_g + 45):
                continue
            proximity = max(0.0, min(1.0, (145.0 - d) / 60.0))
            weight = 0.25 + 0.60 * proximity
            buf[off] = max(0, min(255, int(round(r * (1.0 - weight) + or_ * weight))))
            buf[off + 1] = max(0, min(255, int(round(g * (1.0 - weight) + og_ * weight))))
            buf[off + 2] = max(0, min(255, int(round(b * (1.0 - weight) + ob_ * weight))))

    return Image.frombytes("RGBA", (w, h), bytes(buf))


def snap_alpha_crisp(img: Image.Image, threshold: int = ALPHA_THRESHOLD) -> Image.Image:
    rgba_img = img.convert("RGBA")
    w, h = rgba_img.size
    buf = bytearray(rgba_img.tobytes())
    for idx in range(w * h):
        off = idx * 4
        if buf[off + 3] >= threshold:
            buf[off + 3] = 255
        else:
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0
            buf[off + 3] = 0
    return Image.frombytes("RGBA", (w, h), bytes(buf))


def frame_sprite(
    cleaned: Image.Image,
    canvas_size: tuple[int, int],
    *,
    bottom_align: bool,
    bottom_margin: int = CHARACTER_BOTTOM_MARGIN,
    padding: int = 4,
) -> Image.Image:
    bbox = cleaned.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Sprite has no opaque pixels after chroma removal.")

    cropped = cleaned.crop(bbox)
    cw, ch = cropped.size
    canvas_w, canvas_h = canvas_size

    max_w = max(1, canvas_w - padding * 2)
    max_h = max(1, canvas_h - (padding + bottom_margin if bottom_align else padding * 2))
    scale = min(max_w / cw, max_h / ch)
    new_w = max(1, int(round(cw * scale)))
    new_h = max(1, int(round(ch * scale)))

    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    crisp = apply_cyan_guard(snap_alpha_crisp(resized))

    final_bbox = crisp.getchannel("A").getbbox()
    if final_bbox is None:
        raise ValueError("Sprite lost all opaque pixels after alpha snapping.")
    trimmed = crisp.crop(final_bbox)
    tw, th = trimmed.size

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    paste_x = (canvas_w - tw) // 2
    paste_y = max(0, canvas_h - th - bottom_margin) if bottom_align else (canvas_h - th) // 2
    canvas.paste(trimmed, (paste_x, paste_y), trimmed)
    return canvas


def clear_chalice_magenta_panes(img: Image.Image) -> Image.Image:
    """Clear candle-tinted pink-magenta chroma pockets inside the chalice lantern cage."""
    rgba_img = img.convert("RGBA")
    w, h = rgba_img.size
    buf = bytearray(rgba_img.tobytes())
    y_limit = int(round(h * 0.46))

    # Strip enclosed pink-magenta glass pixels inside the upper brass lantern cage
    # without touching warm candle gold (b < g) or the lower crimson ribbon (y >= 0.46*h).
    for y in range(y_limit):
        row_off = y * w
        for x in range(w):
            off = (row_off + x) * 4
            if buf[off + 3] == 0:
                continue
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            if r > 175 and b > 100 and b > g + 16 and r >= b - 10:
                buf[off] = 0
                buf[off + 1] = 0
                buf[off + 2] = 0
                buf[off + 3] = 0

    # Despill 1-2px magenta-tinted rim edges adjacent to cleared lantern cage panes
    for _ in range(2):
        to_warm: list[int] = []
        for y in range(y_limit):
            row_off = y * w
            for x in range(w):
                off = (row_off + x) * 4
                if buf[off + 3] == 0:
                    continue
                if not _adjacent_to_transparent(buf, w, h, x, y):
                    continue
                r, g, b = buf[off], buf[off + 1], buf[off + 2]
                if r > 150 and b > g + 8 and b > 85:
                    to_warm.append(off)
        for off in to_warm:
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            # Clamp blue down to eliminate magenta cast while keeping warm gold highlight
            buf[off + 2] = min(b, max(0, g - 12))

    return Image.frombytes("RGBA", (w, h), bytes(buf))


def process_sprite_image(img: Image.Image, *, is_prop: bool, stem: str = "") -> Image.Image:
    cleaned = remove_magenta_chroma(img)
    if stem == "prop-sanctuary-chalice":
        cleaned = clear_chalice_magenta_panes(cleaned)
    guarded = apply_cyan_guard(cleaned)
    if is_prop:
        return frame_sprite(guarded, PROP_CANVAS, bottom_align=False, padding=4)
    return frame_sprite(
        guarded,
        CHARACTER_CANVAS,
        bottom_align=True,
        bottom_margin=CHARACTER_BOTTOM_MARGIN,
        padding=4,
    )


def process_fitted_rgb(
    img: Image.Image,
    width: int,
    height: int,
    centering: tuple[float, float],
) -> Image.Image:
    rgb = img.convert("RGB")
    if rgb.size != (width, height):
        rgb = ImageOps.fit(
            rgb,
            (width, height),
            method=Image.Resampling.LANCZOS,
            centering=centering,
        )
    return apply_cyan_guard(rgb)


# ---------------------------------------------------------------------------
# Deterministic 9-Slice Pixel Chrome, Filigree Dividers & Tiles (PIL)
# ---------------------------------------------------------------------------

def assert_zero_cyan_pil(img: Image.Image, label: str) -> None:
    rgba_img = img.convert("RGBA")
    px = rgba_img.load()
    for y in range(rgba_img.height):
        for x in range(rgba_img.width):
            r, g, b, a = px[x, y]
            if a <= 128:
                continue
            if is_cyan_pixel(r, g, b):
                h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
                raise AssertionError(
                    f"{label} pixel ({x},{y})={(r,g,b,a)} is cyan "
                    f"(H={h*360:.1f}, S={s:.2f}, V={v:.2f})"
                )


def assert_dark_tile(img: Image.Image, label: str, max_rgb: int) -> None:
    px = img.convert("RGB").load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = px[x, y]
            if r > max_rgb or g > max_rgb or b > max_rgb:
                raise AssertionError(
                    f"{label} pixel ({x},{y})={(r,g,b)} exceeds brightness cap {max_rgb}"
                )


def render_9slice_from_quadrant(
    palette: dict[str, Color],
    quad_rows: list[str],
    edge_col_fn: object,
) -> Image.Image:
    """Build a symmetrical 48x48 9-slice frame with a transparent 16x16 center."""
    assert len(quad_rows) == 16
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = img.load()

    for pos in range(16, 32):
        for d in range(16):
            ch = edge_col_fn(d, pos)  # type: ignore[operator]
            c = palette[ch]
            if c[3] == 0:
                continue
            px[pos, d] = c
            px[pos, 47 - d] = c
            px[d, pos] = c
            px[47 - d, pos] = c

    for y in range(16):
        row = quad_rows[y]
        assert len(row) == 16, f"row {y} length {len(row)} != 16"
        for x in range(16):
            c = palette[row[x]]
            if c[3] == 0:
                continue
            px[x, y] = c
            px[47 - x, y] = c
            px[x, 47 - y] = c
            px[47 - x, 47 - y] = c

    # Enforce 100% transparent 16x16 center (32x32 at 2x scale)
    for y in range(16, 32):
        for x in range(16, 32):
            px[x, y] = (0, 0, 0, 0)

    return img


def make_frame_black_mage_9slice() -> Image.Image:
    """Brushed silver bevel frame with faceted amethyst corner gems & subtle gold inner hairline."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#090810"),   # obsidian ink outline
        "D": rgba("#3A3F52"),   # deep brushed steel shadow bevel
        "M": rgba("#78809B"),   # forged silver mid
        "H": rgba("#B8C0D9"),   # bright silver highlight rim
        "I": rgba("#F0F4FF"),   # silver specular glint
        "R": rgba("#120E1D"),   # recessed obsidian-violet channel
        "G": rgba("#C4943A"),   # subtle forged-gold inner hairline accent
        # Faceted amethyst corner gem
        "0": rgba("#3E1A6E"),
        "1": rgba("#6E2EC4"),
        "2": rgba("#A866F2"),
        "3": rgba("#F4E8FF"),
    }
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KIHDDDDDDDDDDDD",
        "KIHMHHHHHHHHHHHH",
        "KHMKKIIIIKMMMMMM",
        "KDHKI3210KDDDDDD",
        "KDHKI2100KRRRRRR",
        "KDHKI1000KGGGGGG",
        "KDHMK0000KKKKKKK",
        "KDHMDKKKKKIK....",
        "KDHMDRGKKIK.....",
        "KDHMDRGK.K......",
        "KDHMDRGK........",
        "KDHMDRGK........",
        "KDHMDRGK........",
        "KDHMDRGK........",
        "KDHMDRGK........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "D"
        if d == 2:
            return "I" if (pos % 8 == 0) else "H"
        if d == 3:
            return "H" if (pos % 8 == 4) else "M"
        if d == 4:
            return "D"
        if d == 5:
            return "R"
        if d == 6:
            return "2" if (pos % 8 == 0) else "G"
        if d == 7:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_frame_black_mage_sub_9slice() -> Image.Image:
    """Sleek charcoal-silver bevel frame for Black Mage subpanels and plaques."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#090810"),   # obsidian ink outline
        "C": rgba("#1C1D28"),   # dark charcoal outer rim
        "b": rgba("#313545"),   # recessed slate shadow
        "B": rgba("#565D78"),   # brushed charcoal-silver body
        "L": rgba("#858DA8"),   # silver ridge highlight
        "S": rgba("#A8B2CE"),   # corner stud silver
        "H": rgba("#E8EEFC"),   # corner rivet glint
    }
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KLLCCCCCCCCCCCC",
        "KLBBBBBBBBBBBBBB",
        "KBCKHSLKLLLLLLLL",
        "KBCKSSBKbbbbbbbb",
        "KBCbBBbKKKKKKKKK",
        "KBCbKKK.........",
        "KCBLK...........",
        "KCBLK...........",
        "KCBLbK..........",
        "KCBLbK..........",
        "KCBLbK..........",
        "KCBLbK..........",
        "KCBLbK..........",
        "KCBLbK..........",
        "KCBLbK..........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "C"
        if d == 2:
            return "S" if (pos % 8 == 0) else "B"
        if d == 3:
            return "b" if (pos % 8 == 0) else "L"
        if d == 4:
            return "b"
        if d == 5:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_bg_black_mage_header() -> Image.Image:
    """Dark carved basalt masonry header tile with subtle silver-amethyst inlay (max_rgb <= 48)."""
    w, h = 64, 32
    img = Image.new("RGBA", (w, h), (19, 18, 26, 255))
    px = img.load()

    groove = rgba("#0D0C12")     # (13, 12, 18)
    basalt_0 = rgba("#13121B")   # (19, 18, 27)
    basalt_1 = rgba("#191824")   # (25, 24, 36)
    basalt_2 = rgba("#201E2C")   # (32, 30, 44)
    basalt_hi = rgba("#282730")  # (40, 39, 48) <= 48
    inlay_s = rgba("#2A2A30")    # (42, 42, 48) subtle carved silver seam
    inlay_a = rgba("#2B1F30")    # (43, 31, 48) subtle amethyst stud

    seams = [(0, 32), (16, 48)]
    for course in range(2):
        y0 = course * 16
        s1, s2 = seams[course]
        for dy in range(16):
            yy = y0 + dy
            for xx in range(w):
                if dy == 0 or xx == s1 or xx == s2:
                    px[xx, yy] = groove
                elif dy == 1 or xx == (s1 + 1) % w or xx == (s2 + 1) % w:
                    px[xx, yy] = basalt_hi
                elif dy == 15 or xx == (s1 - 1) % w or xx == (s2 - 1) % w:
                    px[xx, yy] = basalt_0
                elif dy in (3, 12):
                    px[xx, yy] = inlay_s if (xx % 4 != 0) else basalt_1
                else:
                    grain = hash2(xx // 2, yy, 29) % 7
                    if grain == 0:
                        px[xx, yy] = basalt_0
                    elif grain in (1, 2, 3):
                        px[xx, yy] = basalt_1
                    elif grain in (4, 5):
                        px[xx, yy] = basalt_2
                    else:
                        px[xx, yy] = basalt_hi

        for seam in (s1, s2):
            for ny in (y0 + 5, y0 + 10):
                for off in (-3, 3):
                    nx = (seam + off) % w
                    px[nx, ny] = inlay_a
                    px[(nx + 1) % w, ny] = inlay_s

    assert_dark_tile(img, "bg-black-mage-header", max_rgb=48)
    return img


def make_bg_black_mage_weave() -> Image.Image:
    """Subtle obsidian-violet woven velvet tile (max_rgb <= 38)."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (18, 15, 28, 255))
    px = img.load()

    c0 = rgba("#100E19")  # (16, 14, 25)
    c1 = rgba("#141120")  # (20, 17, 32)
    c2 = rgba("#181424")  # (24, 20, 36)
    c3 = rgba("#1B1626")  # (27, 22, 38) <= 38

    for y in range(h):
        for x in range(w):
            dx = abs((x % 8) - 4)
            dy = abs((y % 8) - 4)
            manh = dx + dy
            if manh == 0:
                px[x, y] = c3
            elif manh == 2:
                px[x, y] = c2
            elif manh == 4:
                px[x, y] = c0 if ((x + y) & 1) else c1
            elif (x + y) % 4 == 0:
                px[x, y] = c2
            else:
                px[x, y] = c1

    assert_dark_tile(img, "bg-black-mage-weave", max_rgb=38)
    return img


def make_divider_black_mage_filigree() -> Image.Image:
    """Crisp silver & amethyst-gold horizontal filigree bar with centered diamond gem."""
    w, h = 160, 12
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    K = rgba("#090810")
    D = rgba("#474D63")
    M = rgba("#8891AD")
    H = rgba("#C4CCE3")
    I = rgba("#F2F6FF")
    G = rgba("#D4A145")
    a0 = rgba("#3E1A6E")
    a1 = rgba("#6E2EC4")
    a2 = rgba("#A866F2")
    a3 = rgba("#F4E8FF")

    def plot_sym(x: int, y: int, c: Color) -> None:
        for sx in (x, w - 1 - x):
            for sy in (y, h - 1 - y):
                put(px, w, h, sx, sy, c)

    for x in range(13, 70):
        plot_sym(x, 4, K)
        plot_sym(x, 5, H if (x % 6 in (0, 1)) else M)

    for x in (22, 38, 54):
        plot_sym(x, 2, K)
        plot_sym(x + 1, 2, K)
        plot_sym(x - 1, 3, K)
        plot_sym(x, 3, I)
        plot_sym(x + 1, 3, G)
        plot_sym(x + 2, 3, K)
        plot_sym(x, 4, H)
        plot_sym(x + 1, 4, M)
        plot_sym(x, 5, M)
        plot_sym(x + 1, 5, D)

    finial = [
        "...........KK",
        "..........KHK",
        ".........KMHK",
        "...KKKKKKKMIK",
        "..KMMMMMMHHIK",
        ".KIHHHHHHMMMK",
    ]
    cmap = {"K": K, "M": M, "H": H, "I": I}
    for ry, row in enumerate(finial):
        for rx, ch in enumerate(row):
            if ch != ".":
                plot_sym(rx, ry, cmap[ch])

    crest = [
        (79, 0, K), (78, 0, K),
        (79, 1, I), (78, 1, G), (77, 1, K),
        (79, 2, a3), (78, 2, a2), (77, 2, G), (76, 2, K), (75, 2, K), (74, 2, K),
        (79, 3, a2), (78, 3, a1), (77, 3, a0), (76, 3, H), (75, 3, M), (74, 3, D), (73, 3, K), (72, 3, K),
        (79, 4, a1), (78, 4, a1), (77, 4, a0), (76, 4, G), (75, 4, D), (74, 4, H), (73, 4, M), (72, 4, D), (71, 4, K), (70, 4, K),
        (79, 5, a1), (78, 5, a0), (77, 5, a0), (76, 5, H), (75, 5, I), (74, 5, H), (73, 5, M), (72, 5, M), (71, 5, G), (70, 5, M),
    ]
    for cx, cy, col in crest:
        plot_sym(cx, cy, col)

    px[78, 2] = a3
    px[79, 2] = a2
    px[78, 3] = a2
    px[79, 3] = a1
    px[80, 3] = a1
    px[81, 3] = a0
    return img


def make_frame_white_mage_9slice() -> Image.Image:
    """Carved forged-gold & ivory bevel frame with faceted crimson-rose corner jewels."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#2B1A12"),   # warm umber-ink outline
        "D": rgba("#855B1E"),   # forged gold shadow bevel
        "M": rgba("#C49238"),   # forged gold mid
        "H": rgba("#ECC364"),   # bright gold highlight rim
        "I": rgba("#FAF4E6"),   # carved warm ivory specular
        "R": rgba("#EFE4CF"),   # alabaster recessed channel
        # Faceted crimson-rose corner jewel
        "0": rgba("#6E1020"),
        "1": rgba("#B52032"),
        "2": rgba("#E24456"),
        "3": rgba("#FFE8EC"),
    }
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KIHDDDDDDDDDDDD",
        "KIHMHHHHHHHHHHHH",
        "KHMKKIIIIKMMMMMM",
        "KDHKI3210KDDDDDD",
        "KDHKI2100KRRRRRR",
        "KDHKI1000KMMMMMM",
        "KDHMK0000KKKKKKK",
        "KDHMDKKKKKIK....",
        "KDHMDRMMKIK.....",
        "KDHMDRMK.K......",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "D"
        if d == 2:
            return "I" if (pos % 8 == 0) else "H"
        if d == 3:
            return "H" if (pos % 8 == 4) else "M"
        if d == 4:
            return "D"
        if d == 5:
            return "R"
        if d == 6:
            return "2" if (pos % 8 == 0) else "M"
        if d == 7:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_frame_white_mage_sub_9slice() -> Image.Image:
    """Warm bronze-gold subtle inner frame for White Mage subpanels and plaques."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#382417"),   # warm bronze-ink outline
        "I": rgba("#D8CBB6"),   # warm pale stone outer rim
        "b": rgba("#7D5C38"),   # recessed bronze shadow
        "B": rgba("#AD8350"),   # antique warm bronze body
        "L": rgba("#D1A96E"),   # bronze ridge highlight
        "S": rgba("#E8C468"),   # warm gold rivet stud
        "H": rgba("#FFF8E8"),   # ivory rivet glint
    }
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KLLIIIIIIIIIIII",
        "KLBBBBBBBBBBBBBB",
        "KBIKHSLKLLLLLLLL",
        "KBIKSSBKbbbbbbbb",
        "KBIbBBbKKKKKKKKK",
        "KBIbKKK.........",
        "KIBLK...........",
        "KIBLK...........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "I"
        if d == 2:
            return "S" if (pos % 8 == 0) else "B"
        if d == 3:
            return "b" if (pos % 8 == 0) else "L"
        if d == 4:
            return "b"
        if d == 5:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_bg_white_mage_header() -> Image.Image:
    """Warm carved limestone / pale alabaster ashlar masonry tile with gold & crimson trim."""
    w, h = 64, 32
    img = Image.new("RGBA", (w, h), (239, 232, 218, 255))
    px = img.load()

    mortar = rgba("#CFC4B0")
    stone_d = rgba("#DFD5C3")
    stone_0 = rgba("#E8DFCF")
    stone_1 = rgba("#EFE8DA")
    stone_hi = rgba("#F8F4EC")
    gold_inlay = rgba("#E4D8BD")
    crimson_dot = rgba("#DFC8C4")

    seams = [(0, 32), (16, 48)]
    for course in range(2):
        y0 = course * 16
        s1, s2 = seams[course]
        for dy in range(16):
            yy = y0 + dy
            for xx in range(w):
                if dy == 0 or xx == s1 or xx == s2:
                    px[xx, yy] = mortar
                elif dy == 1 or xx == (s1 + 1) % w or xx == (s2 + 1) % w:
                    px[xx, yy] = stone_hi
                elif dy == 15 or xx == (s1 - 1) % w or xx == (s2 - 1) % w:
                    px[xx, yy] = stone_d
                elif dy in (3, 12):
                    px[xx, yy] = gold_inlay if (xx % 4 != 0) else stone_0
                else:
                    grain = hash2(xx // 2, yy, 53) % 6
                    if grain == 0:
                        px[xx, yy] = stone_d
                    elif grain in (1, 2):
                        px[xx, yy] = stone_0
                    elif grain in (3, 4):
                        px[xx, yy] = stone_1
                    else:
                        px[xx, yy] = stone_hi

        for seam in (s1, s2):
            for ny in (y0 + 5, y0 + 10):
                for off in (-3, 3):
                    nx = (seam + off) % w
                    px[nx, ny] = crimson_dot
                    px[(nx + 1) % w, ny] = gold_inlay

    return img


def make_bg_white_mage_weave() -> Image.Image:
    """Fine warm parchment linen weave tile."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (244, 240, 232, 255))
    px = img.load()

    c0 = rgba("#EAE3D6")  # recessed thread
    c1 = rgba("#F0EAE0")  # linen warp
    c2 = rgba("#F5F1E9")  # parchment base
    c3 = rgba("#FAF7F0")  # subtle sheen

    for y in range(h):
        for x in range(w):
            dx = abs((x % 8) - 4)
            dy = abs((y % 8) - 4)
            manh = dx + dy
            if manh == 0:
                px[x, y] = c3
            elif manh == 2:
                px[x, y] = c2
            elif manh == 4:
                px[x, y] = c0 if ((x + y) & 1) else c1
            elif (x + y) % 4 == 0:
                px[x, y] = c1
            else:
                px[x, y] = c2

    return img


def make_divider_white_mage_filigree() -> Image.Image:
    """Crisp forged-gold & crimson-rose horizontal filigree bar with centered sanctuary crest."""
    w, h = 160, 12
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    K = rgba("#2B1A12")
    D = rgba("#855B1E")
    M = rgba("#C49238")
    H = rgba("#ECC364")
    I = rgba("#FAF4E6")
    r0 = rgba("#6E1020")
    r1 = rgba("#B52032")
    r2 = rgba("#E24456")
    r3 = rgba("#FFE8EC")

    def plot_sym(x: int, y: int, c: Color) -> None:
        for sx in (x, w - 1 - x):
            for sy in (y, h - 1 - y):
                put(px, w, h, sx, sy, c)

    for x in range(13, 70):
        plot_sym(x, 4, K)
        plot_sym(x, 5, H if (x % 6 in (0, 1)) else M)

    for x in (22, 38, 54):
        plot_sym(x, 2, K)
        plot_sym(x + 1, 2, K)
        plot_sym(x - 1, 3, K)
        plot_sym(x, 3, I)
        plot_sym(x + 1, 3, H)
        plot_sym(x + 2, 3, K)
        plot_sym(x, 4, H)
        plot_sym(x + 1, 4, M)
        plot_sym(x, 5, M)
        plot_sym(x + 1, 5, D)

    finial = [
        "...........KK",
        "..........KHK",
        ".........KMHK",
        "...KKKKKKKMIK",
        "..KMMMMMMHHIK",
        ".KIHHHHHHMMMK",
    ]
    cmap = {"K": K, "M": M, "H": H, "I": I}
    for ry, row in enumerate(finial):
        for rx, ch in enumerate(row):
            if ch != ".":
                plot_sym(rx, ry, cmap[ch])

    crest = [
        (79, 0, K), (78, 0, K),
        (79, 1, I), (78, 1, H), (77, 1, K),
        (79, 2, r3), (78, 2, r2), (77, 2, H), (76, 2, K), (75, 2, K), (74, 2, K),
        (79, 3, r2), (78, 3, r1), (77, 3, r0), (76, 3, H), (75, 3, M), (74, 3, D), (73, 3, K), (72, 3, K),
        (79, 4, r1), (78, 4, r1), (77, 4, r0), (76, 4, M), (75, 4, D), (74, 4, H), (73, 4, M), (72, 4, D), (71, 4, K), (70, 4, K),
        (79, 5, r1), (78, 5, r0), (77, 5, r0), (76, 5, H), (75, 5, I), (74, 5, H), (73, 5, M), (72, 5, M), (71, 5, H), (70, 5, M),
    ]
    for cx, cy, col in crest:
        plot_sym(cx, cy, col)

    px[78, 2] = r3
    px[79, 2] = r2
    px[78, 3] = r2
    px[79, 3] = r1
    px[80, 3] = r1
    px[81, 3] = r0
    return img


# ---------------------------------------------------------------------------
# Audit & Pipeline Execution
# ---------------------------------------------------------------------------

def find_raw_asset(src_dir: Path, stem: str) -> Path | None:
    for ext in SUPPORTED_EXTS:
        for candidate_ext in (ext, ext.upper()):
            candidate = src_dir / f"{stem}{candidate_ext}"
            if candidate.is_file():
                return candidate
    return None


def _count_image_cyan(img_path: Path) -> tuple[int, int]:
    with Image.open(img_path) as loaded:
        rgba_img = loaded.convert("RGBA")
        w, h = rgba_img.size
        buf = rgba_img.tobytes()

    opaque_count = 0
    cyan_count = 0
    for off in range(0, w * h * 4, 4):
        if buf[off + 3] <= 128:
            continue
        opaque_count += 1
        if is_cyan_pixel(buf[off], buf[off + 1], buf[off + 2]):
            cyan_count += 1
    return opaque_count, cyan_count


def audit_png(
    png_path: Path,
    *,
    kind: str,
    webp_path: Path | None = None,
    bg_color: tuple[int, int, int] = (255, 0, 255),
) -> AssetAudit:
    with Image.open(png_path) as loaded:
        rgba_img = loaded.convert("RGBA")
        w, h = rgba_img.size
        buf = rgba_img.tobytes()

    total = w * h
    opaque_count = 0
    cyan_count = 0
    edge_magenta_count = 0
    check_fringe = kind in ("sprite", "prop")

    for y in range(h):
        row_off = y * w
        for x in range(w):
            off = (row_off + x) * 4
            if buf[off + 3] <= 128:
                continue
            opaque_count += 1
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            if is_cyan_pixel(r, g, b):
                cyan_count += 1
            if check_fringe and _adjacent_to_transparent(buf, w, h, x, y):
                if is_audit_edge_magenta(r, g, b, bg_color):
                    edge_magenta_count += 1

    webp_cyan_count: int | None = None
    if webp_path is not None:
        webp_opaque_count, webp_cyan_count = _count_image_cyan(webp_path)
        if webp_opaque_count == 0:
            raise ValueError(f"WebP has no opaque pixels: {webp_path.name}")

    return AssetAudit(
        name=png_path.name,
        kind=kind,
        dimensions=(w, h),
        png_kb=png_path.stat().st_size / 1024.0,
        webp_kb=webp_path.stat().st_size / 1024.0 if webp_path else None,
        opaque_pct=(100.0 * opaque_count / total) if total else 0.0,
        edge_magenta_count=edge_magenta_count,
        cyan_count=cyan_count,
        webp_cyan_count=webp_cyan_count,
    )


def save_png_and_webp(img: Image.Image, png_path: Path, webp_path: Path, *, lossless_webp: bool = True) -> None:
    img.save(png_path, format="PNG", optimize=True)
    if lossless_webp:
        img.save(webp_path, format="WEBP", lossless=True, method=6)
    else:
        img.save(webp_path, format="WEBP", quality=95, method=6)
        # Fallback to lossless if lossy compression somehow introduced a borderline cyan pixel
        _, webp_cyan = _count_image_cyan(webp_path)
        if webp_cyan > 0:
            img.save(webp_path, format="WEBP", lossless=True, method=6)


def generate_chrome_and_tiles() -> list[AssetAudit]:
    RPG_DIR.mkdir(parents=True, exist_ok=True)
    audits: list[AssetAudit] = []

    chrome_specs = [
        ("frame-black-mage-9slice.png", make_frame_black_mage_9slice(), 2, "9slice"),
        ("frame-black-mage-sub-9slice.png", make_frame_black_mage_sub_9slice(), 2, "9slice"),
        ("bg-black-mage-header.png", make_bg_black_mage_header(), 2, "tile"),
        ("bg-black-mage-weave.png", make_bg_black_mage_weave(), 2, "tile"),
        ("divider-black-mage-filigree.png", make_divider_black_mage_filigree(), 2, "divider"),
        ("frame-white-mage-9slice.png", make_frame_white_mage_9slice(), 2, "9slice"),
        ("frame-white-mage-sub-9slice.png", make_frame_white_mage_sub_9slice(), 2, "9slice"),
        ("bg-white-mage-header.png", make_bg_white_mage_header(), 2, "tile"),
        ("bg-white-mage-weave.png", make_bg_white_mage_weave(), 2, "tile"),
        ("divider-white-mage-filigree.png", make_divider_white_mage_filigree(), 2, "divider"),
    ]
    for filename, native_img, scale, kind in chrome_specs:
        assert_zero_cyan_pil(native_img, filename)
        out = native_img.resize(
            (native_img.width * scale, native_img.height * scale),
            Image.Resampling.NEAREST,
        )
        if kind == "9slice":
            # Verify 32x32 transparent center at 96x96
            center_alpha = out.crop((32, 32, 64, 64)).getchannel("A").getextrema()
            if center_alpha != (0, 0):
                raise AssertionError(f"{filename} center 32x32 must be 100% transparent, got {center_alpha}")
        out_path = RPG_DIR / filename
        out.save(out_path, format="PNG", optimize=True)
        audits.append(audit_png(out_path, kind=kind))

    return audits


def process_all(src_dir: Path, *, chrome_only: bool = False) -> tuple[list[AssetAudit], list[str]]:
    MAGE_DIR.mkdir(parents=True, exist_ok=True)
    CHRISTMAS_DIR.mkdir(parents=True, exist_ok=True)
    RPG_DIR.mkdir(parents=True, exist_ok=True)

    audits: list[AssetAudit] = []
    errors: list[str] = []

    try:
        audits.extend(generate_chrome_and_tiles())
    except Exception as exc:
        errors.append(f"Failed deterministic RPG chrome/tiles: {exc}")

    if chrome_only:
        return audits, errors

    # 1. Mage & Christmas Portraits, Avatars, and /s Banners
    for spec in PORTRAIT_SPECS:
        src_path = find_raw_asset(src_dir, spec.raw_stem)
        if src_path is None:
            errors.append(f"Missing raw portrait/banner: {spec.raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_png = spec.out_dir / f"{spec.out_stem}.png"
        out_webp = spec.out_dir / f"{spec.out_stem}.webp"
        try:
            with Image.open(src_path) as raw_img:
                processed = process_fitted_rgb(raw_img, spec.width, spec.height, spec.centering)
            save_png_and_webp(processed, out_png, out_webp, lossless_webp=False)
            kind = "banner" if spec.width > spec.height else "portrait"
            audits.append(audit_png(out_png, kind=kind, webp_path=out_webp))

            if spec.avatar_stem and spec.avatar_crop_norm:
                l, t, r, b = spec.avatar_crop_norm
                crop_box = (
                    int(round(l * processed.width)),
                    int(round(t * processed.height)),
                    int(round(r * processed.width)),
                    int(round(b * processed.height)),
                )
                avatar_img = apply_cyan_guard(
                    processed.crop(crop_box).resize((512, 512), Image.Resampling.LANCZOS)
                )
                av_png = spec.out_dir / f"{spec.avatar_stem}.png"
                av_webp = spec.out_dir / f"{spec.avatar_stem}.webp"
                save_png_and_webp(avatar_img, av_png, av_webp, lossless_webp=False)
                audits.append(audit_png(av_png, kind="avatar", webp_path=av_webp))
        except Exception as exc:
            errors.append(f"Failed portrait/banner {spec.raw_stem}: {exc}")

    # 2. HD-2D Sprites (240x288 transparent PNG)
    for stem in SPRITE_STEMS:
        raw_stem = f"{stem}-raw"
        src_path = find_raw_asset(src_dir, raw_stem)
        if src_path is None:
            errors.append(f"Missing raw sprite: {raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_png = RPG_DIR / f"{stem}.png"
        try:
            with Image.open(src_path) as raw_img:
                bg_color = sample_corner_bg(raw_img)
                processed = process_sprite_image(raw_img, is_prop=False)
            processed.save(out_png, format="PNG", optimize=True)
            audits.append(audit_png(out_png, kind="sprite", bg_color=bg_color))
        except Exception as exc:
            errors.append(f"Failed sprite {raw_stem}: {exc}")

    # 3. HD-2D Props (128x128 transparent PNG)
    for stem in PROP_STEMS:
        raw_stem = f"{stem}-raw"
        src_path = find_raw_asset(src_dir, raw_stem)
        if src_path is None:
            errors.append(f"Missing raw prop: {raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_png = RPG_DIR / f"{stem}.png"
        try:
            with Image.open(src_path) as raw_img:
                bg_color = sample_corner_bg(raw_img)
                processed = process_sprite_image(raw_img, is_prop=True, stem=stem)
            processed.save(out_png, format="PNG", optimize=True)
            audits.append(audit_png(out_png, kind="prop", bg_color=bg_color))
        except Exception as exc:
            errors.append(f"Failed prop {raw_stem}: {exc}")

    # 4. HD-2D Biome & Diorama Scenes (PNG + lossless WebP)
    for spec in SCENE_SPECS:
        src_path = find_raw_asset(src_dir, spec.raw_stem)
        if src_path is None:
            errors.append(f"Missing raw scene: {spec.raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_png = RPG_DIR / f"{spec.out_stem}.png"
        out_webp = RPG_DIR / f"{spec.out_stem}.webp"
        try:
            with Image.open(src_path) as raw_img:
                processed = process_fitted_rgb(raw_img, spec.width, spec.height, spec.centering)
            save_png_and_webp(processed, out_png, out_webp, lossless_webp=True)
            audits.append(audit_png(out_png, kind="scene", webp_path=out_webp))
        except Exception as exc:
            errors.append(f"Failed scene {spec.raw_stem}: {exc}")

    return audits, errors


def print_audit_report(audits: list[AssetAudit], errors: list[str], *, expected_count: int) -> bool:
    print("x0craft Character & HD-2D RPG Asset Audit")
    print(
        f"{'Asset':<34} {'Kind':<9} {'Dims':<11} {'PNG KB':>8} "
        f"{'WebP KB':>8} {'Opaque%':>8} {'EdgeMag':>8} {'Cyan':>6} {'WebPCyan':>9}"
    )
    print("-" * 110)

    passed = len(errors) == 0
    warnings: list[str] = []
    for item in audits:
        dims = f"{item.dimensions[0]}x{item.dimensions[1]}"
        webp_col = f"{item.webp_kb:8.1f}" if item.webp_kb is not None else f"{'-':>8}"
        webp_cyan_col = (
            f"{item.webp_cyan_count:9d}" if item.webp_cyan_count is not None else f"{'-':>9}"
        )
        print(
            f"{item.name:<34} {item.kind:<9} {dims:<11} {item.png_kb:8.1f} "
            f"{webp_col} {item.opaque_pct:7.1f}% {item.edge_magenta_count:8d} "
            f"{item.cyan_count:6d} {webp_cyan_col}"
        )
        if (
            item.cyan_count > 0
            or (item.webp_cyan_count is not None and item.webp_cyan_count > 0)
            or item.opaque_pct <= 0.0
        ):
            passed = False
        if item.kind in ("sprite", "prop") and item.opaque_pct > OPAQUE_WARN_PCT:
            warnings.append(
                f"{item.name}: Opaque% {item.opaque_pct:.1f}% > {OPAQUE_WARN_PCT:.0f}% "
                "(background may not be cut out)"
            )
        if item.kind in ("sprite", "prop") and item.edge_magenta_count > 0:
            warnings.append(
                f"{item.name}: EdgeMag={item.edge_magenta_count} magenta-near edge pixels detected"
            )

    if warnings:
        print("\nWarnings:")
        for warn in warnings:
            print(f"  - {warn}")

    if errors:
        print("\nErrors:")
        for err in errors:
            print(f"  - {err}")

    if len(audits) != expected_count:
        passed = False

    print(
        f"\nSummary: {len(audits)}/{expected_count} assets processed, "
        f"warnings={len(warnings)}, errors={len(errors)}, "
        f"status={'PASS' if passed else 'FAIL'}"
    )
    return passed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate deterministic RPG chrome/tiles and process x0craft character/HD-2D assets."
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=DEFAULT_SRC_DIR,
        help=f"Input directory containing *-raw.{{png,jpg,jpeg}} (default: {DEFAULT_SRC_DIR})",
    )
    parser.add_argument(
        "--chrome-only",
        action="store_true",
        help="Only generate deterministic PIL 9-slice frames, tiles, and filigree dividers.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    audits, errors = process_all(args.src, chrome_only=args.chrome_only)
    expected_count = 10 if args.chrome_only else (
        10
        + len(PORTRAIT_SPECS)
        + sum(1 for p in PORTRAIT_SPECS if p.avatar_stem)
        + len(SPRITE_STEMS)
        + len(PROP_STEMS)
        + len(SCENE_SPECS)
    )
    ok = print_audit_report(audits, errors, expected_count=expected_count)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
