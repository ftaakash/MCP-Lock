#!/usr/bin/env bash
# Rebuild numbers, figures and the PDF from the result files. Run from the repo root: bash paper/build.sh
set -euo pipefail
PY=".venv/Scripts/python.exe"; [ -x "$PY" ] || PY=python
TEX="${MIKTEX_BIN:-$LOCALAPPDATA/Programs/MiKTeX/miktex/bin/x64}"
[ -x "$TEX/pdflatex.exe" ] || TEX="$(dirname "$(command -v pdflatex)")"
"$PY" paper/make_numbers.py
"$PY" paper/make_figures.py
cd paper
# main = camera-ready with authors; main_anon = double-blind review copy (no names, links withheld)
for job in main main_anon; do
  for step in pdflatex bibtex pdflatex pdflatex; do
    if [ "$step" = bibtex ]; then "$TEX/bibtex" "$job" >/dev/null; else
      "$TEX/pdflatex" -interaction=nonstopmode -halt-on-error "$job.tex" >/dev/null; fi
  done
  grep -E "Warning: (Citation|Reference)|undefined" "$job.log" || true
  grep -o "Output written on $job.pdf ([0-9]* pages" "$job.log"
done
