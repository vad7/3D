"""Накладная крышка решётки залива воды. Низ на Z=0, ручка вверх.

Запуск: python water_fill_cover/water_fill_cover.py
Результат: water_fill_cover.stl для печати и water_fill_cover.step для CAD.
"""

from pathlib import Path

import cadquery as cq

# Размеры в миллиметрах.
GRILLE_WIDTH = 67.0      # ширина решётки по эскизу (ось X)
GRILLE_LENGTH = 82.5     # длина решётки по эскизу (ось Y)
COVER_OVERLAP = 0.5      # нахлёст по всему контуру решётки (задал пользователь)
COVER_THICKNESS = 3.0    # толщина пластины
COVER_TOP_EDGE_R = 0.8   # скругление верхней кромки, низ остаётся плоским
GRIP_WIDTH = 28.0       # ширина ручки вдоль X
GRIP_THICKNESS = 4.0    # толщина ручки вдоль Y
GRIP_HEIGHT = 12.0      # высота ручки над пластиной
GRIP_TOP_CORNER_R = 3.0 # скругление двух верхних углов ручки
GRIP_EDGE_R = 0.6       # скругление боковых и верхних кромок ручки
GRIP_ROOT_R = 1.0       # скругление перехода от пластины к ручке

# Оценка внешнего контура на снимке снизу, в пикселях. По две точки
# для прямой, по четыре для кубической кривой Безье, включая её концы.
PHOTO_OUTLINE = (
    ((352, 367), (1041, 367)),
    ((1041, 367), (1220, 367), (1302, 520), (1326, 770)),
    ((1326, 770), (1332, 832.5), (1335, 971), (1335, 1060)),
    ((1335, 1060), (1335, 1210), (1328, 1340), (1321, 1470)),
    ((1321, 1470), (1303.5, 1795), (1150, 1850), (1045, 1850)),
    ((1045, 1850), (352, 1850)),
    ((352, 1850), (193, 1850), (130, 1762), (130, 1615)),
    ((130, 1615), (130, 620)),
    ((130, 620), (130, 454), (199, 367), (352, 367)),
)


def grille_outline():
    """Контур в виде сверху, отмасштабированный по габаритам на эскизе."""
    photo_points = [point for segment in PHOTO_OUTLINE for point in segment]
    photo_x, photo_y = zip(*photo_points)
    span_x, span_y = max(photo_x) - min(photo_x), max(photo_y) - min(photo_y)
    center_x = min(photo_x) + span_x / 2
    center_y = min(photo_y) + span_y / 2

    edges = []
    for segment in PHOTO_OUTLINE:
        # Отражаем X при переходе от вида снизу к виду сверху. Y направляем вверх.
        points = [
            cq.Vector((center_x - x) * GRILLE_WIDTH / span_x,
                      (center_y - y) * GRILLE_LENGTH / span_y)
            for x, y in segment
        ]
        edge = cq.Edge.makeLine(*points) if len(points) == 2 else cq.Edge.makeBezier(points)
        edges.append(edge)
    return cq.Wire.assembleEdges(edges)


def build_cover():
    """Пластина с плоской нижней стороной и цельной ручкой по центру."""
    outline, = grille_outline().offset2D(COVER_OVERLAP)
    # Сплайны сохраняют боковые грани при экспорте и обратном импорте STEP.
    outline = outline.toNURBS()
    plate = (
        cq.Workplane("XY")
        .add(outline).toPending().extrude(COVER_THICKNESS)
        .faces(">Z").edges().fillet(COVER_TOP_EDGE_R)
    )
    grip = (
        cq.Workplane("XY").workplane(offset=COVER_THICKNESS)
        .box(GRIP_WIDTH, GRIP_THICKNESS, GRIP_HEIGHT, centered=(True, True, False))
        .edges("|Y").edges(">Z").fillet(GRIP_TOP_CORNER_R)
    )
    # Кромки у основания сохраняем для скругления после объединения с пластиной.
    grip_edges = [
        edge for edge in grip.faces("|Y").edges().vals()
        if edge.BoundingBox().zmax > COVER_THICKNESS + GRIP_EDGE_R
    ]
    grip = grip.newObject(grip_edges).fillet(GRIP_EDGE_R)
    root = cq.selectors.BoxSelector(
        (-GRIP_WIDTH, -GRIP_THICKNESS, COVER_THICKNESS - 0.01),
        (GRIP_WIDTH, GRIP_THICKNESS, COVER_THICKNESS + 0.01),
    )
    return plate.union(grip).edges(root).fillet(GRIP_ROOT_R)


def main():
    cover = build_cover()
    if cover.solids().size() != 1 or not cover.val().isValid():
        raise ValueError("Крышка должна быть одним корректным твёрдым телом.")

    output = Path(__file__).with_suffix("")
    cq.exporters.export(cover, str(output.with_suffix(".step")))
    cq.exporters.export(
        cover, str(output.with_suffix(".stl")), tolerance=0.01, angularTolerance=0.1
    )


if __name__ == "__main__":
    main()
