#!/usr/bin/env python3
"""Connected-component glyph measurements for printed KIDNAPPED lines 24 and 710.

Native 300-dpi rasters, threshold 128. Prints a compact table comparing the
candidate punctuation marks with KNOWN commas, periods and apostrophes mined
from the same page. Writes nothing; safe to run repeatedly.
"""
import sys
from collections import deque

import numpy as np
from PIL import Image

NAT = "/home/chris/projects/kidnap-decoder/work3000/native/pg%d.jpeg"
TH = 128


def load(pg):
    return np.asarray(Image.open(NAT % pg).convert("L"))


def components(mask, ox=0, oy=0):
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
                    pts.append((cy + oy, cx + ox))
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
    grid = [["."] * w for _ in range(h)]
    for y, x in c["pts"]:
        grid[y - c["y0"]][x - c["x0"]] = "#"
    return "/".join("".join(r) for r in grid)


def row_comps(a, x0, y0, x1, y1):
    return components(a[y0:y1, x0:x1] < TH, x0, y0)


def baseline(cs):
    ys = sorted(c["y1"] for c in cs if c["y1"] - c["y0"] + 1 >= 18)
    return ys[len(ys) // 2] if ys else None


def line(label, c, base):
    w = c["x1"] - c["x0"] + 1
    h = c["y1"] - c["y0"] + 1
    db = c["y1"] - base if base is not None else 0
    return (f"{label:28s} x{c['x0']:4d}-{c['x1']:4d} y{c['y0']:4d}-{c['y1']:4d} "
            f"w={w:2d} h={h:2d} n={c['n']:3d} bot-base={db:+3d}  {art(c)}")


def mine_refs(a, xa, xb, ylo, yhi, want, skip=()):
    """Mine known marks by geometry from one listing column."""
    cs = components(a[ylo:yhi, xa:xb] < TH, xa, ylo)
    letters = [c for c in cs if c["y1"] - c["y0"] + 1 >= 18]
    out = {"PERIOD": [], "COMMA": [], "APOSTROPHE": []}
    for c in cs:
        if any(c["x0"] <= sx1 and c["x1"] >= sx0 and c["y0"] <= sy1 and c["y1"] >= sy0
               for (sx0, sy0, sx1, sy1) in skip):
            continue
        w = c["x1"] - c["x0"] + 1
        h = c["y1"] - c["y0"] + 1
        near = [l for l in letters
                if l["y0"] - 3 <= c["y1"] <= l["y1"] + 8 and abs(l["x0"] - c["x0"]) < 300]
        if not near:
            continue
        lb = sorted(l["y1"] for l in near)[len(near) // 2]
        db = c["y1"] - lb
        if 6 <= w <= 9 and 10 <= h <= 13 and -1 <= db <= 1 and c["n"] >= 35:
            out["PERIOD"].append((c, lb))
        elif 6 <= w <= 10 and 14 <= h <= 17 and 2 <= db <= 6 and c["n"] >= 55:
            out["COMMA"].append((c, lb))
        elif 4 <= w <= 8 and 9 <= h <= 12 and -18 <= db <= -12 and c["n"] >= 25:
            out["APOSTROPHE"].append((c, lb))
    # dedupe by x/y, pick first few
    res = {}
    for k, v in out.items():
        seen = set()
        uniq = []
        for c, lb in v:
            key = (c["x0"], c["y0"])
            if key not in seen:
                seen.add(key)
                uniq.append((c, lb))
        res[k] = uniq[:want]
    return res


def main():
    pg1, pg3 = load(1), load(3)
    print("THRESHOLD 128, NATIVE 300-DPI RASTERS")
    print()
    print("=== LINE 24: pg1 left, y2799-2825 ===")
    cs24 = row_comps(pg1, 150, 2790, 1250, 2838)
    b24 = baseline(cs24)
    print(f"row baseline (median letter bottom) = {b24}")
    # cell map around VISITOR'S
    print("\nletter/cell sequence x195-700 (VISITOR'S grouping):")
    for c in cs24:
        if 190 <= c["x0"] <= 700:
            w = c["x1"] - c["x0"] + 1
            h = c["y1"] - c["y0"] + 1
            kind = "LETTER" if h >= 18 else ("MARK" if h <= 13 else "?")
            print(f"  x{c['x0']:4d}-{c['x1']:4d} w={w:2d} h={h:2d} y{c['y0']}-{c['y1']} "
                  f"bot-base={c['y1']-b24:+3d} {kind}")
    print("\nLINE 24 candidates:")
    for lbl, (x0, y0, x1, y1) in [("apostrophe?", (540, 2800, 546, 2809)),
                                  ("after LOUNGE", (680, 2815, 686, 2825))]:
        for c in cs24:
            if (c["x0"] == x0 and c["y0"] == y0) or (c["x1"] == x1 and c["y1"] == y1):
                print("  " + line(lbl, c, b24))

    print("\n=== LINE 710: pg3 right, rows 1-3 ===")
    cands = [("after ON", (1893, 643, 1898, 653)),
             ("after OUT", (2051, 644, 2056, 654)),
             ("after WET", (1706, 687, 1711, 697)),
             ("after OFF", (1517, 730, 1523, 739)),
             ("after NAKED", (1814, 731, 1820, 740))]
    for i, (ry0, ry1) in enumerate([(620, 668), (662, 712), (708, 756)], 1):
        cs = row_comps(pg3, 1235, ry0, 2260, ry1)
        b = baseline(cs)
        bottoms = sorted(c["y1"] for c in cs if c["y1"] - c["y0"] + 1 >= 18)
        print(f"\nrow {i} y{ry0}-{ry1}: baseline={b} letter-bottoms min/med/max="
              f"{bottoms[0] if bottoms else None}/{b}/{bottoms[-1] if bottoms else None}")
        for lbl, (cx0, cy0, cx1, cy1) in cands:
            if not (ry0 <= cy0 <= ry1):
                continue
            for c in cs:
                if c["x0"] <= cx1 + 1 and c["x1"] >= cx0 - 1 and c["y0"] <= cy1 + 1 and c["y1"] >= cy0 - 1:
                    print("  " + line("710 " + lbl, c, b))

    print("\n=== SAME-PAGE REFERENCE MARKS ===")
    skip24 = [(530, 2790, 560, 2815), (670, 2805, 700, 2835)]
    skip710 = [(1890, 635, 1902, 660), (2045, 636, 2062, 660), (1700, 680, 1718, 704),
               (1510, 722, 1530, 746), (1808, 724, 1826, 748)]
    r1 = mine_refs(pg1, 150, 1225, 200, 3200, 3, skip24)
    r3 = mine_refs(pg3, 1235, 2260, 200, 3200, 3, skip710)
    for pgname, refs in (("pg1", r1), ("pg3", r3)):
        for kind in ("PERIOD", "COMMA", "APOSTROPHE"):
            for c, lb in refs[kind]:
                print("  " + line(f"{pgname} known {kind}", c, lb))
    print("\nSummary stats:")
    for pgname, refs in (("pg1", r1), ("pg3", r3)):
        for kind in ("PERIOD", "COMMA", "APOSTROPHE"):
            if refs[kind]:
                ws = [c["x1"] - c["x0"] + 1 for c, _ in refs[kind]]
                hs = [c["y1"] - c["y0"] + 1 for c, _ in refs[kind]]
                dbs = [c["y1"] - lb for c, lb in refs[kind]]
                print(f"  {pgname} {kind:10s} n={len(refs[kind])} w={min(ws)}-{max(ws)} "
                      f"h={min(hs)}-{max(hs)} bot-base={min(dbs):+d}..{max(dbs):+d}")


if __name__ == "__main__":
    main()
