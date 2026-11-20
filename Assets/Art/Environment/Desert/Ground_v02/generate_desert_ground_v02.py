"""Generate a seamlessly repeating, hand-colored desert ground albedo.

One UV repeat covers 10 metres on the existing 200 m Relief_Ground mesh.
All waves are periodic. Small pebbles and dry tufts are drawn with wrap copies
so the image can repeat in both directions without edge seams.
"""
from pathlib import Path
import math
import random
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
N = 1024
rng = random.Random(20261111)
y, x = np.mgrid[0:N, 0:N].astype(np.float32)
u, v = x / N, y / N
tau = 2 * np.pi

# Large warm/cool sand patches and curved wind ripples. Integer spatial
# frequencies keep the values and derivatives continuous across tile edges.
macro = (0.52 * np.sin(tau * (u + v))
         + 0.35 * np.sin(tau * (2 * u - v) + .6)
         + 0.20 * np.cos(tau * (3 * u + 2 * v) - .7))
phase = tau * (25 * v + 1.1 * np.sin(tau * u) + .42 * np.sin(2 * tau * u))
ripples = np.sin(phase) * (.55 + .45 * np.sin(tau * (u - v)) ** 2)
secondary = np.sin(tau * (43 * v + 2 * u)) * .5
grain = np.random.default_rng(311).normal(0, 1, (N, N)).astype(np.float32)

base = np.array([232, 190, 121], np.float32)
variation = macro * 10.5 + ripples * 4.7 + secondary * 2.0 + grain * 1.55
colors = np.stack([base[0] + variation * 1.05,
                   base[1] + variation * .93,
                   base[2] + variation * .73], axis=-1)
image = Image.fromarray(np.uint8(np.clip(colors, 0, 255)), "RGB")
draw = ImageDraw.Draw(image)


def wrapped_ellipse(bounds, fill, outline=None):
    x0, y0, x1, y1 = bounds
    for dx in (-N, 0, N):
        for dy in (-N, 0, N):
            draw.ellipse((x0 + dx, y0 + dy, x1 + dx, y1 + dy),
                         fill=fill, outline=outline)


def wrapped_line(points, fill, width):
    for dx in (-N, 0, N):
        for dy in (-N, 0, N):
            draw.line([(px + dx, py + dy) for px, py in points],
                      fill=fill, width=width, joint="curve")


# Sparse embedded chips read as ground texture, not collidable obstacles.
for i in range(88):
    px, py = rng.randrange(N), rng.randrange(N)
    rx = rng.randint(2, 6)
    ry = rng.randint(1, 4)
    wrapped_ellipse((px - rx + 2, py - ry + 2, px + rx + 2, py + ry + 2),
                    (195, 148, 91))
    wrapped_ellipse((px - rx, py - ry, px + rx, py + ry),
                    (244, 210, 149) if i % 3 else (207, 160, 102),
                    (215, 173, 112))

# Dry grass traces stay muted and tiny, preserving silhouettes of the duck,
# enemy tells and landing warnings on mobile screens.
for i in range(32):
    px, py = rng.randrange(N), rng.randrange(N)
    length = rng.randint(7, 15)
    olive = (154, 151, 84) if i % 4 else (183, 165, 96)
    wrapped_line([(px, py), (px - 4, py - length)], olive, 2)
    wrapped_line([(px, py), (px + 4, py - length + 2)], olive, 2)
    wrapped_line([(px, py), (px + 1, py - length - 3)], olive, 2)

path = OUT / "desert_sand_tile_v02_albedo.png"
image.save(path, optimize=True)
print("GROUND_TEXTURE_DONE", path, image.size)
