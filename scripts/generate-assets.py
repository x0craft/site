#!/usr/bin/env python3
"""Generate uniform x0craft brand portraits, avatars, and 16:9 banners.

Uses `tmp/raw-assets/edit-this-character-make.jpg` as the single canonical character
source so every image across the site shares the exact same character, corrected
close-shaved hard-part hair, and uniform monospace `\\x0craft` wordmark.

Outputs written to `public/assets/` (and mirrored into `tmp/`):
  - x0craft-logo-dark.png       (1792x1008, pure #000000 bg, white `craft`)
  - x0craft-logo-light.png      (1792x1008, soft #e5e5e5 studio grey bg, dark `craft`)
  - x0craft-standing-dark.png   (1024x1024, pure #000000 bg, flush bottom)
  - x0craft-standing-light.png  (1024x1024, soft #e6e6e9 studio grey bg, flush bottom)
  - me-anime.png                (1024x1024, transparent RGBA, flush bottom)
  - me-anime-black.png          (1024x1024, pure #000000 bg, flush bottom)
  - me-anime-white.png          (1024x1024, clean #f4f3f8 off-white bg, flush bottom)
  - avatar.png                  (512x512, transparent RGBA head & shoulders crop)
  - avatar-dark.png             (512x512, pure #000000 bg)
  - avatar-light.png            (512x512, soft #e6e6e9 studio grey bg)
"""

from __future__ import annotations

from collections import deque
import math
from pathlib import Path
import shutil
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = ROOT / "tmp"
ASSETS_DIR = TMP_DIR / "raw-assets"
OUT_DIR = ROOT / "public" / "assets"

FONT_MONO_BOLD = Path("/usr/share/fonts/adobe-source-code-pro-fonts/SourceCodePro-Bold.otf")

PURE_BLACK = (0, 0, 0)         # #000000
LIGHT_STUDIO = (229, 229, 229) # #e5e5e5
LIGHT_SOFT = (230, 230, 233)   # #e6e6e9
OFF_WHITE = (244, 243, 248)    # #f4f3f8

STALE_ASSETS = (
    "x0craft-banner-dark.png",
    "x0craft-banner-light.png",
    "me-anime-smile.png",
    "me-anime-smile-black.png",
    "me-anime-smile-white.png",
)


# ---------------------------------------------------------------------------
# Color, Masking & Background Helpers
# ---------------------------------------------------------------------------

def _lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def _x0_gradient_rgb(t: float) -> tuple[int, int, int]:
    """Exact vibrant Purple (#8b5cf6) -> Pink (#ec4899) -> Bright Orange (#f97316 -> #fb923c)."""
    stops = [
        (0.00, (139, 92, 246)),   # #8b5cf6 purple
        (0.42, (236, 72, 153)),   # #ec4899 vivid pink
        (0.82, (249, 115, 22)),   # #f97316 bright orange
        (1.00, (251, 146, 60)),   # #fb923c warm orange
    ]
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return _lerp_rgb(c0, c1, (t - t0) / max(1e-6, t1 - t0))
    return stops[-1][1]


def _keep_largest_component(mask: Image.Image, thresh: int = 128) -> Image.Image:
    w, h = mask.size
    data = mask.tobytes()
    visited = bytearray(w * h)
    best_comp: list[int] = []

    for idx in range(w * h):
        if data[idx] <= thresh or visited[idx]:
            continue
        comp: list[int] = []
        queue = deque([idx])
        visited[idx] = 1
        while queue:
            cur = queue.popleft()
            comp.append(cur)
            cy, cx = divmod(cur, w)
            if cx > 0 and not visited[cur - 1] and data[cur - 1] > thresh:
                visited[cur - 1] = 1
                queue.append(cur - 1)
            if cx + 1 < w and not visited[cur + 1] and data[cur + 1] > thresh:
                visited[cur + 1] = 1
                queue.append(cur + 1)
            if cy > 0 and not visited[cur - w] and data[cur - w] > thresh:
                visited[cur - w] = 1
                queue.append(cur - w)
            if cy + 1 < h and not visited[cur + w] and data[cur + w] > thresh:
                visited[cur + w] = 1
                queue.append(cur + w)
        if len(comp) > len(best_comp):
            best_comp = comp

    keep = bytearray(w * h)
    for idx in best_comp:
        keep[idx] = 1

    return Image.frombytes("L", (w, h), bytes(data[i] if keep[i] else 0 for i in range(w * h)))


def _decontaminate_black_halo(rgba: Image.Image, radius: int = 3) -> Image.Image:
    """Pull dark semi-transparent boundary pixels toward nearest opaque interior pixel.

    Prevents dark fringe halos when compositing a character extracted from pure
    #000000 black onto light grey (#e5e5e5 / #e6e6e9) or off-white (#f4f3f8).
    """
    w, h = rgba.size
    out = rgba.copy()
    r_px = out.load()
    o_px = rgba.load()

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = o_px[x, y]
            if a == 0:
                continue
            is_rim = a < 246
            is_dark_fringe = max(r, g, b) < 36 and any(
                o_px[x + dx, y + dy][3] < 40 for dx in (-2, 0, 2) for dy in (-2, 0, 2)
                if 0 <= x + dx < w and 0 <= y + dy < h
            )
            if not (is_rim or is_dark_fringe):
                continue

            best = None
            best_score = -1.0
            for dy in range(-radius, radius + 1):
                ny = y + dy
                if not (0 <= ny < h):
                    continue
                for dx in range(-radius, radius + 1):
                    nx = x + dx
                    if not (0 <= nx < w):
                        continue
                    nr, ng, nb, na = o_px[nx, ny]
                    if na >= 248:
                        lum = (nr + ng + nb) / 3.0
                        if is_dark_fringe and lum < 24:
                            continue
                        score = na - (dx * dx + dy * dy) * 10.0
                        if score > best_score:
                            best_score = score
                            best = (nr, ng, nb)
            if best is not None:
                r_px[x, y] = (best[0], best[1], best[2], a)
    return out


def _extract_character_from_black(src: Image.Image) -> Image.Image:
    """Extract standing character cleanly from pure #000000 black background."""
    w, h = src.size
    px = src.load()
    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)

    # Flood-fill from top and left/right margins (not bottom, where character rests flush)
    queue: deque[int] = deque()
    for x in range(w):
        visited[x] = 1
        queue.append(x)
    for y in range(1, h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx]:
                visited[idx] = 1
                queue.append(idx)

    while queue:
        idx = queue.popleft()
        y, x = divmod(idx, w)
        if max(px[x, y][:3]) > 10:
            continue
        bg_mask[idx] = 1
        if x > 0 and not visited[idx - 1]:
            visited[idx - 1] = 1
            queue.append(idx - 1)
        if x + 1 < w and not visited[idx + 1]:
            visited[idx + 1] = 1
            queue.append(idx + 1)
        if y > 0 and not visited[idx - w]:
            visited[idx - w] = 1
            queue.append(idx - w)
        if y + 1 < h and not visited[idx + w]:
            visited[idx + w] = 1
            queue.append(idx + w)

    alpha = Image.frombytes("L", (w, h), bytes(0 if b else 255 for b in bg_mask))
    alpha = _keep_largest_component(alpha, thresh=128)
    alpha_er = alpha.filter(ImageFilter.MinFilter(3))
    alpha = Image.blend(alpha, alpha_er, 0.45).filter(ImageFilter.GaussianBlur(0.55))

    rgba = src.convert("RGBA")
    rgba.putalpha(alpha)
    return _decontaminate_black_halo(rgba, radius=3)


def _make_light_studio_bg(size: tuple[int, int], center_rgb: tuple[int, int, int], edge_rgb: tuple[int, int, int]) -> Image.Image:
    """Create a subtle soft studio grey radial backdrop matching x0craft-logo.jpg."""
    w, h = size
    canvas = Image.new("RGBA", size, (*edge_rgb, 255))
    highlight = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(highlight).ellipse(
        [int(w * 0.08), int(h * 0.04), int(w * 0.92), int(h * 0.96)],
        fill=(*center_rgb, 255),
    )
    highlight = highlight.filter(ImageFilter.GaussianBlur(radius=max(48, int(w * 0.12))))
    return Image.alpha_composite(canvas, highlight)


# ---------------------------------------------------------------------------
# Uniform Monospace `\x0craft` Slashed-Zero Wordmark
# ---------------------------------------------------------------------------

def _render_slashed_zero_wordmark(
    font_px: int,
    dark_mode: bool,
    include_glow: bool = True,
    backslash_alpha: int = 72,
    craft_color: tuple[int, int, int] | None = None,
) -> Image.Image:
    """Render uniform monospace `\\x0craft` wordmark with horizontal purple->pink->orange `x0` and slashed `0`."""
    ss = 2
    f_px = font_px * ss
    font = ImageFont.truetype(str(FONT_MONO_BOLD), f_px)

    probe = Image.new("L", (10, 10), 0)
    pd = ImageDraw.Draw(probe)
    adv_bs = pd.textlength("\\", font=font)
    adv_x = pd.textlength("x", font=font)
    adv_0 = pd.textlength("0", font=font)
    adv_craft = pd.textlength("craft", font=font)

    pad_x = int(round(f_px * 0.25))
    pad_y = int(round(f_px * 0.25))
    cw = int(math.ceil(adv_bs + adv_x + adv_0 + adv_craft + pad_x * 2))
    ch = int(math.ceil(f_px * 1.55 + pad_y * 2))

    x_bs = float(pad_x)
    x_x = x_bs + adv_bs
    x_0 = x_x + adv_x
    x_craft = x_0 + adv_0
    y_txt = float(pad_y)

    # Clear SourceCodePro's center dot on "0" and replace with crisp diagonal null slash "/"
    zero_only = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(zero_only).text((int(round(x_0)), int(round(y_txt))), "0", font=font, fill=255)
    zb = zero_only.getbbox()
    if zb is not None:
        zx0, zy0, zx1, zy1 = zb
        zw = zx1 - zx0
        zh = zy1 - zy0
        zd = ImageDraw.Draw(zero_only)
        zd.ellipse([zx0 + zw * 0.34, zy0 + zh * 0.35, zx1 - zw * 0.34, zy1 - zh * 0.35], fill=0)
        slash_w = max(3, int(round(zw * 0.135)))
        zd.line(
            [(zx0 + zw * 0.16, zy1 - zh * 0.13), (zx1 - zw * 0.16, zy0 + zh * 0.13)],
            fill=255,
            width=slash_w,
        )

    x_only = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(x_only).text((int(round(x_x)), int(round(y_txt))), "x", font=font, fill=255)
    x0_mask = ImageChops.lighter(x_only, zero_only)

    gx0, gy0, gx1, gy1 = x0_mask.getbbox()
    gw = max(1, gx1 - gx0)

    x0_grad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    g_px = x0_grad.load()
    m_px = x0_mask.load()
    for y in range(gy0, gy1):
        for x in range(gx0, gx1):
            a = m_px[x, y]
            if a:
                tx = (x - gx0) / gw
                r, g, b = _x0_gradient_rgb(tx)
                g_px[x, y] = (r, g, b, a)

    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if include_glow:
        glow = x0_grad.filter(ImageFilter.GaussianBlur(radius=max(5, int(round(f_px * 0.095)))))
        rc, gc, bc, ac = glow.split()
        factor = 0.62 if dark_mode else 0.30
        ac = ac.point(lambda p: int(p * factor))
        layer = Image.alpha_composite(layer, Image.merge("RGBA", (rc, gc, bc, ac)))

    layer = Image.alpha_composite(layer, x0_grad)

    # Very light subtle leading backslash "\" before x0
    bs_col = (196, 181, 253, backslash_alpha) if dark_mode else (109, 94, 141, backslash_alpha)
    bs_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(bs_layer).text((int(round(x_bs)), int(round(y_txt))), "\\", font=font, fill=bs_col)
    layer = Image.alpha_composite(layer, bs_layer)

    # Solid "craft"
    if craft_color is None:
        craft_col = (232, 230, 240, 255) if dark_mode else (33, 35, 38, 255)
    else:
        craft_col = (*craft_color, 255)
    craft_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(craft_layer).text((int(round(x_craft)), int(round(y_txt))), "craft", font=font, fill=craft_col)
    layer = Image.alpha_composite(layer, craft_layer)

    out = layer.resize((cw // ss, ch // ss), Image.Resampling.LANCZOS)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def _style_hoodie_chest_logo(img: Image.Image) -> Image.Image:
    """Slash the chest `0` and apply the matching #8b5cf6 -> #ec4899 -> #f97316 gradient on `x0`."""
    out = img.copy().convert("RGBA")
    px = out.load()

    # 1. Sample exact saturated orange of chest "0" and draw crisp diagonal null slash "/"
    samples = [
        px[x, y][:3]
        for y in range(860, 905)
        for x in range(695, 727)
        if px[x, y][0] > 210 and (px[x, y][0] - px[x, y][2]) > 120
    ]
    orange_rgb = (
        tuple(sum(c[k] for c in samples) // len(samples) for k in range(3))
        if samples
        else (228, 122, 48)
    )
    ss = 4
    ox, oy = 690, 858
    patch = Image.new("RGBA", (40 * ss, 50 * ss), (0, 0, 0, 0))
    ImageDraw.Draw(patch).line(
        [((701.5 - ox) * ss, (898.5 - oy) * ss), ((720.5 - ox) * ss, (866.5 - oy) * ss)],
        fill=(*orange_rgb, 250),
        width=int(round(3.1 * ss)),
    )
    out.alpha_composite(patch.resize((40, 50), Image.Resampling.LANCZOS), dest=(ox, oy))

    # 2. Recolor chest "x0" (x=662..730, y=854..910) smoothly with Purple -> Pink -> Orange
    px = out.load()
    cx0, cx1 = 664, 728
    for y in range(854, 910):
        for x in range(cx0, cx1 + 1):
            r, g, b, a = px[x, y]
            if r > g + 35 and r > b + 60 and r > 80:
                t = (x - cx0) / max(1.0, float(cx1 - cx0))
                gr, gg, gb = _x0_gradient_rgb(t)
                strength = min(1.0, max(0.0, (r - b) / 170.0))
                # Preserve fabric light shading envelope on the white hoodie
                nr = int(round(r * (1.0 - strength) + gr * strength * 0.92))
                ng = int(round(g * (1.0 - strength) + gg * strength * 0.92))
                nb = int(round(b * (1.0 - strength) + gb * strength * 0.92))
                px[x, y] = (nr, ng, nb, a)
    return out


# ---------------------------------------------------------------------------
# Unified Asset Generation
# ---------------------------------------------------------------------------

def generate_all() -> None:
    src_path = ASSETS_DIR / "edit-this-character-make.jpg"
    if not src_path.exists():
        raise FileNotFoundError(f"Missing canonical character source: {src_path}")

    src_raw = Image.open(src_path).convert("RGBA")
    src_with_chest = _style_hoodie_chest_logo(src_raw)
    char_rgba = _extract_character_from_black(src_with_chest)

    # 1. Square 1024x1024 full-character assets (x0craft-standing-* and me-anime*)
    # Crop tight around x=240..1170, y=50..1408 (930x1358) -> scale cleanly onto 1024x1024 flush bottom
    sq_scale = 975.0 / 1358.0
    sq_w = int(round(930 * sq_scale))
    sq_h = 975
    sq_x = (1024 - sq_w) // 2
    sq_y = 1024 - sq_h

    char_crop_rgba = char_rgba.crop((240, 50, 1170, 1408)).resize((sq_w, sq_h), Image.Resampling.LANCZOS)
    char_crop_dark = src_with_chest.crop((240, 50, 1170, 1408)).resize((sq_w, sq_h), Image.Resampling.LANCZOS)

    # Transparent RGBA me-anime.png
    me_rgba = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    me_rgba.alpha_composite(char_crop_rgba, dest=(sq_x, sq_y))
    me_rgba.save(OUT_DIR / "me-anime.png")

    # Pure #000000 black dark squares (x0craft-standing-dark.png, me-anime-black.png)
    sq_dark = Image.new("RGBA", (1024, 1024), (*PURE_BLACK, 255))
    sq_dark.alpha_composite(char_crop_dark, dest=(sq_x, sq_y))
    sq_dark_rgb = sq_dark.convert("RGB")
    sq_dark_rgb.save(OUT_DIR / "x0craft-standing-dark.png", optimize=True)
    sq_dark_rgb.save(OUT_DIR / "me-anime-black.png", optimize=True)

    # Light studio grey x0craft-standing-light.png & clean off-white me-anime-white.png
    sq_light_studio = _make_light_studio_bg((1024, 1024), (235, 235, 238), LIGHT_SOFT)
    sq_light_studio.alpha_composite(char_crop_rgba, dest=(sq_x, sq_y))
    sq_light_studio.convert("RGB").save(OUT_DIR / "x0craft-standing-light.png", optimize=True)

    sq_light_white = Image.new("RGBA", (1024, 1024), (*OFF_WHITE, 255))
    sq_light_white.alpha_composite(char_crop_rgba, dest=(sq_x, sq_y))
    sq_light_white.convert("RGB").save(OUT_DIR / "me-anime-white.png", optimize=True)

    # 2. 512x512 Head-and-shoulders Avatars (avatar.png, avatar-dark.png, avatar-light.png)
    av_box = (378, 75, 988, 685)
    av_rgba = char_rgba.crop(av_box).resize((512, 512), Image.Resampling.LANCZOS)
    av_rgba.save(OUT_DIR / "avatar.png")

    av_dark = src_with_chest.crop(av_box).resize((512, 512), Image.Resampling.LANCZOS).convert("RGB")
    av_dark.save(OUT_DIR / "avatar-dark.png", optimize=True)

    av_light = _make_light_studio_bg((512, 512), (235, 235, 238), LIGHT_SOFT)
    av_light.alpha_composite(av_rgba)
    av_light.convert("RGB").save(OUT_DIR / "avatar-light.png", optimize=True)

    # 3. 1920x1080 16:9 Brand Logo Banners (x0craft-logo-dark.png, x0craft-logo-light.png)
    ban_scale = 1045.0 / 1358.0
    ban_w = int(round(930 * ban_scale))
    ban_h = 1045
    ban_x, ban_y = 78, 1080 - ban_h

    char_ban_dark = src_with_chest.crop((240, 50, 1170, 1408)).resize((ban_w, ban_h), Image.Resampling.LANCZOS)
    char_ban_rgba = char_rgba.crop((240, 50, 1170, 1408)).resize((ban_w, ban_h), Image.Resampling.LANCZOS)

    # Dark Banner (#000000 pure black + light craft + purple->pink->orange slashed x0)
    ban_dark = Image.new("RGBA", (1920, 1080), (*PURE_BLACK, 255))
    ban_dark.alpha_composite(char_ban_dark, dest=(ban_x, ban_y))
    wm_dark = _render_slashed_zero_wordmark(font_px=224, dark_mode=True, include_glow=True, backslash_alpha=72)
    wm_x = 760 + max(0, (1100 - wm_dark.width) // 2)
    wm_y = 540 - wm_dark.height // 2
    ban_dark.alpha_composite(wm_dark, dest=(wm_x, wm_y))
    ban_dark.convert("RGB").save(OUT_DIR / "x0craft-logo-dark.png", optimize=True)

    # Light Banner (soft studio grey #e5e5e5 + dark charcoal craft + purple->pink->orange slashed x0)
    ban_light = _make_light_studio_bg((1920, 1080), (234, 234, 236), LIGHT_STUDIO)
    ban_light.alpha_composite(char_ban_rgba, dest=(ban_x, ban_y))
    wm_light = _render_slashed_zero_wordmark(font_px=224, dark_mode=False, include_glow=True, backslash_alpha=72)
    ban_light.alpha_composite(wm_light, dest=(wm_x, wm_y))
    ban_light.convert("RGB").save(OUT_DIR / "x0craft-logo-light.png", optimize=True)

    print("[ok] generated all uniform brand assets from edit-this-character-make.jpg")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Clean deprecated character assets
    for stale in STALE_ASSETS:
        for d in (OUT_DIR, TMP_DIR):
            p = d / stale
            if p.exists():
                p.unlink()

    generate_all()

    for png in sorted(OUT_DIR.glob("*.png")):
        shutil.copy2(png, TMP_DIR / png.name)
    for svg in sorted(OUT_DIR.glob("x0craft-logo*.svg")):
        shutil.copy2(svg, TMP_DIR / svg.name)
    print(f"[ok] copied all generated assets into {TMP_DIR.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
