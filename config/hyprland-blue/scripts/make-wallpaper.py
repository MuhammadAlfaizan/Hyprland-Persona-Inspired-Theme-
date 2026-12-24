#!/usr/bin/env python3

import argparse
import datetime
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

RED = (10, 77, 179)       # #0a4db3
RED_DARK = (255, 255, 255)
SLATE = (255, 214, 10)       # #04245e
SLATE_DARK = (230, 184, 0)
OFFWHITE = (234, 246, 255)  # #eaf6ff
BLACK = (24, 27, 34)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/firacode/FiraCode-Bold.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_base(width=1920, height=1080):
    img = Image.new("RGB", (width, height), SLATE)
    draw = ImageDraw.Draw(img, "RGBA")
    sx, sy = width / 1920, height / 1080

    def P(points):
        return [(x * sx, y * sy) for x, y in points]

    for y in range(height):
        t = y / height
        color = tuple(int(SLATE[i] + (SLATE_DARK[i] - SLATE[i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)

    draw.polygon(P([(0, 0), (900, 0), (660, 1080), (0, 1080)]), fill=RED_DARK)
    draw.polygon(P([(0, 0), (860, 0), (620, 1080), (0, 1080)]), fill=RED)

    for row, y in enumerate(range(30, 1080, 46)):
        edge = 860 - (240 * y / 1080)
        for x in range(30 + (23 if row % 2 else 0), int(edge) - 20, 46):
            r = 5 * sx
            draw.ellipse([x * sx - r, y * sy - r, x * sx + r, y * sy + r],
                         fill=(255, 255, 255, 110))

    draw.line(P([(860, 0), (620, 1080)]), fill=OFFWHITE + (200,), width=max(2, int(3 * sx)))
    draw.line(P([(892, 0), (652, 1080)]), fill=RED + (160,), width=max(1, int(2 * sx)))

    draw.polygon(P([(0, 1080), (430, 1080), (300, 880), (0, 960)]), fill=BLACK)
    draw.polygon(P([(0, 1080), (300, 1080), (210, 940), (0, 1010)]), fill=OFFWHITE)
    draw.polygon(P([(0, 1080), (190, 1080), (130, 990), (0, 1040)]), fill=RED_DARK)

    mask = Image.new("RGBA", (820, 360), (0, 0, 0, 0))
    md = ImageDraw.Draw(mask)
    md.polygon([(46, 146), (270, 56), (570, 56), (796, 146),
                (700, 286), (520, 336), (320, 336), (140, 286)], fill=BLACK + (160,))
    md.polygon([(30, 130), (255, 40), (555, 40), (780, 130),
                (685, 270), (505, 320), (305, 320), (125, 270)], fill=OFFWHITE + (255,))
    md.polygon([(120, 165), (320, 132), (345, 182), (185, 215)], fill=BLACK + (255,))
    md.polygon([(690, 165), (490, 132), (465, 182), (625, 215)], fill=BLACK + (255,))
    md.polygon([(255, 40), (555, 40), (590, 72), (220, 72)], fill=RED + (255,))
    mask = mask.rotate(7, expand=True, resample=Image.BICUBIC)
    mask = mask.resize((int(mask.width * sx), int(mask.height * sy)), Image.LANCZOS)
    img.paste(mask, (int(60 * sx), int(300 * sy)), mask)

    rng = random.Random(5)
    for _ in range(26):
        x, y = rng.uniform(1050, 1860), rng.uniform(70, 760)
        r = rng.uniform(3, 8)
        draw.polygon(P([(x, y - r * 2), (x + r * 0.6, y - r * 0.6), (x + r * 2, y),
                        (x + r * 0.6, y + r * 0.6), (x, y + r * 2),
                        (x - r * 0.6, y + r * 0.6), (x - r * 2, y),
                        (x - r * 0.6, y - r * 0.6)]), fill=(4, 36, 94, 170))
    for _ in range(10):
        x, y = rng.uniform(1100, 1820), rng.uniform(90, 700)
        s = rng.uniform(8, 18)
        draw.rectangle([x * sx, y * sy, (x + s) * sx, (y + s) * sy], fill=(25, 184, 230, 190))

    return img


def mixed_case(text):
    return "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(text))


def draw_tiles(img, text, right_x, top_y, scale, seed):
    """Draw one row of ransom-note tiles, right-aligned at right_x."""
    rng = random.Random(seed)
    tile_w, tile_h, gap = int(56 * scale), int(66 * scale), int(7 * scale)
    font = load_font(int(40 * scale))
    total = len(text) * (tile_w + gap) - gap
    x = right_x - total
    for i, ch in enumerate(text):
        if ch == " ":
            x += tile_w + gap
            continue
        red_tile = (i % 4 == 2)
        tile = Image.new("RGBA", (tile_w + 16, tile_h + 16), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rectangle([10, 12, tile_w + 8, tile_h + 10], fill=(0, 0, 0, 90))  # shadow
        td.rectangle([6, 6, tile_w + 4, tile_h + 4],
                     fill=RED + (255,) if red_tile else OFFWHITE + (255,))
        color = OFFWHITE if red_tile else BLACK
        bbox = td.textbbox((0, 0), ch, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        td.text(((tile_w + 10 - tw) / 2 - bbox[0], (tile_h + 10 - th) / 2 - bbox[1]),
                ch, font=font, fill=color + (255,))
        tile = tile.rotate(rng.uniform(-8, 8), expand=True, resample=Image.BICUBIC)
        img.paste(tile, (int(x - 8), int(top_y + rng.uniform(-4, 4) * scale - 8)), tile)
        x += tile_w + gap
    return tile_h


def main():
    home = os.path.expanduser("~")
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=f"{home}/.config/hyprland-blue/wallpaper/base.png")
    parser.add_argument("--out", default=f"{home}/.cache/hyprland-blue/wallpaper.png")
    parser.add_argument("--base-only", action="store_true",
                        help="only create base.png, without date tiles")
    args = parser.parse_args()

    if not os.path.exists(args.base):
        os.makedirs(os.path.dirname(args.base), exist_ok=True)
        make_base().save(args.base)
        print(f"Base wallpaper created: {args.base}")
    if args.base_only:
        return

    img = Image.open(args.base).convert("RGB")
    scale = img.width / 1920
    today = datetime.date.today()
    weekday = mixed_case(today.strftime("%A"))
    date_line = mixed_case(today.strftime("%d %b"))

    right_x = img.width - int(80 * scale)
    bottom = img.height - int(120 * scale)  # above the dock
    row_h = int(66 * scale)
    draw_tiles(img, date_line, right_x, bottom - row_h, scale, seed=today.toordinal() + 1)
    draw_tiles(img, weekday, right_x, bottom - row_h * 2 - int(16 * scale),
               scale, seed=today.toordinal())

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    img.save(args.out)
    print(f"Wallpaper with date created: {args.out}")


if __name__ == "__main__":
    main()
