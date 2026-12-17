# Анализ STEP-модели платы или модуля: размеры платы, толщина слоёв, высокие детали (разъёмы, кнопки).
# Использование: python scripts/step_analyze.py <файл.step>
# Требуется: pip install cadquery. Результат - печать в консоль (для расчёта вырезов корпуса).
import sys

import cadquery as cq

PATH = sys.argv[1]
MIN_H = 2.0       # показывать детали выше, мм
MAX_FOOT = 400.0  # и с площадью основания не больше, мм2

w = cq.importers.importStep(PATH)
whole = w.val().BoundingBox()
print("модель: x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f" % (whole.xmin, whole.xmax, whole.ymin, whole.ymax, whole.zmin, whole.zmax))

# толщины: самая большая плоская деталь = плата/стекло
flat = []
rows = []
for s in w.solids().vals():
    b = s.BoundingBox()
    dx, dy, dz = b.xlen, b.ylen, b.zlen
    if dx * dy > 1500 and dz < 3:
        flat.append((dx * dy, b.zmin, b.zmax, dx, dy))
    if dz >= MIN_H and dx * dy <= MAX_FOOT:
        rows.append((b.zmax, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin))

print("\nбольшие плоские слои (площадь, z-min, z-max, x, y):")
for a, z0, z1, dx, dy in sorted(flat, reverse=True)[:8]:
    print("  %7.0f  z %.2f..%.2f  %.1f x %.1f" % (a, z0, z1, dx, dy))

print("\nвысокие детали (z-max, x-min..x-max, y-min..y-max, z-min):")
for r in sorted(rows, reverse=True)[:40]:
    print("  z %.2f..%.2f  x %.2f..%.2f  y %.2f..%.2f" % (r[5], r[0], r[1], r[2], r[3], r[4]))
