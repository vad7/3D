"""Цельный хомут PETG. Все размеры в мм, основание кольца на Z=0."""
from math import sqrt
import cadquery as cq
from brine_shaft import (BORE, FLANGE_D, LENGTH, OUT, PITCH, RING_ID, STOP,
                         WALL, block, nut, threaded_solid)

HEIGHT = 20             # высота полосы кольца
AXIS_Z = FLANGE_D / 2   # низ упора в плоскости стола
NECK_R = 9              # радиус шейки штуцера
WINDOW = 18             # окно между шахтой и входом в канал
EAR = 7                 # толщина каждой боковины у перемычки
BLEND_Y = 36            # начало плавного утолщения на обеих сторонах кольца


def horizontal(part, start):
    return part.rotate((0, 0, 0), (0, 1, 0), 90).translate((start, 0, AXIS_Z))


def reinforced_ring():
    radius = RING_ID / 2
    outer = radius + WALL
    side = WINDOW / 2 + EAR
    # Касательные к окружности и к боковинам, без ступеньки на концах усилений.
    dx = sqrt(outer**2 - BLEND_Y**2)
    x = dx - radius
    tangent_y = BLEND_Y - 14 * dx / BLEND_Y
    profile = (cq.Workplane().moveTo(x, BLEND_Y)
               .threePointArc((-radius-outer, 0), (x, -BLEND_Y))
               .bezier([(x+14, -tangent_y), (1, -side), (10, -side)], includeCurrent=True)
               .lineTo(14, -side).lineTo(14, side).lineTo(10, side)
               .bezier([(1, side), (x+14, tangent_y), (x, BLEND_Y)], includeCurrent=True)
               .close())
    base = profile.extrude(HEIGHT)
    bridge = block(2, 14, 2*side, HEIGHT, 27).edges('|Z and <X').fillet(2)
    body = base.union(bridge).edges('|Z and >X').fillet(2)
    axis = cq.Workplane().center(-radius, 0)
    shaft = axis.circle(radius).extrude(30)
    window = block(-8, 8, WINDOW, -1, 30).edges('|Z').fillet(3)
    body = body.cut(shaft).cut(window)
    return body.edges('|Z').filter(
        lambda e: e.Center().x < 0 and abs(abs(e.Center().y) - WINDOW/2) < 0.001
    ).fillet(2.5)


def holder():
    body = reinforced_ring()
    stem = cq.Workplane().circle(NECK_R).extrude(STOP - 12)
    shoulder = cq.Solid.makeCone(NECK_R, FLANGE_D / 2, 6, (0, 0, STOP - 9))
    flange = cq.Workplane(origin=(0, 0, STOP - 3)).circle(FLANGE_D / 2).extrude(3)
    thread = threaded_solid(LENGTH).translate((0, 0, STOP))
    body = body.union(horizontal(stem, 12))
    body = body.edges('%Circle').filter(
        lambda edge: abs(edge.Center().x - 14) < 0.001 and abs(edge.radius() - NECK_R) < 0.001
    ).fillet(1.8)
    body = body.union(horizontal(flange.union(shoulder).union(thread), 0))
    # Площадка под задней частью обода, торец под прокладку остаётся круглым.
    body = body.union(block(STOP-3, STOP-0.5, 6, 0, 1))
    channel = cq.Workplane().circle(BORE / 2).extrude(STOP + LENGTH + 1)
    return body.cut(horizontal(channel, 0))


if __name__ == '__main__':
    part = holder()
    assert part.solids().size() == 1 and part.val().isValid()
    part.val().exportStl(str(OUT / 'brine_shaft_solid.stl'), 0.005, 0.06)
    assembly = cq.Assembly()
    assembly.add(part, name='Holder', color=cq.Color('steelblue'))
    assembly.add(horizontal(nut(), STOP + 2 * PITCH), name='Nut',
                 color=cq.Color(0.3, 0.33, 0.37))
    assembly.export(str(OUT / 'brine_shaft_solid.step'))
