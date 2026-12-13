#!/usr/bin/env python3
"""Confronto visivo fotografia originale / render blockout."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def font(size):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def panel(path, label, size=(540, 960)):
    img = Image.open(path).convert("RGB")
    img.thumbnail((size[0] * 2, size[1] * 2))
    canvas = Image.new("RGB", size, (16, 24, 30))
    img = img.resize((size[0], int(img.height * size[0] / img.width)))
    if img.height > size[1]:
        img = img.resize((int(img.width * size[1] / img.height), size[1]))
    canvas.paste(img, ((size[0] - img.width) // 2, (size[1] - img.height) // 2))
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle([14, 14, 14 + d.textlength(label, font=font(26)) + 28, 62],
                        radius=12, fill=(8, 15, 22, 215))
    d.text((28, 24), label, font=font(26), fill=(255, 255, 255))
    return canvas


sheet = Image.new("RGB", (1080, 1920), (10, 16, 22))
sheet.paste(panel(ROOT / "reference/fotografia_riferimento.jpg", "Fotografia originale — Nure"), (0, 0))
sheet.paste(panel(ROOT / "renders/render_giorno_v31.png", "Blockout v3.1 — giorno"), (540, 0))
sheet.paste(panel(ROOT / "renders/render_tramonto_v31.png", "Blockout v3.1 — tramonto"), (0, 960))
sheet.paste(panel(ROOT / "renders/render_notte_v31.png", "Blockout v3.1 — notte"), (540, 960))
out = ROOT / "renders/confronto_foto_render_v31.png"
sheet.save(out)
print("generato", out)
