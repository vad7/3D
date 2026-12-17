# Рендер страниц PDF в PNG (для просмотра схем).
# Использование:
#   python scripts/pdf_to_png.py <file.pdf> [dpi] [clip x0 y0 x1 y1 (доли 0..1)]
# Пример (вся схема):      python scripts/pdf_to_png.py задача/чертёж.pdf 200
# Пример (фрагмент схемы): python scripts/pdf_to_png.py задача/чертёж.pdf 400 0.5 0 1 0.5
# Результат: work/<имя>_p<N>[_clip].png
# Требуется: pip install pymupdf
import os
import sys

import pymupdf

ROOT = os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 else os.getcwd()
OUT = os.path.join(ROOT, "work")


def main():
    src = sys.argv[1]
    dpi = int(sys.argv[2]) if len(sys.argv) > 2 else 150
    clip = [float(v) for v in sys.argv[3:7]] if len(sys.argv) >= 7 else None
    os.makedirs(OUT, exist_ok=True)
    name = os.path.splitext(os.path.basename(src))[0]
    doc = pymupdf.open(src)
    for i, page in enumerate(doc):
        rect = None
        suffix = ""
        if clip:
            r = page.rect
            rect = pymupdf.Rect(r.x0 + r.width * clip[0], r.y0 + r.height * clip[1],
                                r.x0 + r.width * clip[2], r.y0 + r.height * clip[3])
            suffix = "_clip_" + "_".join(f"{v:g}" for v in clip)
        pix = page.get_pixmap(dpi=dpi, clip=rect)
        path = os.path.join(OUT, f"{name}_p{i + 1}{suffix}.png")
        pix.save(path)
        print(path, pix.width, "x", pix.height)


if __name__ == "__main__":
    main()
