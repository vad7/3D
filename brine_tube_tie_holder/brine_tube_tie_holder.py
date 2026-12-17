"""Разъёмный держатель трубки с направляющими для стяжек, PETG.

Ось трубки и прорезей направлена вдоль X. Верхняя стяжка проходит через
две верхние прорези, нижняя через две нижние. На дальнем от колонны
торце лента огибает обхват снаружи, на ближнем торце охватывает колонну.

Запуск: python brine_tube_tie_holder/brine_tube_tie_holder.py
STEP содержит сборку, два STL подготовлены для печати по отдельности.
"""

from pathlib import Path

import cadquery as cq

# Размеры в миллиметрах.
CLAMP_LENGTH = 22.0         # длина обхвата вдоль трубки (пользователь)
TUBE_DIAMETER = 15.0        # наружный диаметр трубки (пользователь)
TUBE_DIAMETER_GAP = 0.2     # диаметральный зазор для сборки
BODY_HALF_WIDTH = 18.0      # от оси трубки до боковых поверхностей корпуса
HALF_HEIGHT = 15.5          # высота каждой половинки от плоскости разъёма
PLAN_CORNER_R = 2.0         # радиус наружных углов в плане
SLOT_CENTER_Y = 14.5        # от оси трубки до оси боковой прорези
SLOT_OUTER_Z = 14.0         # от плоскости разъёма до наружного края прорези
SLOT_WIDTH = 5.5            # высота прямоугольной части под ширину ленты
SLOT_THICKNESS = 2.5        # поперечный размер под толщину ленты
SLOT_ROOF_HEIGHT = 1.5      # высота двускатного свода для печати без поддержек
SNAP_WIDTH = 7.0            # ширина язычка вдоль X
SNAP_ARM_THICKNESS = 2.0    # толщина пружинного язычка поперёк изгиба
SNAP_ARM_GAP = 0.25         # зазор между язычком и выступом
SNAP_BUMP = 1.2             # выступ от боковой поверхности корпуса
PROFILE_EMBED = 1.0         # заход профилей защёлок в тело для объединения


def paired_profile(profile, length, start_x):
    """Выдавить профиль YZ вдоль X и отразить его на вторую сторону."""
    side = (
        cq.Workplane("YZ", origin=(start_x, 0, 0))
        .polyline(profile).close().extrude(length)
    )
    return side.mirror("XZ", union=True)


def build_holder():
    """Верхняя и нижняя половинки в рабочем положении."""
    side_y = BODY_HALF_WIDTH
    inner_y = side_y - PROFILE_EMBED
    bottom_z = -HALF_HEIGHT
    tool_length = CLAMP_LENGTH + 2 * PROFILE_EMBED
    tool_start_x = -tool_length / 2
    tube_radius = (TUBE_DIAMETER + TUBE_DIAMETER_GAP) / 2
    tube = (
        cq.Workplane("YZ", origin=(tool_start_x, 0, 0))
        .circle(tube_radius).extrude(tool_length)
    )
    body = (
        cq.Workplane("XY")
        .box(CLAMP_LENGTH, 2 * side_y, HALF_HEIGHT, centered=(True, True, False))
        .edges("|Z").fillet(PLAN_CORNER_R)
    )

    # Лента огибает торец выше трубки. Свод остаётся за пределами прохода ленты.
    slot_left = SLOT_CENTER_Y - SLOT_THICKNESS / 2
    slot_right = SLOT_CENTER_Y + SLOT_THICKNESS / 2
    slot_inner_z = SLOT_OUTER_Z - SLOT_WIDTH
    upper_slots = paired_profile([
        (slot_left, SLOT_OUTER_Z), (slot_right, SLOT_OUTER_Z),
        (slot_right, slot_inner_z), (SLOT_CENTER_Y, slot_inner_z - SLOT_ROOF_HEIGHT),
        (slot_left, slot_inner_z),
    ], tool_length, tool_start_x)
    upper = body.cut(upper_slots).cut(tube)
    lower = upper.mirror("XY")

    # Пара наклонных выступов удерживает разъём, язычки доступны снаружи.
    bump_y = side_y + SNAP_BUMP
    arm_inner_y = bump_y + SNAP_ARM_GAP
    arm_outer_y = arm_inner_y + SNAP_ARM_THICKNESS
    nose_y = side_y + 0.3
    catch_width = SNAP_WIDTH + 2 * SNAP_ARM_GAP
    catches = paired_profile([
        (inner_y, 0.9), (side_y, 0.9),
        (bump_y, 2.25), (bump_y, 3.0),
        (side_y, 4.4), (inner_y, 4.4),
    ], catch_width, -catch_width / 2)
    arms = paired_profile([
        (inner_y, bottom_z), (arm_outer_y, bottom_z),
        (arm_outer_y, 6.35), (arm_inner_y, 6.35),
        (nose_y, 5.0), (nose_y, 4.5),
        (arm_inner_y, 3.15), (arm_inner_y, bottom_z + 3.5),
        (inner_y, bottom_z + 2.0),
    ], SNAP_WIDTH, -SNAP_WIDTH / 2)
    return upper.union(catches), lower.union(arms)


def main():
    upper, lower = build_holder()
    for model in (upper, lower):
        if model.solids().size() != 1 or not model.val().isValid():
            raise ValueError("Каждая половинка должна быть одним корректным твёрдым телом.")
    if upper.val().intersect(lower.val()).Volume() > 0.001:
        raise ValueError("Половинки обхвата пересекаются в сборке.")

    output = Path(__file__).with_suffix("")
    assembly = cq.Assembly(name=output.name)
    assembly.add(upper, name="upper")
    assembly.add(lower, name="lower")
    assembly.export(str(output.with_suffix(".step")))

    upper_print = upper.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, HALF_HEIGHT))
    lower_print = lower.translate((0, 0, HALF_HEIGHT))
    for name, model in (("upper", upper_print), ("lower", lower_print)):
        file_name = output.with_name(f"{output.name}_{name}.stl")
        cq.exporters.export(model, str(file_name), tolerance=0.005, angularTolerance=0.08)


if __name__ == "__main__":
    main()
