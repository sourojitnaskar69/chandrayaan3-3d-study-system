"""
High-Resolution Photorealistic PBR Texture Generator (1024x1024 / 1024x1536)
Calibrated directly against ISRO Chandrayaan-3 flight-hardware clean-room photos
(im_clean_01/02.jpg, lm_clean_01/03.jpg, pm_main.jpg):
  - gold_mli_albedo.png + gold_mli_normal.png  (rich faceted mirror-amber Kapton MLI + tape seams)
  - solar_vikram_albedo.png                    (deep glossy midnight-indigo-plum GaAs cells w/ silver fingers)
  - solar_pm_albedo.png                        (dark charcoal-plum PM wing cells w/ crisp busbars)
  - osr_mirror_albedo.png                      (cool silver-white OSR optical solar reflector tile grid)
  - ramp_door_albedo.png                       (jet-black door, pure white checkerboards, Tricolor INDIA/ISRO plaque)
  - footpad_cu_albedo.png                      (deep burnished amber-bronze anodized honeycomb drum)
  - titanium_albedo.png                        (fine brushed Ti-6Al-4V champagne-gunmetal finish)
"""
from __future__ import annotations
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _font(sz: int, bold: bool = True):
    for p in [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
              r"C:\Windows\Fonts\segoeuib.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _height_to_normal(h: np.ndarray, strength: float = 9.0) -> Image.Image:
    # Seamless central-difference Sobel-like gradient via wrap roll
    dx = ((np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
          + (np.roll(np.roll(h, -1, axis=0), -1, axis=1) - np.roll(np.roll(h, -1, axis=0), 1, axis=1)) * 0.25
          + (np.roll(np.roll(h, 1, axis=0), -1, axis=1) - np.roll(np.roll(h, 1, axis=0), 1, axis=1)) * 0.25) * strength
    dy = ((np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
          + (np.roll(np.roll(h, -1, axis=0), -1, axis=1) - np.roll(np.roll(h, 1, axis=0), -1, axis=1)) * 0.25
          + (np.roll(np.roll(h, -1, axis=0), 1, axis=1) - np.roll(np.roll(h, 1, axis=0), 1, axis=1)) * 0.25) * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB")


def _tileable_ridge(size: int, grid: int, rng: np.random.Generator, pwr: float) -> np.ndarray:
    low = rng.uniform(0.0, 1.0, (grid, grid)).astype(np.float32)
    # Pad 1 pixel periodically before resizing so tiles wrap seamlessly!
    pad = np.pad(low, 1, mode="wrap")
    im = Image.fromarray((pad * 255).astype(np.uint8)).resize((size + 2 * (size // grid), size + 2 * (size // grid)), Image.BICUBIC)
    arr = np.asarray(im, np.float32) / 255.0
    m = size // grid
    arr = arr[m:m + size, m:m + size]
    if arr.shape != (size, size):
        arr = np.asarray(Image.fromarray((arr * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR), np.float32) / 255.0
    return (1.0 - np.abs(arr * 2.0 - 1.0)) ** pwr


def make_gold_mli_pbr(tex_dir: str, size: int = 1024, seed: int = 42):
    """Authentic rich mirror-bright amber-gold crinkled Kapton foil matching lm_clean_03 & im_clean_01."""
    rng = np.random.default_rng(seed)
    h = np.zeros((size, size), dtype=np.float32)
    # Multi-scale sharp faceted Kapton creases (big drape folds + medium crinkles + crisp micro-facets)
    for grid, w, pwr in [(5, 0.30, 1.1), (10, 0.25, 1.35), (20, 0.21, 1.5), (40, 0.14, 1.65), (80, 0.10, 1.5)]:
        h += _tileable_ridge(size, grid, rng, pwr) * w
    # Diagonal angular crease veins characteristic of folded aluminized Kapton blankets
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    for ang, freq, amp in [(0.62, 6.0, 0.11), (-0.83, 8.0, 0.09), (1.18, 11.0, 0.06)]:
        ph = rng.uniform(0, 6.28)
        wave = np.sin((xx * np.cos(ang) + yy * np.sin(ang)) * 2.0 * np.pi * freq + ph + h * 2.4)
        h += (1.0 - np.abs(wave)) ** 2.2 * amp
    h = (h - h.min()) / max(h.max() - h.min(), 1e-6)

    # Subtle stitched Kapton tape seams (real MLI blanket edges)
    seam_mask = np.zeros((size, size), dtype=np.float32)
    for s in (0, size // 2):
        h[max(0, s - 3):min(size, s + 3), :] *= 0.58
        h[:, max(0, s - 3):min(size, s + 3)] *= 0.58
        seam_mask[max(0, s - 2):min(size, s + 2), :] = 1.0
        seam_mask[:, max(0, s - 2):min(size, s + 2)] = 1.0

    # Real ISRO Kapton gold palette (warm burnished amber crevices -> vivid mirror gold -> champagne crests)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb[:, :, 0] = 0.62 + 0.37 * (h ** 0.78)       # rich amber-gold red
    rgb[:, :, 1] = 0.44 + 0.42 * (h ** 1.05)       # warm gold green (no sickly yellow-green!)
    rgb[:, :, 2] = 0.03 + 0.24 * (h ** 2.80)       # bronze troughs -> bright foil specular crests
    # Slightly darker amber tape along blanket seams
    rgb = rgb * (1.0 - 0.18 * seam_mask[:, :, None]) + np.array([0.70, 0.42, 0.04])[None, None, :] * (0.18 * seam_mask[:, :, None])

    alb_p = os.path.join(tex_dir, "gold_mli_albedo.png")
    nrm_p = os.path.join(tex_dir, "gold_mli_normal.png")
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB").save(alb_p, "PNG")
    _height_to_normal(h, strength=12.0).save(nrm_p, "PNG")
    return alb_p, nrm_p


def make_solar_pbr(path: str, size: int = 1024, cols: int = 12, rows: int = 8,
                   cell_rgb=(20, 11, 56), bg_rgb=(9, 8, 16), bus_rgb=(196, 202, 218),
                   finger_rgb=(92, 92, 138)):
    img = Image.new("RGB", (size, size), bg_rgb)
    d = ImageDraw.Draw(img)
    pad = 16
    cw, ch = (size - 2 * pad) / cols, (size - 2 * pad) / rows
    rng = np.random.default_rng(101 if cols == 12 else 202)
    for r in range(rows):
        for c in range(cols):
            x0, y0 = pad + c * cw + 3, pad + r * ch + 3
            x1, y1 = pad + (c + 1) * cw - 3, pad + (r + 1) * ch - 3
            t = int(rng.integers(-5, 6))
            col = tuple(max(0, min(255, cell_rgb[i] + t * (2 if i == 2 else 1))) for i in range(3))
            cf = min(cw, ch) * 0.14
            poly = [(x0 + cf, y0), (x1 - cf, y0), (x1, y0 + cf), (x1, y1 - cf),
                    (x1 - cf, y1), (x0 + cf, y1), (x0, y1 - cf), (x0, y0 + cf)]
            d.polygon(poly, fill=col, outline=(112, 118, 148))
            # Ultra-crisp fine collector fingers across each cell
            for fy in np.linspace(y0 + 7, y1 - 7, 9):
                d.line([(x0 + 4, fy), (x1 - 4, fy)], fill=finger_rgb, width=1)
            # Corner silver interconnect tabs (visible close-up in lm_clean_03!)
            d.rectangle([x0 + cf * 0.45, y0 + 2, x0 + cf * 0.45 + 7, y0 + 8], fill=bus_rgb)
            d.rectangle([x1 - cf * 0.45 - 7, y1 - 8, x1 - cf * 0.45, y1 - 2], fill=bus_rgb)
            # Center busbar strip
            mx = (x0 + x1) * 0.5
            d.line([(mx, y0 + 2), (mx, y1 - 2)], fill=(158, 166, 190), width=1)
    # Brushed anodized silver perimeter bezel
    d.rectangle([0, 0, size - 1, size - 1], outline=(176, 182, 194), width=12)
    d.rectangle([12, 12, size - 13, size - 13], outline=(78, 84, 96), width=2)
    img.save(path, "PNG")
    return path


def make_osr_mirror(path: str, size: int = 512):
    """Cool mirror-silver Optical Solar Reflector glass tile grid matching PM & Top Deck in im_clean_01/02."""
    img = Image.new("RGB", (size, size), (226, 232, 240))
    d = ImageDraw.Draw(img)
    step = 32
    rng = np.random.default_rng(7)
    for r in range(0, size, step):
        for c in range(0, size, step):
            dv = int(rng.integers(-9, 10))
            col = (max(198, min(244, 224 + dv)),
                   max(205, min(248, 230 + dv)),
                   max(216, min(255, 240 + dv)))
            d.rectangle([c + 1, r + 1, c + step - 2, r + step - 2], fill=col, outline=(138, 150, 170))
            # Subtle specular diagonal glint inside mirrored quartz tiles
            d.line([(c + 4, r + 4), (c + step - 12, r + 4)], fill=(248, 250, 255), width=1)
    d.line([(0, size // 2), (size, size // 2)], fill=(112, 122, 138), width=2)
    d.line([(size // 2, 0), (size // 2, size)], fill=(112, 122, 138), width=2)
    img.save(path, "PNG")
    return path


def make_ramp_door(path: str, w: int = 1024, h: int = 1536):
    """High-res jet-black outer ramp door matching lm_clean_01.jpg verbatim."""
    img = Image.new("RGB", (w, h), (16, 18, 22))
    d = ImageDraw.Draw(img)
    # Brushed dark anodized side channels with bright silver rivets
    d.rectangle([0, 0, 50, h], fill=(32, 36, 42))
    d.rectangle([w - 50, 0, w, h], fill=(32, 36, 42))
    for y in range(56, h - 40, 80):
        d.ellipse([16, y - 7, 30, y + 7], fill=(198, 204, 212), outline=(92, 96, 104), width=1)
        d.ellipse([w - 30, y - 7, w - 16, y + 7], fill=(198, 204, 212), outline=(92, 96, 104), width=1)
    # Top bay notch + latch brackets
    d.rectangle([210, 0, w - 210, 72], fill=(8, 10, 14))
    d.rectangle([62, 28, 176, 68], fill=(190, 196, 206))
    d.rectangle([w - 176, 28, w - 62, 68], fill=(190, 196, 206))
    # Upper optical calibration checkerboard (3×4)
    cx0, cy0, sq = w // 2 - 128, 260, 64
    for r in range(3):
        for c in range(4):
            d.rectangle([cx0 + c * sq, cy0 + r * sq, cx0 + (c + 1) * sq, cy0 + (r + 1) * sq],
                        fill=(248, 250, 252) if (r + c) % 2 == 0 else (12, 14, 18))
    # ILSA recessed bezel border (subtle gold Kapton trim)
    d.rectangle([252, 502, w - 252, 906], outline=(188, 152, 42), width=8, fill=(28, 24, 18))
    d.rectangle([264, 514, w - 264, 894], outline=(112, 118, 126), width=4, fill=(24, 22, 18))
    # White National Plaque: Tricolor + Ashoka Chakra + Emblem + ISRO / INDIA
    px0, py0, px1, py1 = 272, 948, w - 272, 1136
    d.rectangle([px0, py0, px1, py1], fill=(248, 250, 252), outline=(140, 146, 156), width=4)
    fx0, fy0, fx1, fy1 = w // 2 - 74, py0 + 56, w // 2 + 74, py0 + 154
    fh3 = (fy1 - fy0) // 3
    d.rectangle([fx0, fy0, fx1, fy0 + fh3], fill=(255, 120, 20))
    d.rectangle([fx0, fy0 + fh3, fx1, fy0 + 2 * fh3], fill=(255, 255, 255))
    d.rectangle([fx0, fy0 + 2 * fh3, fx1, fy1], fill=(19, 136, 8))
    ccx, ccy, rad = (fx0 + fx1) // 2, fy0 + fh3 + fh3 // 2, max(10, fh3 // 2 - 2)
    d.ellipse([ccx - rad, ccy - rad, ccx + rad, ccy + rad], outline=(0, 0, 128), width=3)
    d.ellipse([ccx - 3, ccy - 3, ccx + 3, ccy + 3], fill=(0, 0, 128))
    # Emblem silhouette
    d.rectangle([w // 2 - 20, py0 + 12, w // 2 + 20, py0 + 44], fill=(48, 52, 60))
    fnt = _font(36)
    d.text((px0 + 26, py0 + 84), "ISRO", fill=(20, 44, 108), font=fnt)
    d.text((fx1 + 18, py0 + 84), "INDIA", fill=(22, 24, 30), font=fnt)
    # Lower wide optical checkerboard (3×11)
    lsq = 68
    lx0, ly0 = (w - 11 * lsq) // 2, 1196
    for r in range(3):
        for c in range(11):
            d.rectangle([lx0 + c * lsq, ly0 + r * lsq, lx0 + (c + 1) * lsq, ly0 + (r + 1) * lsq],
                        fill=(248, 250, 252) if (r + c) % 2 == 0 else (12, 14, 18))
    d.rectangle([132, h - 84, w - 132, h - 62], fill=(226, 230, 236))
    img.save(path, "PNG")
    return path


def make_honeycomb_cu(path: str, size: int = 512):
    """Deep burnished translucent amber-bronze metallic drum matching im_clean_01 & lm_clean_01 footpads."""
    rng = np.random.default_rng(33)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # Fine vertical brushed anodized aluminum band + subtle honeycomb sheen
    brush = rng.normal(0.0, 0.025, (1, size)) + rng.normal(0.0, 0.012, (size, size))
    band = 0.08 * np.sin(yy * 2.0 * np.pi * 6.0)
    seam = np.where((np.abs(xx - 0.5) < 0.008) | (xx < 0.008) | (xx > 0.992), -0.14, 0.0)
    # Faint internal hexagonal honeycomb cell shimmer visible through amber foil
    hx = np.cos(xx * 2.0 * np.pi * 24.0) * np.cos(yy * 2.0 * np.pi * 24.0)
    hex_pat = np.clip(hx, -1.0, 1.0) * 0.035
    v = np.clip(0.55 + brush + band + seam + hex_pat, 0.18, 0.95)
    rgb = np.stack([v * 0.88, v * 0.42, v * 0.13], axis=-1)
    img = Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    # Upper & lower crisp anodized rim strips
    d.rectangle([0, 0, size, 18], fill=(168, 92, 34))
    d.rectangle([0, size - 18, size, size], fill=(108, 48, 16))
    img.save(path, "PNG")
    return path


def make_titanium(path: str, size: int = 512, seed: int = 77):
    rng = np.random.default_rng(seed)
    st = rng.normal(0.0, 0.038, (size, 1)) + rng.normal(0.0, 0.014, (size, size))
    a = np.clip(0.72 + st, 0.54, 0.88)
    rgb = np.stack([a * 0.97, a * 0.93, a * 0.87], axis=-1)
    Image.fromarray((rgb * 255).astype(np.uint8), "RGB").save(path, "PNG")
    return path


def generate_all(tex_dir: str) -> dict:
    os.makedirs(tex_dir, exist_ok=True)
    gm_a, gm_n = make_gold_mli_pbr(tex_dir, size=1024)
    return {
        "gold_mli": gm_a,
        "gold_mli_normal": gm_n,
        "solar_gaas": make_solar_pbr(os.path.join(tex_dir, "solar_vikram_albedo.png"), size=1024,
                                     cols=12, rows=8, cell_rgb=(22, 11, 58), bg_rgb=(8, 7, 15),
                                     bus_rgb=(198, 204, 220), finger_rgb=(86, 84, 134)),
        "solar_pm": make_solar_pbr(os.path.join(tex_dir, "solar_pm_albedo.png"), size=1024,
                                   cols=10, rows=10, cell_rgb=(24, 21, 34), bg_rgb=(10, 10, 14),
                                   bus_rgb=(202, 206, 214), finger_rgb=(96, 94, 118)),
        "osr_mirror": make_osr_mirror(os.path.join(tex_dir, "osr_mirror_albedo.png"), size=512),
        "ramp_door": make_ramp_door(os.path.join(tex_dir, "ramp_door_albedo.png"), w=1024, h=1536),
        "copper_footpad": make_honeycomb_cu(os.path.join(tex_dir, "footpad_cu_albedo.png"), size=512),
        "titanium": make_titanium(os.path.join(tex_dir, "titanium_albedo.png"), size=512),
    }


if __name__ == "__main__":
    print(generate_all(r"I:\Vikram_Pragyan_3D_Study_System\cad\textures"))
