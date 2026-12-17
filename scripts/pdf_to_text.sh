#!/bin/sh
# Извлечение текста из всех PDF в папке задачи в папку work/docs_txt
# (для быстрого поиска размеров через grep).
# Использование:  sh scripts/pdf_to_text.sh задача
# Требуется: pdftotext (poppler, есть в Git for Windows: /mingw64/bin/pdftotext)

ROOT="${1:?Укажите папку задачи}"
OUT="$ROOT/work/docs_txt"
mkdir -p "$OUT"

for f in "$ROOT"/*.pdf; do
    name="$(basename "$f" .pdf)"
    pdftotext -q -layout "$f" "$OUT/$name.txt" && echo "OK: $name.txt"
done
