#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare two 125x125 (or NxM) overlay crops: mean abs diff, %pixels>tol,
ink bboxes. Usage: pixel_diff.py ours.png java.png [x0,y0,w,h | x0 y0 w h] [tol]
Tolerance policy (M1d): mean abs diff < 25 and NUM ink bboxes within 2px
= PASS (exit 0); otherwise FAIL (exit 1). Hinting differences allowed +-1px
are covered by the 2px bbox slack. tol only affects the printed pct>tol."""
import sys
from PIL import Image

def load(p, box):
    im = Image.open(p).convert("RGB")
    return im.crop(box) if box else im

def ink_bbox(im, pred):
    pts = [(x, y) for y in range(im.height) for x in range(im.width) if pred(*im.getpixel((x, y)))]
    if not pts: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), len(pts))

def usage():
    print("Usage: pixel_diff.py ours.png java.png [x0,y0,w,h | x0 y0 w h] [tol]", file=sys.stderr)
    return 2

def main():
    if len(sys.argv) < 3:
        return usage()
    ours_p, java_p = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    try:
        if len(rest) == 0:
            box, tol = None, 16
        elif len(rest) == 1:
            box, tol = tuple(int(v) for v in rest[0].split(",")), 16
        elif len(rest) == 2:
            box, tol = tuple(int(v) for v in rest[0].split(",")), int(rest[1])
        elif len(rest) == 4:
            box, tol = tuple(int(v) for v in rest), 16
        elif len(rest) == 5:
            box, tol = tuple(int(v) for v in rest[:4]), int(rest[4])
        else:
            return usage()
    except ValueError:
        return usage()
    if box is not None and len(box) != 4:
        return usage()
    a, b = load(ours_p, box), load(java_p, box)
    if a.size != b.size:
        print(f"FAIL size mismatch ours={a.size} java={b.size}")
        return 1
    total = 0; big = 0; mad = 0.0
    for y in range(a.height):
        for x in range(a.width):
            pa, pb = a.getpixel((x, y)), b.getpixel((x, y))
            d = max(abs(pa[c] - pb[c]) for c in range(3))
            mad += d; total += 1
            if d > tol: big += 1
    if total == 0:
        print("FAIL empty crop")
        return 1
    mad /= total
    print(f"mean_abs_diff={mad:.2f} pct>{tol}={100*big/total:.2f}%")
    pred_num = lambda r, g, bl: r > 180 and g > 180 and bl > 180
    ia, ib = ink_bbox(a, pred_num), ink_bbox(b, pred_num)
    print("ours NUM ink:", ia)
    print("java NUM ink:", ib)
    bbox_ok = (ia is None and ib is None) or (
        ia is not None and ib is not None and max(abs(ia[i] - ib[i]) for i in range(4)) <= 2)
    passed = mad < 25 and bbox_ok
    print("PASS" if passed else "FAIL", f"(mean_abs_diff<25: {mad < 25}, NUM bbox within 2px: {bbox_ok})")
    return 0 if passed else 1

if __name__ == "__main__":
    sys.exit(main())
