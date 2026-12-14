"""Make the smaller image files the pages offer to phones, and a manifest gen.py reads.

For every .webp under assets/img that is wider than 1000 px it writes:
  name-800.webp  the same picture, 800 px wide (cards, galleries, side photos)
  name-m.webp    for page headers only (hero-*.webp and the one-word services/*.webp):
                 a centre crop at 640 x 753, the part of a full-bleed header a phone shows
and records them in assets/img/variants.json. gen.py adds srcset/sizes from that file.

Run after adding or replacing a photo (needs Pillow):
  python3 tools/make_variants.py && python3 tools/gen.py .
"""
import json, os, sys
from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")
IMG = os.path.join(ROOT, "assets", "img")
MIN_W, SMALL_W, M_W, M_H = 1000, 800, 640, 753
SKIP = ("-800.webp", "-m.webp")


def save(im, path, limit):
    q = 78  # lowered in steps of 4 until the file fits the limit (floor 40)
    while True:
        im.save(path, "WEBP", quality=q, method=6)
        if os.path.getsize(path) <= limit or q <= 40:
            return
        q -= 4


manifest = {}
for dirpath, _, files in os.walk(IMG):
    for fn in sorted(files):
        if not fn.endswith(".webp") or fn.endswith(SKIP):
            continue
        src = os.path.join(dirpath, fn)
        rel = "/" + os.path.relpath(src, ROOT).replace(os.sep, "/")
        im = Image.open(src).convert("RGB")
        w, h = im.size
        if w <= MIN_W:
            continue
        base = src[:-5]
        small = im.resize((SMALL_W, round(h * SMALL_W / w)), Image.LANCZOS)
        save(small, base + "-800.webp", 90_000)
        entry = {"w": w, "h": h, "small": rel[:-5] + "-800.webp"}
        is_header = fn.startswith("hero-") or (os.path.basename(dirpath) == "services" and "-" not in fn)
        if not is_header:
            manifest[rel] = entry
            continue
        # Centre crop to the phone header shape, then scale to 640 x 753.
        target = M_W / M_H
        cw, ch = (round(h * target), h) if w / h > target else (w, round(w / target))
        x, y = (w - cw) // 2, (h - ch) // 2
        crop = im.crop((x, y, x + cw, y + ch)).resize((M_W, M_H), Image.LANCZOS)
        # Headers sit under a dark text veil, so stronger compression does not show; it is the LCP image.
        save(crop, base + "-m.webp", 60_000)
        entry["m"] = rel[:-5] + "-m.webp"
        entry["mw"] = M_W
        manifest[rel] = entry

with open(os.path.join(IMG, "variants.json"), "w") as f:
    json.dump(manifest, f, indent=1, sort_keys=True)
print(len(manifest), "images")
