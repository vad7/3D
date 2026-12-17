# Анализ G-code печати: участки экструзии без опоры (над пустотой предыдущего слоя) - откуда «нити» и провисания.
#   python scripts/gcode_overhang.py <файл.gcode|.plgx> [слоёв=10] [порог_мм=0.25]
# Для каждого из первых N слоёв: длина экструзии, у которой ближайшая линия предыдущего слоя дальше порога
# (половина ширины линии - опоры нет). Картинка work/gcode_overhang.png: серым - слой 0, цветом - участки без опоры
# по слоям. Понимает абсолютную экструзию (M82), G0/G1, G92 E, ;LAYER:n; ретракт прошивкой (G10/G11) не мешает.
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 else os.getcwd()
OUT = os.path.join(ROOT, "work", "gcode_overhang.png")
STEP_MM = 0.3            # шаг точек на отрезке при проверке опоры, мм
CELL_MM = 0.5            # ячейка сетки поиска ближайших линий, мм
WORD = re.compile(r"([XYZEF])(-?\d+\.?\d*)")


def parse(path, max_layers):
    layers, cur, layer = [], [], -1
    x = y = e = 0.0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith(";LAYER:"):
                if layer >= 0:
                    layers.append(cur)
                layer += 1
                cur = []
                if layer >= max_layers:
                    break
                continue
            s = line.split(";", 1)[0].strip()
            if not s:
                continue
            if s.startswith("G92"):
                m = dict(WORD.findall(s))
                if "E" in m:
                    e = float(m["E"])
                continue
            if not (s.startswith("G0") or s.startswith("G1")) or s.startswith("G10") or s.startswith("G11"):
                continue
            m = dict(WORD.findall(s))
            nx, ny = float(m.get("X", x)), float(m.get("Y", y))
            ne = float(m.get("E", e))
            if layer >= 0 and ne > e + 1e-5 and (nx != x or ny != y):
                cur.append((x, y, nx, ny))
            x, y, e = nx, ny, ne
    if layer >= 0 and cur and len(layers) < max_layers:
        layers.append(cur)
    return layers


def grid(segs):
    g = {}
    for s in segs:
        for px, py in points(s):
            g.setdefault((int(px // CELL_MM), int(py // CELL_MM)), []).append((px, py))
    return g


def points(s):
    x0, y0, x1, y1 = s
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / STEP_MM))
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def near(g, px, py, lim):
    cx, cy = int(px // CELL_MM), int(py // CELL_MM)
    r = int(lim // CELL_MM) + 1
    for i in range(cx - r, cx + r + 1):
        for j in range(cy - r, cy + r + 1):
            for qx, qy in g.get((i, j), ()):
                if (qx - px) ** 2 + (qy - py) ** 2 <= lim * lim:
                    return True
    return False


def main():
    path = sys.argv[1]
    nl = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    lim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
    layers = parse(path, nl)
    bad = []
    for k in range(1, len(layers)):
        g = grid(layers[k - 1])
        pts = [p for s in layers[k] for p in points(s) if not near(g, p[0], p[1], lim)]
        bad.append(pts)
        print("слой %2d: точек без опоры %5d (~%.0f мм линии)" % (k, len(pts), len(pts) * STEP_MM))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, a = plt.subplots(figsize=(12, 12))
    for s in layers[0]:
        a.plot([s[0], s[2]], [s[1], s[3]], c="0.85", lw=0.3)
    cm = plt.get_cmap("plasma")
    for k, pts in enumerate(bad, 1):
        if pts:
            a.scatter([p[0] for p in pts], [p[1] for p in pts], s=2, color=cm(k / max(1, len(bad))), label="слой %d" % k)
    a.set_aspect("equal")
    a.legend(markerscale=5, fontsize=8)
    a.set_title("%s: экструзия без опоры (дальше %.2f мм от линий слоя ниже)" % (os.path.basename(path), lim))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=90, bbox_inches="tight")
    print(OUT)


if __name__ == "__main__":
    main()
