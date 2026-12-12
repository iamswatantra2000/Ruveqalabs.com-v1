#!/usr/bin/env python3
"""Compare a Figma reference screenshot with an app screenshot.

Usage: visual_diff.py <figma.png> <app.png> <diff_out.png> [--threshold 32] [--max-pct 2.0]

Prints the percentage of differing pixels, lists local hotspots (regions where many
pixels differ, which a global percentage hides), and writes a diff image: the reference faded
to grey with differing pixels in red. Exits 0 on pass, 1 on fail, 2 on a usage error.
If the sizes differ, the app image is compared on the shared area and the size mismatch
is reported, because a size mismatch is itself a fidelity problem.
"""
import argparse
import sys

try:
    from PIL import Image, ImageChops
except ImportError:
    sys.exit("Pillow is required: pip install pillow")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("figma")
    p.add_argument("app")
    p.add_argument("out")
    p.add_argument("--threshold", type=int, default=32,
                   help="per-pixel max channel difference (0-255) ignored as anti-aliasing noise")
    p.add_argument("--max-pct", type=float, default=2.0, help="pass threshold in percent")
    p.add_argument("--tile", type=int, default=24, help="tile size in px for hotspot detection")
    p.add_argument("--hot-pct", type=float, default=8.0,
                   help="a tile with more differing pixels than this percent is a hotspot")
    a = p.parse_args()

    ref = Image.open(a.figma).convert("RGB")
    app = Image.open(a.app).convert("RGB")
    size_note = ""
    if ref.size != app.size:
        size_note = f"SIZE MISMATCH figma={ref.size} app={app.size}; "
        w, h = min(ref.width, app.width), min(ref.height, app.height)
        ref, app = ref.crop((0, 0, w, h)), app.crop((0, 0, w, h))

    diff = ImageChops.difference(ref, app)
    # max channel difference per pixel
    r, g, b = diff.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), b)
    mask = mx.point(lambda v: 255 if v > a.threshold else 0)
    hist = mask.histogram()
    changed = hist[255]
    total = ref.width * ref.height
    pct = 100.0 * changed / total if total else 0.0

    # Hotspots: a small local error (a 4px shift, a missing icon) hardly moves the global
    # percentage, so report tiles with a high local share of differing pixels.
    hot = []
    t = a.tile
    for y in range(0, ref.height, t):
        for x in range(0, ref.width, t):
            box = (x, y, min(x + t, ref.width), min(y + t, ref.height))
            tile = mask.crop(box)
            n = tile.histogram()[255]
            area = (box[2] - box[0]) * (box[3] - box[1])
            if area and 100.0 * n / area > a.hot_pct:
                hot.append(box)
    regions = merge_boxes(hot)

    base = Image.blend(ref.convert("L").convert("RGB"), Image.new("RGB", ref.size, "white"), 0.6)
    red = Image.new("RGB", ref.size, (230, 30, 30))
    Image.composite(red, base, mask).save(a.out)

    passed = pct <= a.max_pct and not size_note
    verdict = "PASS" if passed else "FAIL"
    if passed and regions:
        verdict = "PASS-REVIEW"  # global diff is fine, but local hotspots must be checked
    print(f"{size_note}diff={pct:.2f}% ({changed}/{total} px) hotspots={len(regions)} -> {verdict}")
    for b in regions[:10]:
        print(f"  hotspot x={b[0]}..{b[2]} y={b[1]}..{b[3]}")
    return 0 if passed else 1


def merge_boxes(boxes):
    """Merge touching tile boxes into larger regions."""
    regions = []
    for b in boxes:
        merged = False
        for i, r in enumerate(regions):
            if b[0] <= r[2] and b[2] >= r[0] and b[1] <= r[3] and b[3] >= r[1]:
                regions[i] = (min(r[0], b[0]), min(r[1], b[1]), max(r[2], b[2]), max(r[3], b[3]))
                merged = True
                break
        if not merged:
            regions.append(b)
    return regions


if __name__ == "__main__":
    sys.exit(main())
