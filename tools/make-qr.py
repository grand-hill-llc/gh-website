#!/usr/bin/env python3
"""QR codes for the business card pages, saved as assets/qr/<slug>.svg.
Needs segno (pip install segno). Usage, from the project root:
    python3 tools/make-qr.py            # every person in tools/cards.json
    python3 tools/make-qr.py adrian     # one person
Charcoal on white, error correction H, 4-module quiet zone."""
import json, os, sys
import segno

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
people = json.load(open(os.path.join(ROOT, "tools", "cards.json")))["people"]
slugs = sys.argv[1:] or [p["slug"] for p in people]
os.makedirs(os.path.join(ROOT, "assets", "qr"), exist_ok=True)
for slug in slugs:
    url = f"https://grandhillcorp.com/card/{slug}"
    qr = segno.make(url, error="h", micro=False, boost_error=False)
    out = os.path.join(ROOT, "assets", "qr", f"{slug}.svg")
    qr.save(out, kind="svg", scale=10, border=4, dark="#262B33", light="#ffffff", xmldecl=False,
            svgclass=None, lineclass=None, title=f"QR code: {url}")
    svg = open(out).read()
    w = qr.symbol_size(scale=10, border=4)[0]
    svg = svg.replace(f'width="{w}" height="{w}"', f'viewBox="0 0 {w} {w}" width="{w}" height="{w}"', 1)  # scales cleanly for print
    open(out, "w").write(svg)
    print(out, f"version {qr.version}, {qr.error}")
