#!/usr/bin/env python3
"""Texture procedurali del blockout Nure (nessun asset definitivo).
Genera ghiaia, fogliame alpha e ciuffi d'erba alpha in assets/textures/."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(20261213)


def gravel():
    img = Image.new("RGB", (512, 512), (139, 133, 120))
    d = ImageDraw.Draw(img)
    tones = [(154,148,132),(125,122,110),(168,162,148),(111,114,104),
             (179,170,151),(95,102,95),(192,184,164),(134,128,112)]
    for _ in range(6500):
        x, y = rng.uniform(0, 512), rng.uniform(0, 512)
        rx, ry = rng.uniform(2, 9), rng.uniform(1.4, 6)
        d.ellipse([x-rx, y-ry, x+rx, y+ry], fill=rng.choice(tones))
        d.ellipse([x-rx*.45, y-ry*.55, x+rx*.1, y-ry*.05], fill=(178,172,158))
    img.save(OUT / "gravel_albedo.png")


def foliage():
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tones = [(77,99,52),(93,117,57),(113,140,66),(135,153,75),
             (62,85,44),(154,166,83),(107,127,58),(84,104,47)]
    for _ in range(2600):
        a = rng.uniform(0, math.tau)
        r = (rng.random() ** 0.55) * 116
        x, y = 128 + math.cos(a) * r, 128 + math.sin(a) * r * 1.1
        s = rng.uniform(2.5, 8)
        c = rng.choice(tones) + (rng.randint(205, 255),)
        d.ellipse([x-s, y-s*.62, x+s, y+s*.62], fill=c)
    img.save(OUT / "foliage_alpha.png")


def grass():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tones = [(93,117,57),(113,140,66),(135,153,75),(77,99,52)]
    for _ in range(150):
        x = rng.uniform(14, 114)
        bend = rng.uniform(-21, 21)
        top = rng.uniform(8, 62)
        d.line([x, 128, x + bend * .3, 72, x + bend, top],
               fill=rng.choice(tones) + (255,), width=rng.randint(2, 3))
    img.save(OUT / "grass_alpha.png")


if __name__ == "__main__":
    gravel(); foliage(); grass()
    print("texture generate in", OUT)
