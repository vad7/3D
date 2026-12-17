"""Держатель колонны в солевом баке, PETG.

В сборке кольцо лежит в XY, верх держателя на Z=0, защёлка свисает вниз.
Ось X направлена от центра кольца к защёлке. Паз сквозной вдоль X
в пределах выступа. STL развёрнут верхней стороной кольца на стол.

Запуск: python brine_column_holder/brine_column_holder.py
"""

from pathlib import Path

import cadquery as cq

# Размеры в миллиметрах.
COLUMN_DIAMETER = 92.0       # диаметр прохода под колонну (пользователь)
CLIP_OFFSET_X = 105.0        # от дальнего края кольца до ближней стенки выступа (вид A)
CLIP_SLOT_WIDTH = 15.0       # ширина параллельных стенок паза (вид B)
RING_WALL = 4.0              # радиальная толщина стенки, оценка по эскизу
RING_HEIGHT = 23.0           # высота кольца и перемычки, оценка по эскизу
CLIP_DROP = 24.0             # выступ защёлки ниже кольца, оценка по эскизу
CLIP_LENGTH = 30.0           # длина выступа вдоль X, оценка по виду A
CLIP_WIDTH = 28.0            # наружная ширина защёлки вдоль Y, оценка по виду B
SLOT_TOP_DEPTH = 13.0        # от верха кольца до вершины паза, оценка по виду B
SLOT_MOUTH_WIDTH = 8.0       # ширина суженного входа, оценка по виду B
SLOT_TAPER_HEIGHT = 6.0      # высота скосов у входа, оценка по виду B


def build_holder():
    """Кольцо со сквозным проходом и боковой защёлкой в рабочем положении."""
    bore_radius = COLUMN_DIAMETER / 2
    ring_radius = bore_radius + RING_WALL
    clip_near_x = CLIP_OFFSET_X - ring_radius
    clip_far_x = clip_near_x + CLIP_LENGTH
    bottom_z = -RING_HEIGHT - CLIP_DROP

    ring = cq.Workplane("XY").circle(ring_radius).extrude(-RING_HEIGHT)
    bridge = cq.Workplane("XY").box(
        clip_far_x, CLIP_WIDTH, RING_HEIGHT, centered=(False, True, False)
    ).translate((0, 0, -RING_HEIGHT))
    clip = cq.Workplane("XY").box(
        CLIP_LENGTH, CLIP_WIDTH, CLIP_DROP, centered=(False, True, False)
    ).translate((clip_near_x, 0, bottom_z))
    bore = cq.Workplane("XY").circle(bore_radius).extrude(-RING_HEIGHT)

    # Вид B: полукруглый верх, параллельные стенки и сужение у входа.
    slot_half = CLIP_SLOT_WIDTH / 2
    mouth_half = SLOT_MOUTH_WIDTH / 2
    slot_top_z = -SLOT_TOP_DEPTH
    arc_center_z = slot_top_z - slot_half
    taper_z = bottom_z + SLOT_TAPER_HEIGHT
    slot = (
        cq.Workplane("YZ", origin=(clip_near_x, 0, 0))
        .moveTo(-mouth_half, bottom_z)
        .lineTo(-slot_half, taper_z)
        .lineTo(-slot_half, arc_center_z)
        .threePointArc((0, slot_top_z), (slot_half, arc_center_z))
        .lineTo(slot_half, taper_z)
        .lineTo(mouth_half, bottom_z)
        .close().extrude(CLIP_LENGTH)
    )
    return ring.union(bridge).union(clip).cut(bore).cut(slot)


def main():
    holder = build_holder()
    if holder.solids().size() != 1 or not holder.val().isValid():
        raise ValueError("Держатель должен быть одним корректным твёрдым телом.")

    output = Path(__file__).with_suffix("")
    cq.exporters.export(holder, str(output.with_suffix(".step")))
    print_orientation = holder.rotate((0, 0, 0), (1, 0, 0), 180)
    cq.exporters.export(
        print_orientation, str(output.with_suffix(".stl")), tolerance=0.01, angularTolerance=0.1
    )


if __name__ == "__main__":
    main()
