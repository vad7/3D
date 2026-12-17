# Статистика G-кода (.plgx Picaso Polygon X): температуры, обдув, скорости, откаты и места начала линий по слоям.
#   python scripts/gcode_stats.py <файл>
import re
import sys
from collections import Counter

WORD = re.compile(r"([XYZEFS])(-?\d+\.?\d*)")
EDGE_MM = 2.0           # полоса у края детали по X, в которой начало линии считается «у торца», мм


def main():
    x, y, e, f = 0.0, 0.0, 0.0, 0.0
    layer, z = -1, 0.0
    bbox_x = []
    rows = {}           # слой -> счётчики
    speeds = Counter()  # (тип, F мм/мин) -> длина линии, мм
    retr = Counter()    # длина отката, мм -> количество
    starts = []         # (слой, x, y) начала экструзии после возврата
    typ = None
    prime = False
    with open(sys.argv[1], encoding="utf-8", errors="replace") as src:
        for raw in src:
            line = raw.strip()
            if line.startswith(";LAYER:"):
                layer = int(line[7:])
                rows[layer] = Counter()
                continue
            if line.startswith(";TYPE:"):
                typ = line[6:]
                continue
            if line.startswith(";"):
                continue
            code = line.split(";")[0].split()
            if not code:
                continue
            w = {k: float(v) for k, v in WORD.findall(line.split(";")[0])}
            if code[0] in ("M104", "M109", "M140", "M190", "M106", "M107", "M141", "M221", "M220"):
                print("L%d %s" % (layer, line))
            if code[0] == "M532":
                z = w.get("Z", z)
                if layer in rows:
                    rows[layer]["z"] = z
            if code[0] == "G92":
                e = w.get("E", 0.0)
            elif code[0] == "G10" and "E" in w:
                retr[round(e - w["E"], 3)] += 1
                e = w["E"]
                if layer in rows:
                    rows[layer]["retr"] += 1
            elif code[0] == "G10" and "Z" in w:
                if layer in rows:
                    rows[layer]["hop"] += 1
            elif code[0] == "G11" and "E" in w:
                e = w["E"]
                prime = True
            elif code[0] in ("G0", "G1"):
                f = w.get("F", f)
                nx, ny = w.get("X", x), w.get("Y", y)
                dist = ((nx - x) ** 2 + (ny - y) ** 2) ** 0.5
                if code[0] == "G1" and "E" in w and w["E"] > e:
                    if prime:
                        starts.append((layer, x, y))
                        prime = False
                    speeds[(typ, f)] += dist
                    bbox_x += [x, nx]
                    if layer in rows:
                        rows[layer]["ext_mm"] += dist
                        rows[layer]["time_s"] += dist / f * 60
                    e = w["E"]
                elif layer in rows:
                    rows[layer]["trav_mm"] += dist
                    rows[layer]["time_s"] += dist / max(f, 1) * 60
                    if code[0] == "G0":
                        rows[layer]["trav_n"] += 1
                x, y = nx, ny
    x0, x1 = min(bbox_x), max(bbox_x)
    print("\nслой: Z, экструзия мм, холостые ходы (шт, мм), откаты, время с")
    for n, r in sorted(rows.items()):
        print("%2d Z%.2f  %7.0f  %4d %6.0f  %4d  %5.0f" % (n, r["z"], r["ext_mm"], r["trav_n"], r["trav_mm"], r["retr"], r["time_s"]))
    print("\nоткаты, длина мм: количество:", dict(retr))
    print("скорости, тип и мм/с: длина мм")
    for (t, sp), mm in sorted(speeds.items(), key=lambda kv: -kv[1]):
        print("  %-16s %5.0f  %8.0f" % (t, sp / 60, mm))
    near0 = sum(1 for _, sx, _ in starts if sx - x0 < EDGE_MM)
    near1 = sum(1 for _, sx, _ in starts if x1 - sx < EDGE_MM)
    print("\nначала линий после возврата: всего %d; у торца X=%.1f: %d; у торца X=%.1f: %d; в середине: %d" % (
        len(starts), x0, near0, x1, near1, len(starts) - near0 - near1))


if __name__ == "__main__":
    main()
