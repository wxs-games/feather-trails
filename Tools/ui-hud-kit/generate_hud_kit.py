"""Generate the flat cartoon HUD kit (P0-2) into Tools/ui-hud-kit/out.

Deterministic Pillow drawing is used instead of AI generation because 9-slice
UI needs exact pixel borders, a true alpha channel, and repeatable corners.
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT_DIR, exist_ok=True)

SS = 4  # supersampling factor
WHITE = (255, 255, 255)
DARK = (58, 58, 58)
ACCENT = (168, 208, 77)
DANGER = (255, 82, 82)
HILITE = (255, 255, 255)


def rounded(size: tuple[int, int], radius: int, fill, outline, width: int) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (width * SS / 2, width * SS / 2, (w - width / 2) * SS, (h - width / 2) * SS),
        radius=radius * SS,
        fill=fill,
        outline=outline,
        width=max(1, round(width * SS)),
    )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def heart(size: tuple[int, int], fill, outline, width: int) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def poly(scale: float, color):
        pts = []
        cx, cy = w * SS / 2.0, h * SS * 0.56
        s = w * SS / 38.0 * scale
        for i in range(361):
            t = math.radians(i)
            x = 16 * math.sin(t) ** 3
            y = (
                13 * math.cos(t)
                - 5 * math.cos(2 * t)
                - 2 * math.cos(3 * t)
                - math.cos(4 * t)
            )
            pts.append((cx + x * s, cy - y * s))
        d.polygon(pts, fill=color)

    poly(1.0, outline)
    poly(0.86, fill)

    # Small flat highlight, matches the clay/cartoon look.
    hx, hy = w * SS * 0.30, h * SS * 0.30
    d.ellipse(
        (hx - w * SS * 0.075, hy - h * SS * 0.075, hx + w * SS * 0.075, hy + h * SS * 0.075),
        fill=(255, 255, 255, 170),
    )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def save(img: Image.Image, name: str) -> None:
    img.save(os.path.join(OUT_DIR, name))


# --- Individual sprites -----------------------------------------------------
topbar = rounded((1080, 160), 24, (255, 255, 255, 56), (*DARK, 170), 4)
timer = rounded((480, 120), 24, (255, 255, 255, 56), (*DARK, 170), 4)
wave = rounded((300, 96), 24, (255, 255, 255, 56), (*DARK, 170), 4)
pause = rounded((96, 96), 24, (255, 255, 255, 72), (*DARK, 170), 4)

# Accent underline inside the wave capsule (flat, 6 px).
wave_draw = ImageDraw.Draw(wave)
wave_draw.rounded_rectangle(
    (wave.width / 2 - 54, wave.height - 22, wave.width / 2 + 54, wave.height - 14),
    radius=4,
    fill=(*ACCENT, 230),
)

heart_full = heart((96, 96), (*DANGER, 255), (*DARK, 220), 4)
heart_empty = heart((96, 96), (255, 255, 255, 30), (*DARK, 150), 4)

items = [
    ("ui_hud_topbar", topbar),
    ("ui_hud_timer_capsule", timer),
    ("ui_hud_wave_capsule", wave),
    ("ui_hud_pause_button", pause),
    ("ui_hud_heart_full", heart_full),
    ("ui_hud_heart_empty", heart_empty),
]
for name, img in items:
    save(img, name + ".png")

# --- Reference atlas --------------------------------------------------------
atlas = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
positions = {
    "ui_hud_topbar": (32, 32),
    "ui_hud_timer_capsule": (32, 224),
    "ui_hud_wave_capsule": (544, 240),
    "ui_hud_heart_full": (32, 400),
    "ui_hud_heart_empty": (160, 400),
    "ui_hud_pause_button": (288, 400),
}
for name, img in items:
    x, y = positions[name]
    atlas.alpha_composite(img, (x, y))
atlas.save(os.path.join(OUT_DIR, "ui_hud_core_atlas.png"))

print("wrote", OUT_DIR)
for name, img in items:
    print(name, img.size)
print("ui_hud_core_atlas", atlas.size)
