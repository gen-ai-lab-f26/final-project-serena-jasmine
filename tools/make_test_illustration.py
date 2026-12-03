"""Make the SYNTHETIC test image for evaluation scenario S03.

    .venv\\Scripts\\python tools\\make_test_illustration.py

Draws a flat, geometric imagined landscape with code (team-owned, no outside
source) and saves it to tests/fixtures/eval_art/synthetic-digital-illustration.png.
It stands in for a digital illustrator's work in a technical test only. It is
labelled synthetic in credits.json and is never shown on the website.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "eval_art" / "synthetic-digital-illustration.png"
W, H = 1200, 800


def main():
    rng = random.Random(7)  # fixed seed: the same image every time
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)

    # Banded sunset sky
    sky = [(255, 214, 165), (252, 176, 140), (234, 128, 132), (160, 96, 150), (82, 72, 140)]
    band = H * 0.62 / len(sky)
    for i, colour in enumerate(reversed(sky)):
        d.rectangle([0, i * band, W, (i + 1) * band + 1], fill=colour)
    d.ellipse([760, 250, 940, 430], fill=(255, 236, 180))

    # Layered flat mountain ranges, back to front
    ranges = [((120, 90, 150), 430), ((88, 70, 128), 480), ((52, 60, 104), 540), ((32, 46, 78), 610)]
    for colour, base in ranges:
        points, x = [(0, H)], 0
        while x <= W:
            points.append((x, base - rng.randint(20, 140)))
            x += rng.randint(90, 180)
        points += [(W, base - 60), (W, H)]
        d.polygon(points, fill=colour)

    # A lake and a row of triangular trees
    d.rectangle([0, 680, W, H], fill=(46, 96, 120))
    for i in range(0, W, 40):
        d.line([(i, 700 + (i % 80) // 4), (i + 24, 700 + (i % 80) // 4)], fill=(120, 170, 190), width=3)
    for x in range(30, W, 70):
        h = rng.randint(70, 130)
        d.polygon([(x, 680), (x + 26, 680 - h), (x + 52, 680)], fill=(24, 70, 60))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
