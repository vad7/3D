# Извлечение текста (включая таблицы) из .docx без сторонних библиотек.
# Использование: python scripts/docx_to_text.py "задача/<file>.docx"
# Результат: work/docs_txt/<имя>.txt (и вывод в консоль)
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 else os.getcwd()
OUT = os.path.join(ROOT, "work", "docs_txt")


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    xml = re.sub(r"</w:tc>", " | ", xml)      # ячейка таблицы
    xml = re.sub(r"</w:p>", "\n", xml)        # абзац
    xml = re.sub(r"<w:tab/>", "\t", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&"), ("&quot;", '"'), ("&apos;", "'")):
        text = text.replace(a, b)
    return text


def main():
    src = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    text = docx_text(src)
    dst = os.path.join(OUT, os.path.splitext(os.path.basename(src))[0] + ".txt")
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    print("->", dst)


if __name__ == "__main__":
    main()
