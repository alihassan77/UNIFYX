#!/usr/bin/env python3
"""UNIFYX mock tools (Unity UI integration skill by Ali). Needs Pillow; numpy makes compare faster.

  grid     --mock M [--step 40] [--zoom 2] --out grid.png
           draws a measuring grid (every step px; magenta every 5 steps) with pixel labels on the mock.
  simulate --layout L.json --sprites DIR --mock M --out sim.png [--canvas 1125x2436] [--bg #46286E]
           [--mock-rect x,y,w,h]   composes the sprites at their planned prefab rects next to the mock.
           L.json: [{"name","sprite"(file in DIR, optional),"x","y","w","h","color"(#RRGGBBAA, optional),"rot"(deg, optional)}]
           x,y = anchoredPosition (centre origin, y up), w,h = sizeDelta, in prefab px. Draw order = list order.
           --mock-rect maps the mock into prefab space (doc rect of the mock in prefab px); default: fit the canvas.
  compare  --render R --mock M --out DIR [--elements L.json] [--canvas 1125x2436] [--search 4]
           writes overlay.png (50 %), diffmap.png and compare.json: global SSIM/MAE and, per element of
           L.json, SSIM/MAE and the best offset within +-search px (in place when <= 1 px on each axis).

Every command prints one JSON result on stdout.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageChops

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None


def size_arg(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def hex_rgba(s):
    s = s.lstrip("#")
    if len(s) == 6:
        s += "FF"
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4, 6))


def doc_rect(e, W, H):
    """prefab anchoredPosition/sizeDelta -> document rect (top-left origin)."""
    cx, cy = W / 2 + e["x"], H / 2 - e["y"]
    return cx - e["w"] / 2, cy - e["h"] / 2, e["w"], e["h"]


def load_mock(path, W, H, rect=None, bg=(0, 0, 0, 255)):
    m = Image.open(path).convert("RGBA")
    canvas = Image.new("RGBA", (W, H), bg)
    if rect:
        x, y, w, h = rect
    else:
        k = min(W / m.width, H / m.height)
        w, h = m.width * k, m.height * k
        x, y = (W - w) / 2, (H - h) / 2
    m = m.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)
    canvas.alpha_composite(m, (round(x), round(y)))
    return canvas


# ---------------------------------------------------------------- grid
def cmd_grid(a):
    im = Image.open(a.mock).convert("RGB")
    im = im.resize((im.width * a.zoom, im.height * a.zoom), Image.NEAREST)
    d = ImageDraw.Draw(im)
    s = a.step * a.zoom
    for i, x in enumerate(range(0, im.width, s)):
        major = i % 5 == 0
        d.line([(x, 0), (x, im.height)], fill=(255, 0, 255) if major else (120, 120, 120), width=1)
        if major:
            d.text((x + 2, 2), str(x // a.zoom), fill=(255, 0, 255))
    for i, y in enumerate(range(0, im.height, s)):
        major = i % 5 == 0
        d.line([(0, y), (im.width, y)], fill=(255, 0, 255) if major else (120, 120, 120), width=1)
        if major:
            d.text((2, y + 2), str(y // a.zoom), fill=(255, 0, 255))
    im.save(a.out)
    return {"out": a.out, "mockSize": [im.width // a.zoom, im.height // a.zoom]}


# ---------------------------------------------------------------- simulate
def compose(layout, sprites_dir, W, H, bg):
    im = Image.new("RGBA", (W, H), bg)
    missing = []
    for e in layout:
        x, y, w, h = doc_rect(e, W, H)
        if w < 1 or h < 1:
            continue
        if e.get("sprite"):
            p = os.path.join(sprites_dir, e["sprite"])
            if not os.path.exists(p):
                missing.append(e["sprite"])
                continue
            s = Image.open(p).convert("RGBA").resize((round(w), round(h)), Image.LANCZOS)
        else:
            s = Image.new("RGBA", (round(w), round(h)), (255, 255, 255, 255))
        if e.get("color"):
            c = hex_rgba(e["color"])
            tint = Image.new("RGBA", s.size, c)
            s = ImageChops.multiply(s, tint)
        if e.get("rot"):
            s = s.rotate(e["rot"], resample=Image.BICUBIC, expand=True)
            x += (round(w) - s.width) / 2
            y += (round(h) - s.height) / 2
        im.alpha_composite(s, (round(x), round(y)))
    return im, missing


def cmd_simulate(a):
    W, H = a.canvas
    bg = hex_rgba(a.bg)
    layout = json.load(open(a.layout, encoding="utf-8"))
    sim, missing = compose(layout, a.sprites, W, H, bg)
    rect = [float(v) for v in a.mock_rect.split(",")] if a.mock_rect else None
    mock = load_mock(a.mock, W, H, rect, bg)
    out = Image.new("RGBA", (W * 3, H), (0, 0, 0, 255))
    out.paste(sim, (0, 0))
    out.paste(mock, (W, 0))
    out.paste(Image.blend(sim, mock, 0.5), (W * 2, 0))
    if a.max_width and out.width > a.max_width:
        k = a.max_width / out.width
        out = out.resize((a.max_width, round(out.height * k)), Image.LANCZOS)
    out.save(a.out)
    return {"out": a.out, "panels": ["simulated", "mock", "overlay"], "missing": missing}


# ---------------------------------------------------------------- compare
def gray(im):
    return im.convert("L")


def ssim_mae(a, b):
    """SSIM on luma (8x8 box windows) and mean absolute RGB error (0-255)."""
    if np is None:
        diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        hist = diff.histogram()
        n = a.width * a.height * 3
        mae = sum(i * c for i, c in enumerate(hist[0:256]) ) + sum(i * c for i, c in enumerate(hist[256:512])) + sum(i * c for i, c in enumerate(hist[512:768]))
        return None, mae / n
    A = np.asarray(gray(a), dtype=np.float64)
    B = np.asarray(gray(b), dtype=np.float64)
    mae = float(np.abs(np.asarray(a.convert("RGB"), dtype=np.float64) - np.asarray(b.convert("RGB"), dtype=np.float64)).mean())
    k = 8
    h, w = (A.shape[0] // k) * k, (A.shape[1] // k) * k
    if h == 0 or w == 0:
        return 1.0 if mae == 0 else 0.0, mae

    def blocks(X):
        return X[:h, :w].reshape(h // k, k, w // k, k)

    a_, b_ = blocks(A), blocks(B)
    mu_a, mu_b = a_.mean(axis=(1, 3)), b_.mean(axis=(1, 3))
    va, vb = a_.var(axis=(1, 3)), b_.var(axis=(1, 3))
    cov = ((a_ - mu_a[:, None, :, None]) * (b_ - mu_b[:, None, :, None])).mean(axis=(1, 3))
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    s = ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / ((mu_a ** 2 + mu_b ** 2 + c1) * (va + vb + c2))
    return float(s.mean()), mae


def best_offset(render, mock, box, search):
    """Shift of the render's element (dx, dy, document px) that best matches the mock; MAE score."""
    x, y, w, h = [round(v) for v in box]
    ref = mock.crop((x, y, x + w, y + h)).convert("RGB")
    best = (0, 0, float("inf"))
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            c = render.crop((x + dx, y + dy, x + dx + w, y + dy + h)).convert("RGB")
            _, m = ssim_mae(c, ref) if np is None else (None, float(np.abs(np.asarray(c, dtype=np.int16) - np.asarray(ref, dtype=np.int16)).mean()))
            if m < best[2]:
                best = (dx, dy, m)
    return best


def cmd_compare(a):
    W, H = a.canvas
    render = Image.open(a.render).convert("RGBA")
    if render.size != (W, H):
        render = render.resize((W, H), Image.LANCZOS)
    rect = [float(v) for v in a.mock_rect.split(",")] if a.mock_rect else None
    mock = load_mock(a.mock, W, H, rect, render.getpixel((1, 1)))
    os.makedirs(a.out, exist_ok=True)
    Image.blend(render, mock, 0.5).save(os.path.join(a.out, "overlay.png"))
    diff = ImageChops.difference(render.convert("RGB"), mock.convert("RGB")).convert("L")
    diff = diff.point(lambda v: min(255, v * 4))
    heat = Image.merge("RGB", (diff, Image.new("L", diff.size, 0), Image.new("L", diff.size, 0)))
    heat.save(os.path.join(a.out, "diffmap.png"))
    s, m = ssim_mae(render, mock)
    res = {"global": {"ssim": None if s is None else round(s, 4), "mae": round(m, 2), "pass": s is not None and s >= 0.97},
           "overlay": os.path.join(a.out, "overlay.png"), "diffmap": os.path.join(a.out, "diffmap.png"), "elements": []}
    if a.elements:
        inplace = 0
        for e in json.load(open(a.elements, encoding="utf-8")):
            box = doc_rect(e, W, H)
            x, y, w, h = [round(v) for v in box]
            es, em = ssim_mae(render.crop((x, y, x + w, y + h)), mock.crop((x, y, x + w, y + h)))
            dx, dy, bm = best_offset(render, mock, box, a.search)
            ok = abs(dx) <= 1 and abs(dy) <= 1
            inplace += ok
            # render shifted by (dx, dy) matches best: move the node by (-dx, +dy) in anchoredPosition terms
            res["elements"].append({"name": e["name"], "ssim": None if es is None else round(es, 4), "mae": round(em, 2),
                                    "offset": [dx, dy], "inPlace": ok,
                                    "fix": None if ok else {"anchoredPosition": [e["x"] - dx, e["y"] + dy]}})
        res["inPlace"] = "%d/%d" % (inplace, len(res["elements"]))
    with open(os.path.join(a.out, "compare.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("grid")
    g.add_argument("--mock", required=True)
    g.add_argument("--step", type=int, default=40)
    g.add_argument("--zoom", type=int, default=2)
    g.add_argument("--out", required=True)
    s = sub.add_parser("simulate")
    s.add_argument("--layout", required=True)
    s.add_argument("--sprites", required=True)
    s.add_argument("--mock", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--canvas", type=size_arg, default=(1125, 2436))
    s.add_argument("--bg", default="#46286E")
    s.add_argument("--mock-rect")
    s.add_argument("--max-width", type=int, default=2400)
    c = sub.add_parser("compare")
    c.add_argument("--render", required=True)
    c.add_argument("--mock", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--elements")
    c.add_argument("--canvas", type=size_arg, default=(1125, 2436))
    c.add_argument("--mock-rect")
    c.add_argument("--search", type=int, default=4)
    a = p.parse_args()
    try:
        res = {"grid": cmd_grid, "simulate": cmd_simulate, "compare": cmd_compare}[a.cmd](a)
    except Exception as ex:  # one JSON line either way
        print(json.dumps({"error": str(ex)}))
        sys.exit(1)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
