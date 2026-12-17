# Временная ножка-чехол на металлический круглый пруток Ø5 мм (PETG).
# Запуск: python rod_foot/rod_foot.py -> rod_foot/rod_foot.stl (дном на стол, без поддержек)
import os
import sys

import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import stl_overhang  # noqa: E402

OUT_STL = os.path.join(ROOT, "rod_foot", "rod_foot.stl")   # файл для печати

ROD_D = 5.0             # пруток, мм (задал пользователь)
HOLE_D = 5.3            # отверстие в модели, мм: печатное выходит меньше; Ø6 в отверстии 6,3 сидел очень плотно
H = 7.0                 # высота чехла, мм (задал пользователь)
BOTTOM_T = 2.0          # дно, мм (задал пользователь)
WALL_T = 2.0            # стенка, мм (задал пользователь)
ENTRY_CH = 0.5          # фаска на входе отверстия, мм: пруток легче заходит


def main():
    outer_d = HOLE_D + 2 * WALL_T
    foot = cq.Workplane("XY").circle(outer_d / 2).extrude(H)
    foot = foot.cut(cq.Workplane("XY").workplane(offset=BOTTOM_T).circle(HOLE_D / 2).extrude(H))
    foot = foot.faces(">Z").edges("not %LINE").edges(cq.selectors.RadiusNthSelector(0)).chamfer(ENTRY_CH)
    bb = foot.val().BoundingBox()
    print("наружный Ø%.1f, высота %.1f, отверстие Ø%.1f глубиной %.1f мм" % (bb.xlen, bb.zlen, HOLE_D, H - BOTTOM_T))
    cq.exporters.export(foot, OUT_STL, tolerance=0.01, angularTolerance=0.1)
    print("STL:", OUT_STL)
    print("нависания:", stl_overhang.overhangs(OUT_STL))


if __name__ == "__main__":
    main()
