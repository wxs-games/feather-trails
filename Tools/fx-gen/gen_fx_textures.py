#!/usr/bin/env python3
"""Generate fx_hit_player starburst texture variants (white tintable).

Output goes to Docs/art/preview/ for review; nothing is written into Assets/.
Run: python Tools/fx-gen/gen_fx_textures.py
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Docs", "art", "preview")

# spikes, inner-radius ratio, base-half-width range (x step), tip-length range (x r_out)
VARIANTS = {
    "A": dict(spikes=13, r_in=0.155, half=(0.20, 0.27), length=(0.76, 1.00)),
    "B": dict(spikes=11, r_in=0.115, half=(0.13, 0.19), length=(0.62, 1.00)),
    "C": dict(spikes=8, r_in=0.140, half=(0.22, 0.30), length=(0.80, 1.00)),
    "D": dict(spikes=14, r_in=0.100, half=(0.10, 0.16), length=(0.58, 1.00)),
    # wide-base triangular spikes, irregular core, strong length variance
    "E": dict(spikes=10, r_in=0.105, half=(0.28, 0.38), length=(0.55, 1.00),
              inner_jitter=0.40),
    # finer, denser burst with deep irregular notches
    "F": dict(spikes=12, r_in=0.100, half=(0.18, 0.28), length=(0.50, 1.00),
              inner_jitter=0.45),
}


def make_starburst(size=512, ss=3, seed=7, spikes=13, r_in=0.155,
                   half=(0.20, 0.27), length=(0.76, 1.0), inner_jitter=0.18):
    """White starburst silhouette. Alpha carries the shape, ~10% margin."""
    w = size * ss
    c = w / 2.0
    r_out = 0.405 * w
    r_inner = r_in * w
    rng = random.Random(seed)
    step = 2.0 * math.pi / spikes

    pts = []
    for i in range(spikes):
        a = i * step + rng.uniform(-0.16, 0.16) * step
        hw = step * rng.uniform(*half)
        ri = r_inner * (1.0 + rng.uniform(-inner_jitter, inner_jitter))
        tip = r_out * rng.uniform(*length)
        tip_a = a + rng.uniform(-0.03, 0.03)
        pts.append((c + math.cos(a - hw) * ri, c + math.sin(a - hw) * ri))
        pts.append((c + math.cos(tip_a) * tip, c + math.sin(tip_a) * tip))
        pts.append((c + math.cos(a + hw) * ri, c + math.sin(a + hw) * ri))

    mask = Image.new("L", (w, w), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    # Rounded cartoon corners: blur then hard-threshold (LUT for speed).
    mask = mask.filter(ImageFilter.GaussianBlur(ss * 2.2))
    lut = [0] * 120 + [255] * 136
    mask = mask.point(lut)
    return mask.resize((size, size), Image.LANCZOS)


def tint(mask, rgb):
    img = Image.new("RGBA", mask.size, rgb + (0,))
    img.putalpha(mask)
    return img


def make_ring(size=1024, ss=4, outer=0.405, width=0.055):
    """Uniform-thickness white ring, ~10% margin, anti-aliased."""
    w = size * ss
    c = w / 2.0
    mask = Image.new("L", (w, w), 0)
    d = ImageDraw.Draw(mask)
    ro = outer * w
    ri = ro - width * w
    d.ellipse([c - ro, c - ro, c + ro, c + ro], fill=255)
    d.ellipse([c - ri, c - ri, c + ri, c + ri], fill=0)
    return mask.resize((size, size), Image.LANCZOS)


def make_vignette(size=512, strength=0.45, band=0.15):
    """Edge-only red flash: alpha ramps up within the outer `band` of the frame."""
    yy, xx = np.mgrid[0:size, 0:size]
    edge = np.minimum(np.minimum(xx, size - 1 - xx),
                      np.minimum(yy, size - 1 - yy)) / float(size)
    t = np.clip(1.0 - edge / band, 0.0, 1.0)
    t = t * t * (3.0 - 2.0 * t)  # smoothstep
    alpha = (strength * t * 255.0).astype(np.uint8)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., 0] = 255
    rgba[..., 1] = 82
    rgba[..., 2] = 82
    rgba[..., 3] = alpha
    return Image.fromarray(rgba, "RGBA")


def on_bg(img, bg=(38, 42, 50, 255)):
    canvas = Image.new("RGBA", img.size, bg)
    canvas.alpha_composite(img)
    return canvas.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)

    masks = {}
    for name, cfg in VARIANTS.items():
        masks[name] = make_starburst(512, **cfg)

        white = tint(masks[name], (255, 255, 255))
        white.resize((256, 256), Image.LANCZOS).save(
            os.path.join(OUT, "fx_hit_player_star_%s_white_256.png" % name))

    # 3x2 contact sheet on dark bg: A B C / D E F
    sheet = Image.new("RGB", (1536, 1024), (18, 20, 24))
    pos = {"A": (0, 0), "B": (512, 0), "C": (1024, 0),
           "D": (0, 512), "E": (512, 512), "F": (1024, 512)}
    for name, mask in masks.items():
        sheet.paste(on_bg(tint(mask, (255, 255, 255))), pos[name])
    sheet.save(os.path.join(OUT, "fx_hit_player_star_variants.png"))

    # Full-size white + red tint for close inspection.
    for name in ("B", "E", "F"):
        mask = make_starburst(1024, ss=4, **VARIANTS[name])
        tint(mask, (255, 255, 255)).save(
            os.path.join(OUT, "fx_hit_player_star_%s_white_1024.png" % name))
        tint(mask, (255, 82, 82)).resize((512, 512), Image.LANCZOS).save(
            os.path.join(OUT, "fx_hit_player_star_%s_tinted_512.png" % name))

    # --- ring: uniform-thickness white shock ring ---
    ring = make_ring(1024, ss=4)
    tint(ring, (255, 255, 255)).save(
        os.path.join(OUT, "fx_hit_player_ring_white_1024.png"))
    tint(ring.resize((256, 256), Image.LANCZOS), (255, 255, 255)).save(
        os.path.join(OUT, "fx_hit_player_ring_white_256.png"))
    on_bg(tint(ring.resize((512, 512), Image.LANCZOS), (255, 255, 255))).save(
        os.path.join(OUT, "fx_hit_player_ring_preview.png"))

    # --- vignette: outer-15% red screen flash ---
    vignette = make_vignette(512)
    vignette.save(os.path.join(OUT, "fx_hit_player_vignette_512.png"))
    grass = (66, 97, 49)
    vprev = Image.new("RGBA", (512, 512), grass + (255,))
    vprev.alpha_composite(vignette)
    vprev.convert("RGB").save(
        os.path.join(OUT, "fx_hit_player_vignette_preview.png"))

    # --- in-game mockup: grass + red flash + tinted star + white ring ---
    mock_size = 640
    mock = Image.new("RGBA", (mock_size, mock_size), grass + (255,))
    mock.alpha_composite(make_vignette(mock_size))
    star = tint(make_starburst(512, ss=3, **VARIANTS["E"]), (255, 82, 82))
    star = star.resize((260, 260), Image.LANCZOS)
    mock.alpha_composite(star, ((mock_size - 260) // 2, (mock_size - 260) // 2))
    ring_mock = tint(make_ring(mock_size, ss=3), (255, 255, 255))
    ring_mock.putalpha(ring_mock.getchannel("A").point(lambda v: int(v * 0.8)))
    mock.alpha_composite(ring_mock)
    mock.convert("RGB").save(
        os.path.join(OUT, "fx_hit_player_mockup.png"))

    # Existing texture on dark bg, same scale, for style comparison.
    ref_path = os.path.join(ROOT, "Assets", "Art", "FX", "attack_hit_star.png")
    if os.path.exists(ref_path):
        ref = Image.open(ref_path).convert("RGBA")
        on_bg(ref.resize((512, 512), Image.NEAREST)).save(
            os.path.join(OUT, "ref_attack_hit_star.png"))

    print("written:", OUT)


if __name__ == "__main__":
    main()
