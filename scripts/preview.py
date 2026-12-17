"""python scripts/preview.py задача/деталь.stl ..."""
from pathlib import Path
import sys
import vtk


def preview(path):
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(path))
    reader.Update()
    if not reader.GetOutput().GetNumberOfCells():
        raise ValueError(path)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(reader.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(0.23, 0.57, 0.73)
    actor.GetProperty().SetAmbient(0.24)
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.96, 0.97, 0.98)
    renderer.AddActor(actor)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetSize(900, 720)
    win.AddRenderer(renderer)
    cam = renderer.GetActiveCamera()
    cam.SetPosition(1, -1.6, 1.65)
    cam.SetViewUp(0, 0, 1)
    cam.ParallelProjectionOn()
    renderer.ResetCamera()
    win.Render()
    capture = vtk.vtkWindowToImageFilter()
    capture.SetInput(win)
    out = path.parent / 'work' / (path.stem + '_stl.png')
    out.parent.mkdir(exist_ok=True)
    writer = vtk.vtkPNGWriter()
    writer.SetInputConnection(capture.GetOutputPort())
    writer.SetFileName(str(out))
    writer.Write()
    win.Finalize()


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        preview(Path(arg))
