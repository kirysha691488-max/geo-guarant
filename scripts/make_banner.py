"""Generate the bot banner locally (Pillow).

Usage:
    py scripts/make_banner.py "Geo Guarant" "Telegram P2P Guarantee" assets/banner.png
"""

from __future__ import annotations

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 960
TOP = (19, 22, 31)
BOTTOM = (8, 9, 14)


def load_font(names: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in names:
        path = os.path.join(r"C:\Windows\Fonts", name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def shield_points(cx: float, cy: float, width: float, height: float) -> list[tuple[float, float]]:
    """Shield outline: rounded top, tapered bottom point."""
    left, right = cx - width / 2, cx + width / 2
    top, bottom = cy - height / 2, cy + height / 2
    shoulder = top + height * 0.52
    radius = width * 0.16

    points: list[tuple[float, float]] = []

    # Top-left corner
    for step in range(10):
        angle = math.pi + (math.pi / 2) * (step / 9)
        points.append((left + radius + radius * math.cos(angle), top + radius + radius * math.sin(angle)))
    # Top-right corner
    for step in range(10):
        angle = -math.pi / 2 + (math.pi / 2) * (step / 9)
        points.append((right - radius + radius * math.cos(angle), top + radius + radius * math.sin(angle)))
    # Right side down to shoulder
    for step in range(1, 6):
        t = step / 5
        points.append((right, top + radius + (shoulder - top - radius) * t))
    # Curve to the bottom point (right half)
    for step in range(1, 14):
        t = step / 13
        x = right + (cx - right) * t
        y = shoulder + (bottom - shoulder) * (t ** 0.75)
        points.append((x, y))
    # Left half mirrored back up
    for step in range(13, 0, -1):
        t = step / 13
        x = left + (cx - left) * t
        y = shoulder + (bottom - shoulder) * (t ** 0.75)
        points.append((x, y))
    for step in range(0, 6):
        t = step / 5
        points.append((left, shoulder - (shoulder - top - radius) * t))
    return points


def draw_shield(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    width: float,
    height: float,
    fill=None,
    outline=None,
    outline_width: int = 1,
) -> None:
    draw.polygon(shield_points(cx, cy, width, height), fill=fill, outline=outline, width=outline_width)


def draw_check(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    color,
    width: int,
) -> None:
    points = [
        (cx - size * 0.42, cy + size * 0.02),
        (cx - size * 0.12, cy + size * 0.30),
        (cx + size * 0.46, cy - size * 0.32),
    ]
    draw.line(points, fill=color, width=width, joint="curve")
    # Round the ends so strokes look clean
    for x, y in (points[0], points[-1]):
        draw.ellipse(
            [x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=color
        )


def main() -> None:
    title = sys.argv[1] if len(sys.argv) > 1 else "Geo Guarant"
    tagline = sys.argv[2] if len(sys.argv) > 2 else "Telegram P2P Guarantee"
    output = sys.argv[3] if len(sys.argv) > 3 else "assets/banner.png"

    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    base = Image.new("RGB", (W, H), TOP)
    draw = ImageDraw.Draw(base)
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=color)

    random.seed(7)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    points = [(random.randint(-50, W + 50), random.randint(-50, H + 50)) for _ in range(46)]
    for i, p in enumerate(points):
        for q in points[i + 1 :]:
            dist = math.dist(p, q)
            if dist < 260:
                od.line([p, q], fill=(150, 170, 210, int(26 * (1 - dist / 260))), width=1)
    for p in points:
        od.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=(170, 190, 230, 40))
    base = Image.alpha_composite(base.convert("RGBA"), overlay)

    # Faint shield motifs in the corners instead of snowflakes
    decor = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(decor)
    draw_shield(dd, 150, 810, 150, 180, outline=(140, 165, 210, 30), outline_width=4)
    draw_shield(dd, 1115, 175, 110, 132, outline=(140, 165, 210, 26), outline_width=3)
    draw_shield(dd, 1170, 815, 200, 240, outline=(140, 165, 210, 18), outline_width=6)
    draw_shield(dd, 120, 165, 80, 96, outline=(140, 165, 210, 18), outline_width=3)
    base = Image.alpha_composite(base, decor)
    draw = ImageDraw.Draw(base)

    badge = 210
    cx, cy = W // 2, 250
    left, top = cx - badge // 2, cy - badge // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        [left - 6, top + 4, left + badge + 6, top + badge + 10],
        radius=52,
        fill=(0, 0, 0, 110),
    )
    base = Image.alpha_composite(base, shadow.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(base)

    draw.rounded_rectangle(
        [left, top, left + badge, top + badge],
        radius=48,
        fill=(30, 34, 48),
        outline=(52, 58, 78),
        width=2,
    )

    draw_shield(draw, cx, cy + 4, 100, 122, fill=(247, 248, 252))
    draw_check(draw, cx, cy + 2, 58, (30, 34, 48), 10)

    sub_font = load_font(["segoeui.ttf", "arial.ttf"], 48)
    small_font = load_font(["segoeui.ttf", "arial.ttf"], 30)

    def centered(text: str, font, y: int, fill) -> None:
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        draw.text(((W - w) / 2, y - bbox[1]), text, font=font, fill=fill)

    title_font = load_font(
        ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"],
        132 if len(title) <= 12 else 96,
    )
    centered(title, title_font, 470, (247, 248, 252))
    centered(tagline, sub_font, 640, (188, 195, 210))

    draw.line([(W // 2 - 120, 735), (W // 2 + 120, 735)], fill=(70, 78, 100), width=2)
    centered("SECURE  ·  FAST  ·  TRUSTED", small_font, 780, (120, 130, 155))

    base.convert("RGB").save(output, "PNG")
    print(f"saved {output}")


if __name__ == "__main__":
    main()
