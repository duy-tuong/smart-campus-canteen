#!/usr/bin/env bash
# Build ban LaTeX bao cao mon Lap trinh thiet bi di dong (bao cao va slide) va copy PDF vao outputs/.
# Dung latexmk de chi chay so luot xelatex/biber can thiet.
# Chay lenh nay tu trong thu muc docs/report/latex/.
#
#   bash scripts/build.sh bao-cao.tex
#   bash scripts/build.sh slide-bao-cao.tex
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Dung: build.sh <file.tex> [file2.tex ...]" >&2
  exit 1
fi

mkdir -p outputs

for tex in "$@"; do
  base="${tex%.tex}"
  echo "==> [BAO CAO] Build: $tex"
  if command -v latexmk >/dev/null 2>&1 && command -v perl >/dev/null 2>&1; then
    latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error "$tex"
    latexmk -c "$tex"
  else
    echo "    [thong tin] Khong co latexmk/Perl; dung quy trinh xelatex + biber."
    xelatex -interaction=nonstopmode -halt-on-error "$tex"
    if [ -f "$base.bcf" ]; then
      if ! biber "$base"; then
        echo "    [canh bao] biber bao loi; danh muc tai lieu co the trong." >&2
      fi
    fi
    xelatex -interaction=nonstopmode -halt-on-error "$tex"
    xelatex -interaction=nonstopmode -halt-on-error "$tex"
    rm -f "$base".aux "$base".bbl "$base".bcf "$base".blg "$base".fdb_latexmk \
          "$base".fls "$base".log "$base".nav "$base".out "$base".run.xml \
          "$base".snm "$base".synctex.gz "$base".toc "$base".lof "$base".lot
  fi

  mv -f "$base.pdf" outputs/

  echo "==> [BAO CAO] Da chuyen $base.pdf -> outputs/"
done

echo "Xong. PDF bao cao nam trong outputs/."
