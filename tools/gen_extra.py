#!/usr/bin/env python3
"""Extra textures: fence, split motto signs, equirectangular daytime sky."""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

def save(im, name):
    im.save(OUT / name)
    print("wrote", name, im.size)

# --- fence (tile ~2.4m x 1.5m) ---
def make_fence():
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    color = (28, 34, 38, 255)
    for x in range(8, S, 24):
        d.rectangle([x, 20, x + 5, S], fill=color)
        # spear tip
        d.polygon([(x - 3, 20), (x + 8, 20), (x + 2, 8)], fill=color)
    d.rectangle([0, 60, S, 68], fill=color)
    d.rectangle([0, 150, S, 158], fill=color)
    d.rectangle([0, 226, S, 240], fill=color)
    save(im, "fence.png")

# --- split motto signs ---
def make_text(name, text, w=1024, h=160, fg=(250, 244, 232), size=120):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SERIF, size, index=2)  # SC face
    bb = d.textbbox((0, 0), text, font=f)
    x = (w - (bb[2] - bb[0])) // 2 - bb[0]
    y = (h - (bb[3] - bb[1])) // 2 - bb[1]
    d.text((x, y), text, font=f, fill=fg + (255,))
    save(im, name)

def make_vertical(name, text, w=256, h=1024, fg=(206, 170, 92), size=178):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SERIF, size, index=2)
    n = len(text)
    step = h / max(n, 1)
    for i, ch in enumerate(text):
        bb = d.textbbox((0, 0), ch, font=f)
        x = (w - (bb[2] - bb[0])) // 2 - bb[0]
        cy = step * (i + 0.5)
        y = cy - (bb[3] - bb[1]) / 2 - bb[1]
        d.text((x + 2, y + 3), ch, font=f, fill=(30, 24, 14, 200))
        d.text((x, y), ch, font=f, fill=fg + (255,))
    save(im, name)

# --- equirectangular sky (2048x1024) ---
def make_sky():
    W, H = 2048, 1024
    rng = np.random.default_rng(2026)
    # base vertical gradient
    arr = np.zeros((H, W, 3), dtype=np.float32)
    horizon = H // 2
    for y in range(H):
        if y < horizon:
            t = y / horizon  # 0 top .. 1 horizon
            top = np.array([26, 76, 160], dtype=np.float32)
            mid = np.array([74, 136, 206], dtype=np.float32)
            hor = np.array([196, 220, 240], dtype=np.float32)
            # stay deep blue until close to the horizon
            if t < 0.72:
                k = t / 0.72
                col = top * (1 - k) + mid * k
            else:
                k = (t - 0.72) / 0.28
                col = mid * (1 - k) + hor * k
        else:
            t = (y - horizon) / horizon
            a = np.array([150, 156, 146], dtype=np.float32)
            b = np.array([86, 100, 78], dtype=np.float32)
            col = a * (1 - t) + b * t
        arr[y, :, :] = col
    # clouds in the upper half using tileable-ish fractal noise in x
    def smooth_noise(w, h, seed, scale):
        r = np.random.default_rng(seed)
        small = r.normal(0, 1, (max(2, h // scale), max(2, w // scale))).astype(np.float32)
        im = Image.fromarray(np.uint8(np.clip(small * 40 + 128, 0, 255))).resize((w, h), Image.BICUBIC)
        return (np.asarray(im, dtype=np.float32) - 128) / 40.0
    n = np.zeros((H, W), dtype=np.float32)
    for k, (sc, amp) in enumerate([(128, 1.0), (64, 0.55), (32, 0.28), (16, 0.14)]):
        n += smooth_noise(W, H, 100 + k, sc) * amp
    # widen horizontally: wrap around via roll blends to keep seam soft
    n = np.roll(n, 300, axis=1)
    yy = np.linspace(0, 1, H)[:, None]
    mask = np.clip((n - 0.32) * 2.2, 0, 1) * np.clip(1.15 - yy * 2.1, 0, 1) * (yy < 0.5)
    mask = np.asarray(Image.fromarray(np.uint8(np.clip(mask * 255, 0, 255))).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
    clouds = np.array([250, 250, 250], dtype=np.float32)
    arr = arr * (1 - mask[..., None] * 0.9) + clouds * (mask[..., None] * 0.9)
    # soft sun glow near upper-left-ish; actual sun direction comes from light
    yy2, xx2 = np.mgrid[0:H, 0:W]
    cx, cy = W * 0.22, H * 0.28
    d = np.sqrt(((xx2 - cx) ** 2 + (yy2 - cy) ** 2))
    glow = np.exp(-(d / 150.0) ** 2) * 0.45
    arr = arr + glow[..., None] * np.array([255, 235, 190])
    # horizon haze
    band = np.exp(-((yy2 - horizon) / 40.0) ** 2) * 0.25
    arr = arr * (1 - band[..., None]) + np.array([225, 228, 222]) * band[..., None]
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    im.save(OUT / "sky_day.jpg", quality=92)
    print("wrote sky_day.jpg", im.size)

if __name__ == "__main__":
    make_fence()
    make_text("sign_motto_left.png", "对学生一生奠基", w=1024, h=160, size=120)
    make_text("sign_motto_right.png", "为民族未来负责", w=1024, h=160, size=120)
    make_vertical("sign_zonghe.png", "综合楼")
    make_vertical("sign_jiaoxue.png", "教学楼")
    make_vertical("sign_tiyu.png", "体育馆")
    make_sky()
