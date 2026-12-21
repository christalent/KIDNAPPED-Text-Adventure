#!/usr/bin/env python3
"""Connected-component measurement for printed lines 473 and 392 (pg2, th=128).

Compares the candidate marks on lines 473 and 392 against known commas and
known periods extracted from the SAME page (pg2 native raster).

Usage: python3 audit/glyph_measure_473_392_2026_12_21.py
"""
from collections import deque

import numpy as np
from PIL import Image

NAT = "/home/chris/projects/kidnap-decoder/work3000/native/pg%d.jpeg"


def load(pg):
    return np.asarray(Image.open(NAT % pg).convert("L"))


def components(mask):
    H, W = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    for y in range(H):
        for x in range(W):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)])
                seen[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True
                                q.append((ny, nx))
                ys = [p[0] for p in pts]
                xs = [p[1] for p in pts]
                out.append({"x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys),
                            "n": len(pts), "pts": pts})
    out.sort(key=lambda c: (c["x0"], c["y0"]))
    return out


def art(c):
    w = c["x1"] - c["x0"] + 1
    h = c["y1"] - c["y0"] + 1
    g = [["."] * w for _ in range(h)]
    for y, x in c["pts"]:
        g[y - c["y0"]][x - c["x0"]] = "#"
    return "\n".join("".join(r) for r in g)


def pick(a, x0, x1, y0, y1):
    """Pick the single component overlapping window (x0..x1, y0..y1)."""
    cs = components(a[y0:y1, x0:x1] < 128)
    c = cs[0]
    c["pts"] = [(y + y0, x + x0) for y, x in c["pts"]]
    c["x0"] += x0; c["x1"] += x0; c["y0"] += y0; c["y1"] += y0
    return c


def baseline(a, y0, y1, x0, x1):
    """Modal bottom of large letter components in a row window."""
    bottoms = {}
    for c in components(a[y0:y1, x0:x1] < 128):
        if c["n"] >= 100:
            b = c["y1"] + y0
            bottoms[b] = bottoms.get(b, 0) + 1
    return max(bottoms.items(), key=lambda kv: (kv[1], kv[0]))[0]


def report(label, c, base):
    w = c["x1"] - c["x0"] + 1
    h = c["y1"] - c["y0"] + 1
    tail = sorted({y - base for y, _ in c["pts"] if y > base})
    print(f"{label:26s} x{c['x0']}-{c['x1']} y{c['y0']}-{c['y1']} "
          f"w={w:2d} h={h:2d} n={c['n']:3d} base={base} below={c['y1']-base:+d} tail={tail}")
    print("\n".join("    " + line for line in art(c).splitlines()))
    print()


def main():
    a = load(2)

    b473 = baseline(a, 2485, 2530, 1280, 2240)
    print("line 473 baseline", b473)
    report("CAND 473 after NOW", pick(a, 1874, 1881, 2505, 2526), b473)
    report("CAND 473 after IMPOSSIBLE", pick(a, 2187, 2193, 2505, 2526), b473)

    b392a = baseline(a, 700, 742, 1280, 2220)
    b392b = baseline(a, 748, 782, 1200, 1400)
    print("line 392 row1 baseline", b392a, "row2 baseline", b392b)
    report("COLON 392 before GOTO", pick(a, 1590, 1597, 705, 740), b392a)
    report("CAND 392 final period", pick(a, 1227, 1234, 748, 782), b392b)

    b472 = baseline(a, 2450, 2482, 1600, 1800)
    print("line 472 baseline", b472)
    report("REF period 472 THERE.", pick(a, 1702, 1709, 2460, 2479), b472)
    report("REF colon-dot 472", pick(a, 1734, 1740, 2460, 2479), b472)

    bprop = baseline(a, 1272, 1306, 1600, 1900)
    print("prose row1 baseline", bprop)
    report("REF colon 474 BOOK:", pick(a, 1749, 1756, 2578, 2612), 2607)
    report("REF comma dangerous,", pick(a, 1777, 1784, 1284, 1306), bprop)
    report("REF comma prose 2", pick(a, 1965, 1971, 1284, 1307), bprop)

    bprop2 = baseline(a, 1315, 1348, 1600, 1900)
    print("prose row2 baseline", bprop2)
    report("REF comma carried,", pick(a, 1777, 1784, 1327, 1348), bprop2)

    # code-line comma: printed 170 RIGHT$(A$(J),3), x1734-1740 y2379-2393
    b170 = baseline(a, 2360, 2395, 1280, 2250)
    print("line 170 baseline", b170)
    report("REF comma code 170", pick(a, 1734, 1741, 2374, 2396), b170)


if __name__ == "__main__":
    main()
