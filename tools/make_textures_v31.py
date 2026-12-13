#!/usr/bin/env python3
"""Texture v3.1: ghiaia tileable (D-07), fogliame fine (D-05),
normale acqua procedurale (D-07)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(20261214)


def wrapped_ellipse(d, x, y, rx, ry, fill, size=512):
    for ox in (-size, 0, size):
        for oy in (-size, 0, size):
            d.ellipse([x + ox - rx, y + oy - ry, x + ox + rx, y + oy + ry], fill=fill)


def gravel():
    img = Image.new("RGB", (512, 512), (139, 133, 120))
    d = ImageDraw.Draw(img)
    tones = [(154, 148, 132), (125, 122, 110), (168, 162, 148), (111, 114, 104),
             (179, 170, 151), (95, 102, 95), (192, 184, 164), (134, 128, 112)]
    for _ in range(90):
        x, y = rng.uniform(0, 512), rng.uniform(0, 512)
        r = rng.uniform(28, 95)
        tone = rng.choice([(146, 140, 124), (118, 120, 110), (160, 152, 134),
                           (104, 110, 102), (172, 164, 146)])
        wrapped_ellipse(d, x, y, r, r * .6, tone)
    for _ in range(9000):
        x, y = rng.uniform(0, 512), rng.uniform(0, 512)
        rx, ry = rng.uniform(1.6, 7), rng.uniform(1.1, 4.6)
        wrapped_ellipse(d, x, y, rx, ry, rng.choice(tones))
        wrapped_ellipse(d, x - rx * .2, y - ry * .3, rx * .3, ry * .28, (178, 172, 158))
    img.save(OUT / "gravel_albedo_v31.png")


def foliage():
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tones = [(77, 99, 52), (93, 117, 57), (113, 140, 66), (135, 153, 75),
             (62, 85, 44), (154, 166, 83), (107, 127, 58), (84, 104, 47),
             (70, 92, 50), (124, 146, 70)]
    lobes = [(128, 118, 86), (84, 150, 58), (172, 148, 62),
             (112, 76, 52), (158, 84, 48), (128, 176, 66)]
    for _ in range(9000):
        cx, cy, lr = rng.choice(lobes)
        a = rng.uniform(0, math.tau)
        r = (rng.random() ** 0.6) * lr
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.08
        length = rng.uniform(2.2, 5.2)
        width = length * rng.uniform(0.28, 0.45)
        ang = rng.uniform(0, math.tau)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        pts = [(x + dx * length, y + dy * length),
               (x + px * width, y + py * width),
               (x - dx * length, y - dy * length),
               (x - px * width, y - py * width)]
        shade = 0.75 + 0.45 * max(0.0, 1 - r / lr)
        base = rng.choice(tones)
        c = tuple(min(255, int(v * shade)) for v in base) + (rng.randint(215, 255),)
        d.polygon(pts, fill=c)
    img.save(OUT / "foliage_alpha_v31.png")


def grass():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tones = [(93, 117, 57), (113, 140, 66), (135, 153, 75), (77, 99, 52)]
    for _ in range(170):
        x = rng.uniform(14, 114)
        bend = rng.uniform(-21, 21)
        top = rng.uniform(8, 62)
        d.line([x, 128, x + bend * .3, 72, x + bend, top],
               fill=rng.choice(tones) + (255,), width=rng.randint(2, 3))
    img.save(OUT / "grass_alpha_v31.png")


def water_normal():
    size = 256
    img = Image.new("RGB", (size, size))
    px = img.load()
    waves = [(3, 1, 0.9), (5, -2, 0.6), (8, 3, 0.4), (13, -5, 0.25), (21, 8, 0.15)]
    for y in range(size):
        for x in range(size):
            u, v = x / size * math.tau, y / size * math.tau
            dx = sum(a * kx * math.cos(kx * u + ky * v) for kx, ky, a in waves)
            dy = sum(a * ky * math.cos(kx * u + ky * v) for kx, ky, a in waves)
            nx, ny, nz = -dx * 0.12, -dy * 0.12, 1.0
            n = math.sqrt(nx * nx + ny * ny + nz * nz)
            px[x, y] = tuple(int((c / n * 0.5 + 0.5) * 255) for c in (nx, ny, nz))
    img.save(OUT / "water_normal_v31.png")


if __name__ == "__main__":
    gravel(); foliage(); grass(); water_normal()
    print("texture v3.1 generate in", OUT)
