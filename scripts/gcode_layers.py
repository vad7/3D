# Анализ G-кода слайсера по слоям (Picaso Polygon X: файл .plgx - текстовый G-код с заголовком).
# Для каждого слоя - габарит наружного периметра (;TYPE:WALL-OUTER) и его изменение относительно предыдущего слоя:
# так видно, сдвигает ли слайсер стенку (а не принтер теряет шаги).
#   python scripts/gcode_layers.py задача/<деталь>.plgx            - слои, где габарит меняется больше порога
#   python scripts/gcode_layers.py задача/<деталь>.plgx --all      - все слои
#   python scripts/gcode_layers.py <файл> --corner X Y R             - точки периметра в радиусе R от (X, Y) по слоям
import re
import sys

STEP_REPORT = 0.05      # мм: показывать слои, где габарит изменился больше этого
WORD = re.compile(r"([XYZE])(-?\d+\.?\d*)")


def layers(path):
    """Слои: список (номер, z, [(x, y) точки экструзии наружного периметра])."""
    out, cur, typ, x, y, e_prev = [], None, None, 0.0, 0.0, 0.0
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith(";LAYER:"):
            cur = [int(line[7:]), None, []]
            out.append(cur)
            continue
        if line.startswith(";TYPE:"):
            typ = line[6:].strip()
            continue
        if line.startswith("M532") and cur is not None:
            m = re.search(r"Z(-?\d+\.?\d*)", line)
            if m:
                cur[1] = float(m.group(1))
            continue
        if not (line.startswith("G0") or line.startswith("G1")):
            if line.startswith("G92"):
                e_prev = 0.0
            continue
        w = dict((k, float(v)) for k, v in WORD.findall(line.split(";")[0]))
        nx, ny = w.get("X", x), w.get("Y", y)
        e = w.get("E")
        extr = e is not None and e > e_prev and line.startswith("G1")
        if e is not None:
            e_prev = e
        if extr and typ == "WALL-OUTER" and cur is not None:
            if not cur[2]:
                cur[2].append((x, y))
            cur[2].append((nx, ny))
        x, y = nx, ny
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit("python scripts/gcode_layers.py <файл.plgx | .gcode> [--all] [--corner X Y R]")
    path = sys.argv[1]
    ls = layers(path)
    if "--corner" in sys.argv:
        i = sys.argv.index("--corner")
        cx, cy, r = (float(v) for v in sys.argv[i + 1:i + 4])
        for n, z, pts in ls:
            near = [(px, py) for px, py in pts if (px - cx) ** 2 + (py - cy) ** 2 <= r * r]
            if near:
                print("L%3d Z%6.2f  X %.3f..%.3f  Y %.3f..%.3f  (%d точек)" % (
                    n, z or 0, min(p[0] for p in near), max(p[0] for p in near),
                    min(p[1] for p in near), max(p[1] for p in near), len(near)))
        return
    show_all = "--all" in sys.argv
    prev = None
    for n, z, pts in ls:
        if not pts:
            continue
        bb = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
        d = [b - a for a, b in zip(prev, bb)] if prev else [0, 0, 0, 0]
        if show_all or max(abs(v) for v in d) > STEP_REPORT:
            print("L%3d Z%6.2f  X %.3f..%.3f  Y %.3f..%.3f   dX %+.3f/%+.3f  dY %+.3f/%+.3f"
                  % (n, z or 0, bb[0], bb[1], bb[2], bb[3], d[0], d[1], d[2], d[3]))
        prev = bb


if __name__ == "__main__":
    main()
