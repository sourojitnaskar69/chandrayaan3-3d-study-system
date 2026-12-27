"""
High-Resolution Photorealistic PBR Texture Generator (1024x1024 / 512x768)
Matched directly to ISRO Chandrayaan-3 flight-hardware photos (im_clean_01/02.jpg, lm_clean_01/03.jpg):
  - gold_mli_albedo.png + gold_mli_normal.png  (sharp faceted Kapton crinkles!)
  - solar_vikram_albedo.png                    (deep purple-indigo GaAs cells w/ silver fingers)
  - solar_pm_albedo.png                        (dark charcoal-indigo PM wing cells w/ frames)
  - osr_mirror_albedo.png                      (silver-white OSR optical solar reflector tile grid)
  - ramp_door_albedo.png                       (ISRO/INDIA Tricolor + upper/lower checkerboards)
  - footpad_cu_albedo.png                      (copper-amber ribbed honeycomb drum)
  - titanium_albedo.png                        (brushed Ti-6Al-4V propellant tank finish)
"""
from __future__ import annotations
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _font(sz: int, bold: bool = True):
    for p in [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
              r"C:\Windows\Fonts\segoeuib.ttf"]:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


def _height_to_normal(h: np.ndarray, strength: float = 5.5) -> Image.Image:
    # Seamless Sobel-like gradient via roll
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB")


def make_gold_mli_pbr(tex_dir: str, size: int = 512, seed: int = 42):
    rng = np.random.default_rng(seed)
    h = np.zeros((size, size), dtype=np.float32)
    # Sharp ridged multi-scale Kapton creases matching im_clean_01/02!
    for grid, w, pwr in [(6, 0.28, 1.15), (12, 0.26, 1.3), (24, 0.22, 1.4), (48, 0.14, 1.5), (96, 0.10, 1.4)]:
        low = rng.uniform(0.0, 1.0, (grid, grid)).astype(np.float32)
        im = Image.fromarray((low * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
        arr = np.asarray(im, np.float32) / 255.0
        ridge = 1.0 - np.abs(arr * 2.0 - 1.0)
        h += (ridge ** pwr) * w
    h = (h - h.min()) / max(h.max() - h.min(), 1e-6)
    # Subtle stitched MLI quilt grid seams (tape edges visible on flight hardware!)
    for s in (0, size // 2):
        h[max(0, s-2):min(size, s+2), :] *= 0.65
        h[:, max(0, s-2):min(size, s+2)] *= 0.65
    # Authentic vivid spacecraft Kapton gold (bright greenish-amber gold from im_clean_01/02!)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb[:, :, 0] = 0.78 + 0.22 * h
    rgb[:, :, 1] = 0.60 + 0.32 * (h ** 1.08)
    rgb[:, :, 2] = 0.06 + 0.18 * (h ** 2.2)
    alb_p = os.path.join(tex_dir, "gold_mli_albedo.png")
    nrm_p = os.path.join(tex_dir, "gold_mli_normal.png")
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.SHARPEN).save(alb_p, "PNG")
    _height_to_normal(h, strength=8.5).save(nrm_p, "PNG")
    return alb_p, nrm_p


def make_solar_pbr(path: str, size: int = 512, cols: int = 12, rows: int = 8,
                   cell_rgb=(28, 16, 82), bg_rgb=(12, 10, 24), bus_rgb=(178, 184, 204)):
    img = Image.new("RGB", (size, size), bg_rgb)
    d = ImageDraw.Draw(img)
    pad = 8
    cw, ch = (size - 2 * pad) / cols, (size - 2 * pad) / rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = pad + c * cw + 2, pad + r * ch + 2
            x1, y1 = pad + (c + 1) * cw - 2, pad + (r + 1) * ch - 2
            t = ((r * 7 + c * 13) % 7) - 3
            col = tuple(max(0, min(255, cell_rgb[i] + t * (2 if i == 2 else 1))) for i in range(3))
            cf = min(cw, ch) * 0.14
            poly = [(x0+cf,y0),(x1-cf,y0),(x1,y0+cf),(x1,y1-cf),(x1-cf,y1),(x0+cf,y1),(x0,y1-cf),(x0,y0+cf)]
            d.polygon(poly, fill=col, outline=(120, 128, 158))
            for fy in np.linspace(y0 + 5, y1 - 5, 5):
                d.line([(x0 + 3, fy), (x1 - 3, fy)], fill=(86, 88, 130), width=1)
            d.rectangle([x0 + cf * 0.55, y0 + 2, x0 + cf * 0.55 + 4, y0 + 5], fill=bus_rgb)
            d.rectangle([x1 - cf * 0.55 - 4, y1 - 5, x1 - cf * 0.55, y1 - 2], fill=bus_rgb)
    d.rectangle([0, 0, size - 1, size - 1], outline=(165, 170, 182), width=6)
    img.save(path, "PNG")
    return path


def make_osr_mirror(path: str, size: int = 512):
    """Silver-white Optical Solar Reflector mirror tile grid matching PM & Top Deck in im_clean_02!"""
    img = Image.new("RGB", (size, size), (222, 228, 236))
    d = ImageDraw.Draw(img)
    step = 32
    for r in range(0, size, step):
        for c in range(0, size, step):
            v = ((r * 3 + c * 5) // 32) % 10
            col = (212 + v, 218 + v, 228 + min(v, 8))
            d.rectangle([c + 1, r + 1, c + step - 2, r + step - 2], fill=col, outline=(156, 166, 182))
    # Subtle Kapton backing seam cross
    d.line([(0, size // 2), (size, size // 2)], fill=(120, 128, 142), width=2)
    d.line([(size // 2, 0), (size // 2, size)], fill=(120, 128, 142), width=2)
    img.save(path, "PNG")
    return path


def make_ramp_door(path: str, w: int = 512, h: int = 768):
    img = Image.new("RGB", (w, h), (20, 22, 26))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 24, h], fill=(38, 42, 48))
    d.rectangle([w - 24, 0, w, h], fill=(38, 42, 48))
    for y in range(28, h - 20, 40):
        d.ellipse([8, y - 4, 16, y + 4], fill=(185, 190, 198))
        d.ellipse([w - 16, y - 4, w - 8, y + 4], fill=(185, 190, 198))
    d.rectangle([105, 0, w - 105, 36], fill=(10, 12, 16))
    d.rectangle([30, 14, 88, 34], fill=(180, 186, 195))
    d.rectangle([w - 88, 14, w - 30, 34], fill=(180, 186, 195))
    # Upper optical checkerboard (3×4)
    cx0, cy0, sq = w // 2 - 64, 130, 32
    for r in range(3):
        for c in range(4):
            d.rectangle([cx0+c*sq, cy0+r*sq, cx0+(c+1)*sq, cy0+(r+1)*sq],
                        fill=(244, 246, 250) if (r + c) % 2 == 0 else (16, 18, 22))
    # ILSA bezel border
    d.rectangle([128, 252, w - 128, 452], outline=(112, 118, 126), width=4, fill=(32, 30, 24))
    # White National Plaque: Tricolor + Ashoka Chakra + ISRO / INDIA
    px0, py0, px1, py1 = 136, 474, w - 136, 568
    d.rectangle([px0, py0, px1, py1], fill=(244, 246, 248), outline=(145, 150, 156), width=2)
    fx0, fy0, fx1, fy1 = w // 2 - 36, py0 + 28, w // 2 + 36, py0 + 76
    fh3 = (fy1 - fy0) // 3
    d.rectangle([fx0, fy0, fx1, fy0 + fh3], fill=(255, 128, 28))
    d.rectangle([fx0, fy0 + fh3, fx1, fy0 + 2 * fh3], fill=(252, 252, 252))
    d.rectangle([fx0, fy0 + 2 * fh3, fx1, fy1], fill=(18, 136, 42))
    ccx, ccy, rad = (fx0 + fx1) // 2, fy0 + fh3 + fh3 // 2, max(5, fh3 // 2 - 1)
    d.ellipse([ccx - rad, ccy - rad, ccx + rad, ccy + rad], outline=(14, 34, 130), width=2)
    d.ellipse([ccx - 2, ccy - 2, ccx + 2, ccy + 2], fill=(14, 34, 130))
    d.rectangle([w // 2 - 10, py0 + 6, w // 2 + 10, py0 + 22], fill=(55, 58, 66))
    fnt = _font(17)
    d.text((px0 + 12, py0 + 42), "ISRO", fill=(26, 46, 98), font=fnt)
    d.text((fx1 + 8, py0 + 42), "INDIA", fill=(26, 28, 34), font=fnt)
    # Lower wide checkerboard (3×11)
    lsq = 34
    lx0, ly0 = (w - 11 * lsq) // 2, 598
    for r in range(3):
        for c in range(11):
            d.rectangle([lx0+c*lsq, ly0+r*lsq, lx0+(c+1)*lsq, ly0+(r+1)*lsq],
                        fill=(244, 246, 250) if (r + c) % 2 == 0 else (16, 18, 22))
    d.rectangle([66, h - 42, w - 66, h - 32], fill=(228, 232, 236))
    img.save(path, "PNG")
    return path


def make_honeycomb_cu(path: str, size: int = 256):
    img = Image.new("RGB", (size, size), (124, 52, 20))
    d = ImageDraw.Draw(img)
    for y in range(0, size, 16):
        d.rectangle([0, y, size, y + 10], fill=(152, 68, 26) if (y // 16) % 2 == 0 else (96, 40, 14))
    for x in range(0, size, 24):
        d.line([(x, 0), (x, size)], fill=(66, 26, 10), width=2)
    img.save(path, "PNG")
    return path


def make_titanium(path: str, size: int = 256, seed: int = 77):
    rng = np.random.default_rng(seed)
    st = rng.normal(0.0, 0.04, (size, 1)) + rng.normal(0.0, 0.015, (size, size))
    a = np.clip(0.73 + st, 0.56, 0.89)
    rgb = np.stack([a * 0.96, a * 0.94, a * 0.90], axis=-1)
    Image.fromarray((rgb * 255).astype(np.uint8), "RGB").save(path, "PNG")
    return path


def generate_all(tex_dir: str) -> dict:
    os.makedirs(tex_dir, exist_ok=True)
    gm_a, gm_n = make_gold_mli_pbr(tex_dir)
    return {
        "gold_mli": gm_a,
        "gold_mli_normal": gm_n,
        "solar_gaas": make_solar_pbr(os.path.join(tex_dir, "solar_vikram_albedo.png"), cell_rgb=(36, 18, 92), bg_rgb=(14, 10, 28)),
        "solar_pm": make_solar_pbr(os.path.join(tex_dir, "solar_pm_albedo.png"), cols=10, rows=10, cell_rgb=(28, 26, 42), bg_rgb=(14, 14, 18), bus_rgb=(188, 192, 200)),
        "osr_mirror": make_osr_mirror(os.path.join(tex_dir, "osr_mirror_albedo.png")),
        "ramp_door": make_ramp_door(os.path.join(tex_dir, "ramp_door_albedo.png")),
        "copper_footpad": make_honeycomb_cu(os.path.join(tex_dir, "footpad_cu_albedo.png")),
        "titanium": make_titanium(os.path.join(tex_dir, "titanium_albedo.png")),
    }


if __name__ == "__main__":
    print(generate_all(r"I:\Vikram_Pragyan_3D_Study_System\cad\textures"))
