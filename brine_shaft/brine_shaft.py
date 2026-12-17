"""PETG. Размеры в мм. X отсчитывается от касательной к шахте."""
from pathlib import Path
from math import sqrt
import cadquery as cq

OUT = Path(__file__).parent
RING_ID = 96
WALL = 3
STOP = 44                 # плоскость со стороны гайки
FLANGE_D = 29
BORE = 11
THREAD_D = 19
LENGTH = 20
PITCH = 2.5
DEPTH = 0.95              # высота трапециевидного витка
FIT = 0.32                # радиальный зазор гайки
AXIS = 13                 # высота оси над столом
HEAD_START = 4.3
HEAD_END = 11.3
PLAY = 0.3                # зазор с каждой стороны головки


def block(x1, x2, width, bottom, top):
    return cq.Workplane().box(x2-x1, width, top-bottom).translate(
        ((x1+x2)/2, 0, (top+bottom)/2))


def clamp():
    radius = RING_ID/2
    ring = cq.Workplane().center(-radius, 0).circle(radius+WALL).extrude(20)
    mount = block(-6, 17, 39, 0, 30).edges('|Z').fillet(2)
    shaft = cq.Workplane().center(-radius, 0).circle(radius).extrude(32)
    body = ring.union(mount).cut(shaft)
    # Окно к шахте, карман головки и выход шейки открыты сверху.
    body = body.cut(block(-10, 5, 22, -1, 31))
    body = body.cut(block(HEAD_START-PLAY, HEAD_END+PLAY, 30+2*PLAY, 3, 31))
    body = body.cut(block(10, 18, 18+2*PLAY, 3, 31))
    pin = cq.Workplane('XZ').center(7.8, 25.5).circle(1.7).extrude(24, both=True)
    return body.cut(pin)


def threaded_solid(height, clearance=0):
    # Цельный винтовой профиль для наружной резьбы и вычитания из гайки.
    root = THREAD_D/2 - DEPTH + clearance
    crest = root + DEPTH
    half = 0.16 + clearance/4
    path = cq.Wire.makeHelix(PITCH, height+2*PITCH, root)
    base = root - 0.05
    span = half + crest - base
    rib = (cq.Workplane('XZ').polyline([(base,-span),(crest,-half),
            (crest,half),(base,span)]).close().sweep(path, isFrenet=True)
            .translate((0,0,-PITCH)))
    core = cq.Workplane().circle(root).extrude(height)
    return core.union(rib.intersect(cq.Workplane().circle(crest+1).extrude(height)))


def fitting():
    # Печать головкой на столе. Конус под упором поддерживает фланец.
    head = cq.Workplane().rect(20,30).extrude(HEAD_END-HEAD_START).edges('|Z').fillet(1)
    seat = STOP-HEAD_START
    neck = cq.Workplane().circle(9).extrude(seat)
    cone = cq.Solid.makeCone(9, FLANGE_D/2, 6, (0,0,seat-9))
    flange = cq.Workplane(origin=(0,0,seat-3)).circle(FLANGE_D/2).extrude(3)
    thread = threaded_solid(LENGTH).translate((0,0,seat))
    body = head.union(neck).union(cone).union(flange).union(thread)
    return body.cut(cq.Workplane().circle(BORE/2).extrude(seat+LENGTH+1))


def nut():
    height = 10
    blank = (cq.Workplane().polygon(6, 2*27/sqrt(3)).extrude(height)
             .edges('|Z').fillet(1).edges('#Z').chamfer(0.7))
    body = blank.cut(threaded_solid(height, FIT))
    for z, direction in [(0,1),(height,-1)]:
        body = body.cut(cq.Solid.makeCone(10.2, 8.6, 1.6, (0,0,z), (0,0,direction)))
    return body


def mounted(part, start):
    return part.rotate((0,0,0),(0,1,0),90).translate((start,0,AXIS))


if __name__ == '__main__':
    parts = {}
    for build in (clamp, fitting, nut):
        part = build()
        assert part.solids().size() == 1 and part.val().isValid()
        parts[build] = part
        part.val().exportStl(str(OUT / f'brine_shaft_{build.__name__}.stl'), 0.008, 0.09)
        print(build.__name__, part.val().Volume(), flush=True)
    assembly = cq.Assembly()
    assembly.add(parts[clamp], name='Clamp', color=cq.Color('steelblue'))
    assembly.add(mounted(parts[fitting], HEAD_START), name='Fitting', color=cq.Color('orange'))
    assembly.add(mounted(parts[nut], STOP+2*PITCH), name='Nut', color=cq.Color(0.3,0.33,0.37))
    assembly.export(str(OUT / 'brine_shaft.step'))
