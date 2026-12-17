# Временная заглушка разъёма 220 В фитолампы: овальный вкладыш в гнездо 15 × 7,3 × 9 мм + фланец снаружи.
# Запуск: python socket_plug/socket_plug.py -> socket_plug/socket_plug.stl (фланцем на стол, без поддержек)
import os
import sys

import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import stl_overhang  # noqa: E402

OUT_STL = os.path.join(ROOT, "socket_plug", "socket_plug.stl")   # файл для печати

SOCKET_L = 15.0         # гнездо, длина овала, мм (данные продавца, без компенсации - задал пользователь)
SOCKET_W = 7.3          # гнездо, ширина овала, мм (данные продавца)
SOCKET_DEPTH = 9.0      # гнездо, глубина, мм (данные продавца)
INSERT_SHORT = 0.5      # вкладыш короче глубины гнезда, мм: фланец садится на лицо, а не торец на дно
PIN_PITCH = 7.8         # между осями штырьков, мм - ОЦЕНКА по фото (масштаб по длине овала)
PIN_HOLE_D = 4.4        # отверстие под штырёк, мм: утолщение у основания ~2,8 по фото + запас 0,8 на сторону (1,5 и 1,0 - велико, пользователь)
FLANGE_OVER = 1.5       # фланец шире овала на сторону, мм
FLANGE_T = 2.0          # толщина фланца, мм
ENTRY_CH = 0.5          # фаска на конце вкладыша, мм: легче заходит в гнездо
KEY_GROOVE_R = 1.0      # полукруглый паз по центру одной длинной стороны вкладыша, радиус = глубина, мм: под шип
                        # в гнезде у некоторых разъёмов (пользователь)
KEY_EDGE_R = 0.3        # скругление кромок паза, мм (пользователь: «немного»)


def stadium(length, width, height, z0=0.0):
    """Овал (прямоугольник с полукруглыми концами) вдоль X, от z0 вверх на height."""
    return cq.Workplane("XY").workplane(offset=z0).slot2D(length, width).extrude(height)


def main():
    insert_h = SOCKET_DEPTH - INSERT_SHORT
    plug = stadium(SOCKET_L + 2 * FLANGE_OVER, SOCKET_W + 2 * FLANGE_OVER, FLANGE_T)
    insert = stadium(SOCKET_L, SOCKET_W, insert_h, FLANGE_T).faces(">Z").edges().chamfer(ENTRY_CH)
    plug = plug.union(insert)
    holes = (cq.Workplane("XY").workplane(offset=FLANGE_T).pushPoints([(-PIN_PITCH / 2, 0), (PIN_PITCH / 2, 0)])
             .circle(PIN_HOLE_D / 2).extrude(insert_h + 1))
    groove = (cq.Workplane("XY").workplane(offset=FLANGE_T).center(0, SOCKET_W / 2)
              .circle(KEY_GROOVE_R).extrude(insert_h + 1))
    plug = plug.cut(holes).cut(groove)
    plug = plug.edges(cq.selectors.BoxSelector((-KEY_GROOVE_R - 0.1, SOCKET_W / 2 - 0.1, FLANGE_T - 0.1),
                                                (KEY_GROOVE_R + 0.1, SOCKET_W / 2 + 0.1, FLANGE_T + insert_h + 0.1))
                      ).edges("|Z").fillet(KEY_EDGE_R)
    bb = plug.val().BoundingBox()
    print("габарит %.1f × %.1f × %.1f мм; вкладыш %.1f × %.1f × %.1f; отверстия Ø%.1f через %.1f, глубина %.1f"
          % (bb.xlen, bb.ylen, bb.zlen, SOCKET_L, SOCKET_W, insert_h, PIN_HOLE_D, PIN_PITCH, insert_h))
    print("стенка у торца овала %.2f, у боков %.2f мм"
          % (SOCKET_L / 2 - PIN_PITCH / 2 - PIN_HOLE_D / 2, (SOCKET_W - PIN_HOLE_D) / 2))
    cq.exporters.export(plug, OUT_STL, tolerance=0.01, angularTolerance=0.1)
    print("STL:", OUT_STL)
    print("нависания:", stl_overhang.overhangs(OUT_STL))


if __name__ == "__main__":
    main()
