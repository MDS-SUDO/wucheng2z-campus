#!/usr/bin/env python3
"""Generate procedural PBR-ish textures for the Wucheng No.2 Middle School campus.

All textures are generated from code so the project has no external art dependencies.
Run: python3 tools/gen_textures.py
Output: assets/textures/*.png
"""
from __future__ import annotations

import math
import os
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SC_INDEX = 2  # Simplified Chinese face inside the Noto CJK collection


def font(size: int, serif: bool = False, index: int | None = None):
    path = SERIF if serif else SANS
    return ImageFont.truetype(path, size, index=SC_INDEX if index is None else index)


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def add_noise(arr: np.ndarray, amount: float = 8.0, blur: float = 0.0) -> np.ndarray:
    n = rng(int(arr.sum()) % 100000).normal(0, amount, arr.shape[:2])
    if blur > 0:
        im = Image.fromarray(np.uint8(np.clip(n + 128, 0, 255)))
        im = im.filter(ImageFilter.GaussianBlur(blur))
        n = np.asarray(im, dtype=np.float32) - 128
    out = arr.astype(np.float32)
    if out.ndim == 2:
        out = out[..., None]
    out = out + n[..., None]
    return np.uint8(np.clip(out, 0, 255))


def save(im: Image.Image, name: str) -> None:
    path = OUT / name
    im.save(path)
    print("wrote", path.relative_to(ROOT), im.size)


def gradient_glass(w: int, h: int, top=(45, 66, 86), bottom=(17, 28, 42), seed=1) -> Image.Image:
    a = np.zeros((h, w, 3), dtype=np.float32)
    for y in range(h):
        t = y / max(1, h - 1)
        for c in range(3):
            a[y, :, c] = top[c] * (1 - t) + bottom[c] * t
    r = rng(seed)
    # a few soft diagonal reflections
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(4):
        cx = r.integers(0, w)
        width = r.integers(w // 14, w // 5)
        band = np.clip(1 - np.abs((xx - yy * 0.35 - cx) / width), 0, 1) ** 2
        a += band[..., None] * r.uniform(8, 24) * np.array([0.75, 0.9, 1.0])
    # slight vertical sky reflection
    a += (np.sin(yy / h * math.pi) * 14)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def make_facade(name: str, wall, band, glass_top, glass_bot, *, accent=None,
                window=(98, 54, 414, 338), center_mullion=True, seed=10,
                curtain=False, frame_color=None) -> None:
    S = 512
    accent = accent or wall
    frame = frame_color or band
    im = Image.new("RGB", (S, S), wall)
    d = ImageDraw.Draw(im, "RGBA")

    # wall panel seams
    for x in range(0, S, 128):
        d.line([(x, 0), (x, S)], fill=(0, 0, 0, 22), width=2)
        d.line([(x + 2, 0), (x + 2, S)], fill=(255, 255, 255, 14), width=1)

    # stone / tile band at floor slab
    d.rectangle([0, 0, S, 16], fill=band)
    d.rectangle([0, 440, S, S], fill=band)
    d.line([(0, 16), (S, 16)], fill=(0, 0, 0, 50), width=2)
    d.line([(0, 440), (S, 440)], fill=(0, 0, 0, 55), width=2)
    d.line([(0, 444), (S, 444)], fill=(255, 255, 255, 45), width=2)

    if curtain:
        # full-height curtain wall: grid of glass panes
        gx0, gy0, gx1, gy1 = 10, 20, S - 10, S - 24
        glass = gradient_glass(gx1 - gx0, gy1 - gy0, glass_top, glass_bot, seed)
        im.paste(glass, (gx0, gy0))
        d = ImageDraw.Draw(im, "RGBA")
        for x in range(gx0, gx1 + 1, 74):
            d.line([(x, gy0), (x, gy1)], fill=frame, width=5)
            d.line([(x + 3, gy0), (x + 3, gy1)], fill=(0, 0, 0, 50), width=1)
        for y in range(gy0, gy1 + 1, 118):
            d.line([(gx0, y), (gx1, y)], fill=frame, width=5)
        # mullions dark seam
        for x in range(gx0, gx1 + 1, 74):
            d.line([(x + 4, gy0), (x + 4, gy1)], fill=(15, 20, 24, 80), width=1)
    else:
        x0, y0, x1, y1 = window
        # recess shadow
        d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 10], fill=(25, 21, 18, 80))
        # frame
        d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=frame)
        # glass
        glass = gradient_glass(x1 - x0, y1 - y0, glass_top, glass_bot, seed)
        im.paste(glass, (x0, y0))
        d = ImageDraw.Draw(im, "RGBA")
        if center_mullion:
            cx = (x0 + x1) // 2
            d.rectangle([cx - 5, y0, cx + 5, y1], fill=frame)
            d.line([(cx + 6, y0), (cx + 6, y1)], fill=(0, 0, 0, 60), width=2)
            d.line([(cx - 6, y0), (cx - 6, y1)], fill=(255, 255, 255, 35), width=1)
            # transom
            ty = y0 + (y1 - y0) // 3
            d.rectangle([x0, ty - 3, x1, ty + 3], fill=frame)
        # inner reflections
        d.line([(x0 + 10, y1 - 20), (x0 + 80, y0 + 10)], fill=(200, 225, 240, 22), width=8)
        d.line([(x0 + 140, y1 - 30), (x0 + 200, y0 + 20)], fill=(200, 225, 240, 14), width=5)

    # spandrel panel with subtle tile variation
    if not curtain:
        d.rectangle([44, 372, 468, 438], fill=accent)
        d.line([(44, 372), (468, 372)], fill=(255, 255, 255, 50), width=2)
        d.line([(44, 438), (468, 438)], fill=(0, 0, 0, 45), width=2)
        # small drain / vent
        d.rectangle([466, 408, 480, 426], fill=(90, 86, 80, 120))

    arr = np.asarray(im).astype(np.float32)
    # grime: darker bottom edge and occasional vertical streaks
    yy, xx = np.mgrid[0:S, 0:S]
    grime = (yy / S) ** 4 * 16
    arr -= grime[..., None]
    r = rng(seed + 99)
    for _ in range(6):
        cx = r.integers(0, S)
        arr[:, cx:cx + 2, :] -= r.uniform(4, 12)
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    # soften tiny details a little
    im = im.filter(ImageFilter.SMOOTH_MORE)
    save(im, name)

    # ORM: R=AO, G=roughness, B=metallic
    orm = Image.new("RGB", (S, S), (255, 205, 0))
    od = ImageDraw.Draw(orm)
    if curtain:
        od.rectangle([10, 20, S - 10, S - 24], fill=(255, 70, 0))
    else:
        x0, y0, x1, y1 = window
        od.rectangle([x0, y0, x1, y1], fill=(255, 70, 0))
        od.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], outline=(255, 150, 0), width=4)
    save(orm, "facade_" + name.split("facade_", 1)[1].replace(".png", "") + "_orm.png")


def make_roof(name: str, base, seam=None, tile=False, solar=False, seed=20):
    S = 512
    r = rng(seed)
    arr = np.empty((S, S, 3), dtype=np.float32)
    arr[:] = base
    arr += r.normal(0, 6, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    if tile:
        for y in range(0, S, 32):
            d.line([(0, y), (S, y)], fill=(0, 0, 0, 55), width=2)
            d.line([(0, y + 2), (S, y + 2)], fill=(255, 255, 255, 26), width=1)
            off = 0 if (y // 32) % 2 == 0 else 32
            for x in range(-off, S, 64):
                d.line([(x, y), (x, y + 32)], fill=(0, 0, 0, 36), width=2)
    if seam:
        for x in range(0, S, 64):
            d.line([(x, 0), (x, S)], fill=seam + (90,), width=3)
            d.line([(x + 4, 0), (x + 4, S)], fill=(255, 255, 255, 25), width=1)
    if solar:
        # blue-black PV arrays with silver framing
        d.rectangle([0, 0, S, S], fill=(12, 22, 42))
        for y in range(8, S, 84):
            for x in range(8, S, 64):
                d.rectangle([x, y, x + 58, y + 74], fill=(20, 38, 78), outline=(150, 160, 170, 220), width=2)
                for k in range(1, 4):
                    d.line([(x + k * 15, y + 2), (x + k * 15, y + 72)], fill=(60, 80, 110, 80), width=1)
                for k in range(1, 3):
                    d.line([(x + 2, y + k * 25), (x + 56, y + k * 25)], fill=(10, 20, 40, 100), width=1)
                d.line([(x + 4, y + 4), (x + 54, y + 4)], fill=(190, 210, 235, 70), width=2)
    im = im.filter(ImageFilter.GaussianBlur(0.4))
    save(im, name)


def make_ground_grass():
    S = 1024
    r = rng(30)
    base = np.zeros((S, S, 3), dtype=np.float32)
    base[..., 0] = 72
    base[..., 1] = 104
    base[..., 2] = 44
    # multi-scale noise
    for sigma, amp in [(2, 12), (10, 10), (40, 9)]:
        n = r.normal(0, amp, (S, S))
        n = np.asarray(Image.fromarray(np.uint8(np.clip(n + 128, 0, 255))).filter(ImageFilter.GaussianBlur(sigma)), dtype=np.float32) - 128
        base += n[..., None] * np.array([0.6, 1.0, 0.4])
    # blade-like streaks
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(26000):
        x = r.integers(0, S)
        y = r.integers(0, S)
        h = r.integers(2, 7)
        col = (r.integers(55, 120), r.integers(95, 160), r.integers(35, 70), r.integers(30, 95))
        d.line([(x, y), (x + r.integers(-2, 3), y - h)], fill=col, width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    save(im, "grass.png")
    # dry / worn grass variant for under trees
    im2 = im.copy()
    arr = np.asarray(im2).astype(np.float32)
    arr[..., 0] += 22
    arr[..., 1] += 4
    arr[..., 2] += 8
    save(Image.fromarray(np.uint8(np.clip(arr, 0, 255))).filter(ImageFilter.GaussianBlur(0.3)), "grass_dry.png")


def make_paving(name, base, line, tile_m=0.6, tile_px=64, seed=40, checker=False):
    S = 512
    r = rng(seed)
    arr = np.empty((S, S, 3), dtype=np.float32)
    arr[:] = base
    arr += r.normal(0, 4, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, S, tile_px):
        for x in range(0, S, tile_px):
            if checker:
                off = (x // tile_px + y // tile_px) % 2
                c = tuple(min(255, v + (12 if off else -6)) for v in base) + (35 if off else 20,)
                d.rectangle([x, y, x + tile_px, y + tile_px], fill=c)
            d.rectangle([x, y, x + tile_px, y + tile_px], outline=line + (90,), width=2)
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    save(im, name)


def make_asphalt():
    S = 512
    r = rng(50)
    base = np.zeros((S, S, 3), dtype=np.float32)
    base[:] = (74, 75, 78)
    base += r.normal(0, 10, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255)))
    # cracks and patches
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(20):
        x, y = r.integers(0, S), r.integers(0, S)
        pts = [(x, y)]
        for _ in range(r.integers(2, 7)):
            x += r.integers(-40, 40)
            y += r.integers(-40, 40)
            pts.append((x, y))
        d.line(pts, fill=(35, 35, 38, 90), width=1)
    save(im.filter(ImageFilter.GaussianBlur(0.4)), "asphalt.png")


def make_concrete(name="concrete.png", base=(150, 146, 138)):
    S = 512
    r = rng(60)
    arr = np.empty((S, S, 3), dtype=np.float32)
    arr[:] = base
    arr += r.normal(0, 5, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, S, 128):
        d.line([(x, 0), (x, S)], fill=(60, 58, 55, 55), width=2)
    for y in range(0, S, 128):
        d.line([(0, y), (S, y)], fill=(60, 58, 55, 45), width=2)
    save(im.filter(ImageFilter.GaussianBlur(0.4)), name)


def make_water():
    S = 512
    r = rng(70)
    yy, xx = np.mgrid[0:S, 0:S]
    arr = np.zeros((S, S, 3), dtype=np.float32)
    arr[..., 0] = 22 + 10 * np.sin((xx + yy * 0.3) / 28)
    arr[..., 1] = 52 + 12 * np.sin((xx * 0.6 - yy) / 34)
    arr[..., 2] = 64 + 18 * np.sin((xx + yy) / 24)
    arr += r.normal(0, 3, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    save(im.filter(ImageFilter.GaussianBlur(1.2)), "water.png")


def make_track_field():
    """400m 8-lane track + football field, top view. Image maps to 177m x 97m."""
    W, H = 2048, 1122
    SS = 2
    w, h = W * SS, H * SS
    im = Image.new("RGB", (w, h), (150, 78, 60))  # red-brown apron
    d = ImageDraw.Draw(im)

    def mx(m: float) -> float:
        return m / 177.0 * w

    def my(m: float) -> float:
        return m / 97.0 * h

    def rr(x0, y0, x1, y1, r, **kw):
        d.rounded_rectangle([mx(x0), my(y0), mx(x1), my(y1)], radius=(r / 177.0) * w, **kw)

    # texture noise on apron / track
    arr = np.asarray(im).astype(np.float32)
    r = rng(80)
    arr += r.normal(0, 6, arr.shape[:2])[..., None]
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im)

    # inner stadium (green infield) and lanes
    inner_r = 36.5
    lanes = 8
    lane_w = 1.22
    outer_r = inner_r + lanes * lane_w
    cx = 88.5
    # outer track shape
    rr(cx - (42.195 + outer_r), 48.5 - outer_r, cx + (42.195 + outer_r), 48.5 + outer_r, outer_r, fill=(158, 83, 63))
    # lanes as slightly alternating bands
    for k in range(lanes, -1, -1):
        r_k = inner_r + k * lane_w
        col = (164 + (k % 2) * 6, 86 + (k % 2) * 4, 66 + (k % 2) * 2)
        rr(cx - (42.195 + r_k), 48.5 - r_k, cx + (42.195 + r_k), 48.5 + r_k, r_k, fill=col)
    # lane lines
    for k in range(lanes + 1):
        r_k = inner_r + k * lane_w
        rr(cx - (42.195 + r_k), 48.5 - r_k, cx + (42.195 + r_k), 48.5 + r_k, r_k, outline=(242, 238, 230), width=max(2, int(0.07 / 177 * w)))
    # infield green stadium
    rr(cx - (42.195 + inner_r), 48.5 - inner_r, cx + (42.195 + inner_r), 48.5 + inner_r, inner_r, fill=(54, 112, 50))
    # mowing stripes (clipped manually by drawing horizontal bands only inside infield)
    stripe = 5.5
    y = 12.0
    while y < 85:
        if int((y - 12) / stripe) % 2 == 0:
            d.rectangle([mx(9.8), my(y), mx(167.2), my(min(y + stripe, 85))], fill=(62, 124, 55))
        y += stripe
    # re-draw infield outline to clean stripe edges
    rr(cx - (42.195 + inner_r), 48.5 - inner_r, cx + (42.195 + inner_r), 48.5 + inner_r, inner_r, outline=(200, 205, 190), width=max(2, int(0.12 / 177 * w)))
    # football pitch 105 x 68
    fx0, fx1 = 36.0, 141.0
    fy0, fy1 = 14.5, 82.5
    lw = max(3, int(0.12 / 177 * w))
    white = (236, 232, 220)
    d.rectangle([mx(fx0), my(fy0), mx(fx1), my(fy1)], outline=white, width=lw)
    # halfway line + center circle
    d.line([(mx(cx), my(fy0)), (mx(cx), my(fy1))], fill=white, width=lw)
    d.ellipse([mx(cx - 9.15), my(48.5 - 9.15), mx(cx + 9.15), my(48.5 + 9.15)], outline=white, width=lw)
    d.ellipse([mx(cx - 0.25), my(48.5 - 0.25), mx(cx + 0.25), my(48.5 + 0.25)], fill=white)
    # penalty and goal areas
    for side in (0, 1):
        if side == 0:
            px0, px1 = fx0, fx0 + 16.5
            gx0, gx1 = fx0, fx0 + 5.5
        else:
            px0, px1 = fx1 - 16.5, fx1
            gx0, gx1 = fx1 - 5.5, fx1
        d.rectangle([mx(px0), my(48.5 - 20.16), mx(px1), my(48.5 + 20.16)], outline=white, width=lw)
        d.rectangle([mx(gx0), my(48.5 - 9.16), mx(gx1), my(48.5 + 9.16)], outline=white, width=lw)
        # penalty arc (approx)
        pen_x = px1 if side == 0 else px0
        sign = 1 if side == 0 else -1
        d.arc([mx(pen_x - 9.15), my(48.5 - 9.15), mx(pen_x + 9.15), my(48.5 + 9.15)],
              start=-60 if side == 0 else 120, end=60 if side == 0 else 240, fill=white, width=lw)
        # goal
        ghx = fx0 if side == 0 else fx1
        d.rectangle([mx(ghx - 1.2), my(45.0), mx(ghx + 1.2), my(52.0)], outline=white, width=lw)

    out = im.resize((W, H), Image.LANCZOS)
    save(out, "track_field.png")
    # Asphalt-like key for alpha? not needed


def make_court(name, base, line=(238, 236, 228), seed=90):
    W, H = 1024, 548  # 28m x 15m
    im = Image.new("RGB", (W, H), base)
    r = rng(seed)
    arr = np.asarray(im).astype(np.float32) + r.normal(0, 5, (H, W, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im)
    m = 16  # margin px
    d.rectangle([m, m, W - m, H - m], outline=line, width=5)
    d.line([(W // 2, m), (W // 2, H - m)], fill=line, width=5)
    d.ellipse([W // 2 - 60, H // 2 - 60, W // 2 + 60, H // 2 + 60], outline=line, width=5)
    # keys and three point arcs roughly
    for side in (-1, 1):
        x0 = m if side == -1 else W - m - 190
        d.rectangle([x0, H // 2 - 75, x0 + 190, H // 2 + 75], outline=line, width=5)
        d.ellipse([x0 - 40 if side == -1 else x0 + 190 - 180, H // 2 - 115,
                   x0 + 220 if side == -1 else x0 + 230, H // 2 + 115], outline=line, width=5)
        # hoop
        hx = m + 42 if side == -1 else W - m - 42
        d.ellipse([hx - 9, H // 2 - 9, hx + 9, H // 2 + 9], fill=(220, 120, 50))
        d.line([(hx, H // 2), (hx + (60 if side == -1 else -60), H // 2)], fill=(210, 210, 210), width=4)
    save(im.filter(ImageFilter.GaussianBlur(0.4)), name)


def make_leaf_texture(name, seed=100, willow=False, palette=None):
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    r = random.Random(seed)
    palette = palette or [
        (54, 96, 42), (66, 112, 48), (78, 128, 55), (92, 142, 62),
        (46, 86, 40), (110, 150, 72), (132, 165, 78),
    ]
    # branches
    def branch(x0, y0, x1, y1, wdt):
        d.line([(x0, y0), (x1, y1)], fill=(52, 38, 28, 210), width=wdt)
    branch(256, 512, 256, 220, 16)
    for _ in range(8):
        x0 = r.randint(190, 320)
        y0 = r.randint(230, 420)
        x1 = x0 + r.randint(-170, 170)
        y1 = y0 - r.randint(50, 190)
        branch(x0, y0, x1, y1, r.randint(4, 9))
    if willow:
        # drooping strands of narrow leaves
        for _ in range(160):
            x = r.gauss(256, 90)
            y0 = r.randint(80, 250)
            length = r.randint(60, 230)
            curve = r.randint(-25, 25)
            pts = []
            for t in range(0, length, 8):
                pts.append((x + curve * (t / length) ** 1.7, y0 + t))
            col = r.choice(palette) + (r.randint(180, 250),)
            d.line(pts, fill=col, width=r.randint(2, 5))
            for yy in range(y0, y0 + length, 9):
                xx = x + curve * ((yy - y0) / length) ** 1.7
                d.ellipse([xx - 3, yy - 6, xx + 3, yy + 2], fill=r.choice(palette) + (255,))
        crown_top = 250
    else:
        crown_top = 230
    # leaf clusters: several blobs with gaps
    for blob in range(16):
        cx = 256 + r.gauss(0, 86)
        cy = 200 + r.gauss(0, 62)
        rad = r.randint(38, 86)
        for _ in range(160):
            a = r.random() * math.tau
            rr = rad * (r.random() ** 0.55)
            x = cx + math.cos(a) * rr
            y = cy + math.sin(a) * rr * 0.85
            size = r.randint(5, 13)
            col = r.choice(palette)
            shade = r.randint(-18, 18)
            col = tuple(max(0, min(255, c + shade)) for c in col) + (r.randint(190, 255),)
            d.ellipse([x - size, y - size * 0.6, x + size, y + size * 0.6], fill=col)
    # ensure fully transparent border so cards never show a frame
    px = im.load()
    for x in range(S):
        for y in (0, 1, 2, S - 3, S - 2, S - 1):
            px[x, y] = (0, 0, 0, 0)
    for y in range(S):
        for x in (0, 1, 2, S - 3, S - 2, S - 1):
            px[x, y] = (0, 0, 0, 0)
    save(im, name)


def make_hedge():
    S = 512
    r = random.Random(120)
    rn = rng(120)
    arr = np.zeros((S, S, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:S, 0:S]
    arr[..., 0] = 58 + 12 * np.sin(xx / 9.0)
    arr[..., 1] = 92 + 18 * np.sin(yy / 7.0)
    arr[..., 2] = 42 + 8 * np.sin((xx + yy) / 11.0)
    arr += rn.normal(0, 8, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(9000):
        x, y = r.randint(0, S), r.randint(0, S)
        col = (r.randint(40, 110), r.randint(80, 150), r.randint(30, 70), r.randint(50, 150))
        d.ellipse([x, y, x + r.randint(2, 6), y + r.randint(2, 5)], fill=col)
    save(im.filter(ImageFilter.GaussianBlur(0.5)), "hedge.png")


def make_bark():
    S = 256
    r = random.Random(130)
    rn = rng(130)
    arr = np.zeros((S, S, 3), dtype=np.float32)
    arr[:] = (82, 64, 48)
    arr += rn.normal(0, 9, (S, S, 1))
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, S, 6):
        off = r.randint(-6, 6)
        d.line([(x + off, 0), (x - off, S)], fill=(40, 30, 22, 90), width=r.randint(1, 3))
    save(im.filter(ImageFilter.GaussianBlur(0.4)), "bark.png")


def make_foliage_flat():
    S = 512
    r = random.Random(140)
    im = Image.new("RGB", (S, S), (58, 98, 45))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(16000):
        x, y = r.randint(0, S), r.randint(0, S)
        col = (r.randint(45, 115), r.randint(85, 150), r.randint(35, 72), r.randint(80, 230))
        d.ellipse([x, y, x + r.randint(3, 9), y + r.randint(2, 6)], fill=col)
    save(im.filter(ImageFilter.GaussianBlur(0.4)), "foliage.png")


def make_sign(name, text, *, width=2048, height=256, fg=(250, 248, 240),
              bg=None, font_size=170, serif=True, stroke=0, letter_spacing=0,
              border=None, transparent=True):
    if bg is None and transparent:
        im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    else:
        im = Image.new("RGBA", (width, height), (bg or (0, 0, 0, 0)))
    d = ImageDraw.Draw(im)
    f = font(font_size, serif=serif)
    # measure
    bbox = d.textbbox((0, 0), text, font=f, spacing=letter_spacing)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (width - tw) // 2 - bbox[0]
    y = (height - th) // 2 - bbox[1]
    if stroke:
        d.text((x, y), text, font=f, fill=fg + (255,), stroke_width=stroke, stroke_fill=(20, 20, 20, 220))
    else:
        d.text((x, y), text, font=f, fill=fg + (255,))
    if border:
        d.rectangle([0, 0, width - 1, height - 1], outline=border, width=6)
    save(im, name)


def make_flag():
    W, H = 600, 400
    im = Image.new("RGB", (W, H), (205, 30, 40))
    d = ImageDraw.Draw(im)
    # five yellow stars (national flag layout, simplified)
    def star(cx, cy, R, r_in, color=(255, 215, 0)):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = R if i % 2 == 0 else r_in
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=color)
    star(90, 90, 55, 22)
    for ang, rr in [(0.6, 95), (1.35, 160), (2.0, 150), (2.65, 95)]:
        star(170 + rr * math.cos(ang), 110 + rr * math.sin(ang), 16, 7)
    save(im, "flag.png")


def main():
    # facades: wall, band, glass top, glass bottom, accent
    make_facade("facade_red_white.png", (205, 86, 54), (242, 236, 224),
                (56, 84, 108), (20, 30, 44), accent=(196, 78, 48), seed=11)
    make_facade("facade_red_white_b.png", (198, 82, 52), (240, 234, 222),
                (54, 80, 104), (18, 28, 42), accent=(190, 75, 46), seed=12)
    make_facade("facade_cream.png", (226, 215, 192), (246, 240, 227),
                (60, 84, 104), (21, 31, 44), accent=(210, 197, 172), seed=13)
    make_facade("facade_dorm.png", (234, 228, 214), (248, 245, 236),
                (56, 80, 102), (19, 29, 42), accent=(214, 102, 66), seed=14)
    make_facade("facade_concrete.png", (154, 148, 136), (196, 192, 182),
                (48, 68, 86), (16, 25, 36), accent=(140, 134, 122), seed=15,
                window=(52, 38, 460, 368))
    make_facade("facade_glass.png", (48, 52, 54), (150, 158, 158),
                (78, 132, 138), (24, 70, 82), seed=16, curtain=True)
    make_facade("facade_white_pink.png", (234, 231, 222), (214, 120, 110),
                (52, 78, 100), (18, 28, 42), accent=(216, 128, 116), seed=17,
                frame_color=(246, 243, 236))
    make_facade("facade_pink.png", (214, 126, 112), (244, 239, 229),
                (48, 76, 98), (16, 26, 40), accent=(208, 116, 102), seed=18,
                frame_color=(242, 235, 224))

    make_roof("roof_dark.png", (58, 59, 61), seam=(35, 36, 38), seed=21)
    make_roof("roof_gray.png", (128, 130, 132), seam=(92, 94, 96), seed=22)
    make_roof("roof_red.png", (142, 62, 42), tile=True, seed=23)
    make_roof("roof_blue_solar.png", (22, 38, 68), seam=(150, 160, 170), solar=True, seed=24)
    make_roof("roof_blue.png", (52, 92, 140), seam=(32, 56, 90), seed=25)

    make_ground_grass()
    make_paving("paving.png", (176, 170, 158), (120, 114, 104), tile_px=64, seed=41)
    make_paving("paving_warm.png", (196, 168, 144), (132, 108, 90), tile_px=64, seed=42, checker=True)
    make_paving("paving_gray.png", (158, 158, 154), (112, 112, 108), tile_px=48, seed=43)
    make_asphalt()
    make_concrete("concrete.png")
    make_concrete("concrete_wall.png", (168, 162, 150))
    make_water()
    make_track_field()
    make_court("court_blue.png", (66, 105, 118), seed=91)
    make_court("court_green.png", (58, 108, 72), seed=92)
    make_leaf_texture("leaf_broad.png", seed=101, palette=[
        (52, 94, 42), (64, 110, 48), (76, 124, 54), (90, 138, 62),
        (44, 84, 38), (104, 144, 70), (118, 156, 76)])
    make_leaf_texture("leaf_light.png", seed=102, palette=[
        (80, 120, 52), (94, 136, 60), (108, 150, 68), (124, 164, 78),
        (72, 110, 48), (140, 174, 86)])
    make_leaf_texture("leaf_willow.png", seed=103, willow=True, palette=[
        (92, 130, 58), (104, 142, 66), (116, 154, 72), (126, 164, 80)])
    make_hedge()
    make_bark()
    make_foliage_flat()

    # signs
    make_sign("sign_gate.png", "山东省武城县第二中学", width=2048, height=256,
              fg=(204, 170, 92), bg=None, font_size=164, serif=True, stroke=2)
    make_sign("sign_motto.png", "对学生一生奠基    为民族未来负责", width=2048, height=192,
              fg=(250, 244, 232), font_size=128, serif=True)
    make_sign("sign_gym.png", "体育馆", width=1024, height=256,
              fg=(228, 190, 92), font_size=180, serif=True, stroke=2)
    make_sign("sign_arts.png", "艺体中心", width=1024, height=256,
              fg=(228, 190, 92), font_size=180, serif=True, stroke=2)
    make_sign("sign_office.png", "办公楼", width=1024, height=256,
              fg=(250, 244, 232), font_size=170, serif=True, stroke=2)
    make_flag()


if __name__ == "__main__":
    main()
