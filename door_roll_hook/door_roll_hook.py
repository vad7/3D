"""python door_roll_hook.py. Вылет X, высота Y, ширина Z в STL. Печатать на боку."""
from pathlib import Path
from math import sqrt
import cadquery as cq

OUT = Path(__file__).resolve().parent
WIDTH, HEIGHT, REACH, LIP = 20, 60, 60, 30  # мм, по фото от внешних граней
WALL, BRACE = 4, 3  # мм, выбраны для дуги и нижней перемычки
R = LIP - 1  # наружная дуга, сверху прямой участок под скругление
CX = REACH - R
INNER = R - WALL
BACK = CX - INNER


def build():
    assert 0 < BRACE < BACK and 0 < WALL < R and HEIGHT > LIP
    hook = (cq.Workplane('XY').moveTo(0, 0).lineTo(CX, 0)
            .threePointArc((CX+R/sqrt(2), R-R/sqrt(2)), (REACH, R))
            .lineTo(REACH, LIP).lineTo(REACH-WALL, LIP).lineTo(REACH-WALL, R)
            .threePointArc((CX, WALL), (BACK, R))
            .lineTo(BACK, HEIGHT).lineTo(0, HEIGHT).close().extrude(WIDTH))
    hook = hook.edges('|Z').filter(lambda e: e.Center().y > HEIGHT-0.01).fillet(1.2)
    hook = hook.edges('|Z').filter(lambda e: abs(e.Center().y-LIP)<0.01).fillet(0.9)
    # Окно между дугой, спинкой и горизонтальной опорой.
    x = CX-sqrt(R**2-(R-BRACE)**2)
    y = R-sqrt(R**2-(CX-BRACE)**2)
    hole = (cq.Workplane('XY').moveTo(BRACE, BRACE).lineTo(x, BRACE)
            .threePointArc((CX-R/sqrt(2), R-R/sqrt(2)), (BRACE,y))
            .close().extrude(WIDTH).edges('|Z').fillet(1.6))
    hook = hook.cut(hole)
    hook = hook.edges('|Z').filter(lambda e: e.Center().x<0.01 and e.Center().y<0.01).fillet(0.9)
    return hook.faces('>Z or <Z').edges().chamfer(0.35)


def check(part, dims):
    assert part.solids().size()==1 and part.val().isValid()
    b=part.val().BoundingBox()
    assert all(abs(a-b)<0.001 for a,b in zip((b.xlen,b.ylen,b.zlen),dims))


if __name__ == '__main__':
    part=build()
    check(part,(REACH,HEIGHT,WIDTH))
    lip=part.intersect(cq.Workplane('XY').box(WALL+2,HEIGHT*2,WIDTH*3).translate((REACH-WALL/2,0,0)))
    assert abs(lip.val().BoundingBox().ymax-LIP)<0.001
    part.val().exportStl(str(OUT/'door_roll_hook.stl'),0.005,0.055)
    step=OUT/'door_roll_hook.step'
    upright=part.rotate((0,0,0),(1,0,0),90).translate((0,WIDTH/2,0))
    cq.exporters.export(upright,str(step))
    check(cq.importers.importStep(str(step)),(REACH,WIDTH,HEIGHT))
    print('Volume mm3',part.val().Volume(),'bed mm2',part.faces('<Z').val().Area())
