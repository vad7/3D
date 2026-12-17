# Чертёж слоёв G-кода (.plgx Picaso Polygon X): линии экструзии выбранных слоёв, по типам.
#   python scripts/gcode_layer_plot.py <файл> <слой>[,<слой>...] [x0 x1 y0 y1]   -> work/gcode_layer.png
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 else os.getcwd()
OUT = os.path.join(ROOT, "work", "gcode_layer.png")
WORD = re.compile(r"([XYE])(-?\d+\.?\d*)")
COLORS = {"WALL-OUTER": "tab:red", "WALL-INNER": "tab:orange", "SKIN": "tab:blue", "FILL": "tab:green"}  # цвет типа линии
PANEL_IN = 7            # размер одного чертежа, дюймы
LINE_W = 0.33           # ширина линии, для подписи, мм


def read(path, want):
    """Отрезки экструзии выбранных слоёв: {слой: [(тип, x0, y0, x1, y1)]}."""
    out = {n: [] for n in want}
    layer, typ, x, y, e_prev = -1, None, 0.0, 0.0, 0.0
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith(";LAYER:"):
            layer = int(line[7:])
        elif line.startswith(";TYPE:"):
            typ = line[6:].strip()
        elif line.startswith("G92"):
            e_prev = 0.0
        elif line.startswith(("G0", "G1")):
            w = {k: float(v) for k, v in WORD.findall(line.split(";")[0])}
            nx, ny, e = w.get("X", x), w.get("Y", y), w.get("E")
            if e is not None:
                if e > e_prev and line.startswith("G1") and layer in out:
                    out[layer].append((typ, x, y, nx, ny))
                e_prev = e
            x, y = nx, ny
    return out


def main():
    want = [int(n) for n in sys.argv[2].split(",")]
    box = [float(v) for v in sys.argv[3:7]] if len(sys.argv) >= 7 else None
    data = read(sys.argv[1], want)
    fig, axes = plt.subplots(1, len(want), figsize=(PANEL_IN * len(want), PANEL_IN), squeeze=False)
    for ax, n in zip(axes[0], want):
        for typ, x0, y0, x1, y1 in data[n]:
            ax.plot((x0, x1), (y0, y1), color=COLORS.get(typ, "gray"), lw=0.6)
        ax.set_aspect("equal")
        ax.set_title("слой %d (линия %.2f мм): %d отрезков" % (n, LINE_W, len(data[n])))
        ax.grid(True, lw=0.2)
        if box:
            ax.set_xlim(box[0], box[1])
            ax.set_ylim(box[2], box[3])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=110, bbox_inches="tight")
    print(OUT)


if __name__ == "__main__":
    main()
