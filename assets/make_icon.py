#!/usr/bin/env python3
"""Generate assets/icon.ico (dev helper, needs Pillow).

Run from the project root:  python assets/make_icon.py
"""
from __future__ import annotations

import os

from PIL import Image, ImageDraw

BG = (11, 13, 16, 255)        # asphalt
CARD = (20, 24, 29, 255)
ORANGE = (255, 106, 19, 255)  # The Run orange
WHITE = (238, 242, 246, 255)

SIZE = 256


def build() -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # rounded card
    draw.rounded_rectangle([6, 6, SIZE - 6, SIZE - 6], radius=48, fill=CARD, outline=BG, width=6)

    # three speed slashes
    widths = (22, 14, 8)
    offsets = (0, 46, 84)
    for w, off in zip(widths, offsets):
        draw.polygon(
            [
                (52 + off, 206),
                (118 + off, 50),
                (118 + off + w, 50),
                (52 + off + w, 206),
            ],
            fill=ORANGE,
        )

    # underline
    draw.rounded_rectangle([52, 222, 204, 232], radius=5, fill=WHITE)
    return img


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    img = build()
    out = os.path.join(here, "icon.ico")
    img.save(out, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    png = os.path.join(here, "icon.png")
    img.save(png)
    print("written:", out)
    print("written:", png)


if __name__ == "__main__":
    main()
