"""Держатель колонны с разъёмным обхватом трубки, PETG.

Кольцо держателя лежит в XY, верх держателя на Z=0. Трубка идёт
вдоль X под перемычкой. Съёмная половинка ставится снизу.

Запуск: python brine_column_clamp/brine_column_clamp.py
STEP содержит сборку. Для печати обеих деталей использовать два отдельных STL.
"""

from pathlib import Path

import cadquery as cq

# Размеры в миллиметрах.
COLUMN_DIAMETER = 92.0       # диаметр прохода под колонну (пользователь)
CLAMP_OFFSET_X = 105.0       # от дальнего края кольца до ближнего торца обхвата (вид A)
TUBE_DIAMETER = 15.0         # наружный диаметр трубки (пользователь)
TUBE_DIAMETER_GAP = 0.2      # диаметральный зазор под сборку без натяга
RING_WALL = 4.0              # радиальная толщина кольца, как у первой модели
RING_HEIGHT = 23.0           # высота кольца и перемычки, как у первой модели
CLAMP_LENGTH = 30.0          # длина контакта вдоль трубки
CLAMP_HALF_WIDTH = 14.0      # от оси трубки до боковой стенки обхвата
BRIDGE_CLEARANCE = 1.0       # зазор над отверстием для трубки до низа перемычки
CAP_HEIGHT = 13.0            # толщина съёмной половинки от плоскости разъёма
EAR_WIDTH = 12.0             # ширина уха вдоль оси трубки
EAR_PROJECTION = 8.5         # выступ уха от боковой стенки
EAR_FACE_HEIGHT = 3.0        # высота торца уха до перехода в откос
TIE_SLOT_WIDTH = 5.5         # размер вдоль X, под стяжку шириной до 5 мм
TIE_SLOT_THICKNESS = 2.5     # размер вдоль Y, проход для ленты
TIE_SLOT_OFFSET = 5.0        # от боковой стенки до оси прорези
SNAP_WIDTH = 7.0             # ширина пружинного язычка вдоль X
SNAP_END_OFFSET = 4.5        # от свободного торца обхвата до оси защёлок
SNAP_ARM_THICKNESS = 2.0    # толщина пружинного язычка поперёк изгиба
SNAP_ARM_GAP = 0.25          # зазор между выступом и язычком в сборке
SNAP_BUMP = 1.2              # высота выступа от стенки корпуса
PROFILE_EMBED = 1.0          # заход боковых профилей в корпус для объединения


def paired_profile(profile, center_x, width):
    """Выдавить профиль YZ вдоль X и отразить его на вторую сторону."""
    side = (
        cq.Workplane("YZ", origin=(center_x - width / 2, 0, 0))
        .polyline(profile).close().extrude(width)
    )
    return side.mirror("XZ", union=True)


def build_clamp():
    """Вернуть держатель и съёмную половинку в собранном положении."""
    column_radius = COLUMN_DIAMETER / 2
    ring_radius = column_radius + RING_WALL
    tube_radius = (TUBE_DIAMETER + TUBE_DIAMETER_GAP) / 2
    near_x = CLAMP_OFFSET_X - ring_radius
    far_x = near_x + CLAMP_LENGTH
    center_x = (near_x + far_x) / 2
    split_z = -RING_HEIGHT - tube_radius - BRIDGE_CLEARANCE
    cap_bottom_z = split_z - CAP_HEIGHT
    side_y = CLAMP_HALF_WIDTH
    inner_y = side_y - PROFILE_EMBED
    body_width = 2 * side_y

    ring = cq.Workplane("XY").circle(ring_radius).extrude(-RING_HEIGHT)
    bridge = cq.Workplane("XY").box(
        far_x, body_width, RING_HEIGHT, centered=(False, True, False)
    ).translate((0, 0, -RING_HEIGHT))
    fixed_half = cq.Workplane("XY").box(
        CLAMP_LENGTH, body_width, -RING_HEIGHT - split_z, centered=(False, True, False)
    ).translate((near_x, 0, split_z))
    cap = cq.Workplane("XY").box(
        CLAMP_LENGTH, body_width, CAP_HEIGHT, centered=(False, True, False)
    ).translate((near_x, 0, cap_bottom_z))
    column_bore = cq.Workplane("XY").circle(column_radius).extrude(-RING_HEIGHT)
    tube_bore = (
        cq.Workplane("YZ", origin=(near_x - PROFILE_EMBED, 0, split_z))
        .circle(tube_radius).extrude(CLAMP_LENGTH + 2 * PROFILE_EMBED)
    )
    holder = ring.union(bridge).union(fixed_half).cut(column_bore)

    # Уши сходятся на плоскости разъёма, а откосы растут от тела без поддержек.
    ear_y = side_y + EAR_PROJECTION
    ear_height = CAP_HEIGHT
    upper_ears = paired_profile([
        (inner_y, split_z), (ear_y, split_z), (ear_y, split_z + EAR_FACE_HEIGHT),
        (side_y, split_z + ear_height), (inner_y, split_z + ear_height),
    ], center_x, EAR_WIDTH)
    lower_ears = paired_profile([
        (inner_y, split_z), (ear_y, split_z), (ear_y, split_z - EAR_FACE_HEIGHT),
        (side_y, cap_bottom_z), (inner_y, cap_bottom_z),
    ], center_x, EAR_WIDTH)
    tie_y = side_y + TIE_SLOT_OFFSET
    slots = (
        cq.Workplane("XY", origin=(center_x, 0, cap_bottom_z - PROFILE_EMBED))
        .pushPoints([(0, tie_y), (0, -tie_y)])
        .rect(TIE_SLOT_WIDTH, TIE_SLOT_THICKNESS)
        .extrude(CAP_HEIGHT + ear_height + 2 * PROFILE_EMBED)
    )

    # Язычки расходятся наружу при сборке и защёлкиваются над выступами.
    snap_x = far_x - SNAP_END_OFFSET
    bump_y = side_y + SNAP_BUMP
    arm_inner_y = bump_y + SNAP_ARM_GAP
    arm_outer_y = arm_inner_y + SNAP_ARM_THICKNESS
    nose_y = side_y + 0.3
    catches = paired_profile([
        (inner_y, split_z + 0.9), (side_y, split_z + 0.9),
        (bump_y, split_z + 2.25), (bump_y, split_z + 3.0),
        (side_y, split_z + 4.4), (inner_y, split_z + 4.4),
    ], snap_x, SNAP_WIDTH + 2 * SNAP_ARM_GAP)
    snap_arms = paired_profile([
        (inner_y, cap_bottom_z), (arm_outer_y, cap_bottom_z),
        (arm_outer_y, split_z + 6.35), (arm_inner_y, split_z + 6.35),
        (nose_y, split_z + 5.0), (nose_y, split_z + 4.5),
        (arm_inner_y, split_z + 3.15), (arm_inner_y, cap_bottom_z + 3.5),
        (inner_y, cap_bottom_z + 2.0),
    ], snap_x, SNAP_WIDTH)

    holder = holder.union(upper_ears).union(catches).cut(tube_bore).cut(slots)
    cap = cap.union(lower_ears).union(snap_arms).cut(tube_bore).cut(slots)
    return holder, cap


def main():
    holder, cap = build_clamp()
    for model in (holder, cap):
        if model.solids().size() != 1 or not model.val().isValid():
            raise ValueError("Каждая половинка должна быть одним корректным твёрдым телом.")
    if holder.val().intersect(cap.val()).Volume() > 0.001:
        raise ValueError("Половинки обхвата пересекаются в сборке.")

    output = Path(__file__).with_suffix("")
    assembly = cq.Assembly(name="brine_column_clamp")
    assembly.add(holder, name="holder")
    assembly.add(cap, name="cap")
    assembly.export(str(output.with_suffix(".step")))

    holder_print = holder.rotate((0, 0, 0), (1, 0, 0), 180)
    cap_print = cap.translate((0, 0, -cap.val().BoundingBox().zmin))
    for name, model in (("holder", holder_print), ("cap", cap_print)):
        file_name = output.with_name(f"{output.name}_{name}.stl")
        cq.exporters.export(model, str(file_name), tolerance=0.005, angularTolerance=0.08)


if __name__ == "__main__":
    main()
