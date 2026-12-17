"""Цельный обхват трубки с четырьмя направляющими для стяжек, PETG.

В сборке трубка и прорези направлены вдоль X. В STL эта ось вертикальна:
обхват ставится на торец и печатается одним телом.

Запуск: python brine_tube_tie_holder_solid/brine_tube_tie_holder_solid.py
"""

from pathlib import Path

import cadquery as cq

# Размеры в миллиметрах.
CLAMP_LENGTH = 15.0         # длина обхвата вдоль трубки
TUBE_BORE_DIAMETER = 16.0   # диаметр проходного отверстия под трубку Ø15 мм
BODY_WIDTH = 36.0           # наружный размер поперёк боковых прорезей
BODY_HEIGHT = 31.0          # наружный размер между верхним и нижним торцами сечения
PROFILE_CORNER_R = 2.0      # скругление наружных углов поперечного сечения
SLOT_CENTER_Y = 12.5        # от оси трубки до оси прорези, раньше было 14,5 мм
SLOT_EDGE_MARGIN = 2.0      # отступ прорези от верхнего или нижнего края обхвата
SLOT_WIDTH = 5.5            # высота прорези, под ленту шириной до 5 мм
SLOT_THICKNESS = 2.5        # поперечный размер под толщину ленты


def build_holder():
    """Вернуть цельный держатель в рабочей ориентации."""
    slot_center_z = BODY_HEIGHT / 2 - SLOT_EDGE_MARGIN - SLOT_WIDTH / 2
    body = (
        cq.Workplane("XY").box(CLAMP_LENGTH, BODY_WIDTH, BODY_HEIGHT)
        .edges("|X").fillet(PROFILE_CORNER_R)
    )
    openings = (
        cq.Workplane("YZ", origin=(-CLAMP_LENGTH / 2, 0, 0))
        .circle(TUBE_BORE_DIAMETER / 2)
        .pushPoints([
            (-SLOT_CENTER_Y, -slot_center_z), (-SLOT_CENTER_Y, slot_center_z),
            (SLOT_CENTER_Y, -slot_center_z), (SLOT_CENTER_Y, slot_center_z),
        ])
        .rect(SLOT_THICKNESS, SLOT_WIDTH)
        .extrude(CLAMP_LENGTH)
    )
    return body.cut(openings)


def main():
    holder = build_holder()
    if holder.solids().size() != 1 or not holder.val().isValid():
        raise ValueError("Обхват должен быть одним корректным твёрдым телом.")

    output = Path(__file__).with_suffix("")
    cq.exporters.export(holder, str(output.with_suffix(".step")))
    print_orientation = holder.rotate((0, 0, 0), (0, 1, 0), -90).translate(
        (0, 0, CLAMP_LENGTH / 2)
    )
    cq.exporters.export(
        print_orientation, str(output.with_suffix(".stl")), tolerance=0.005, angularTolerance=0.08
    )


if __name__ == "__main__":
    main()
