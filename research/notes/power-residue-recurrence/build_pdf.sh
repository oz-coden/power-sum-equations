#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
# Pandoc 3.x; tectonic or a configured XeLaTeX installation; local embedded fonts.
engine="${POWERSUM_PDF_ENGINE:-tectonic}"
for language in en ja; do
  pandoc "note.${language}.md" -o "note.${language}.pdf" --pdf-engine="$engine" \
    -V geometry:margin=24mm -V fontsize=10pt -V colorlinks=true \
    -V mainfont='DejaVu Serif' -V monofont='DejaVu Sans Mono' \
    -V CJKmainfont='Noto Serif CJK JP' -V 'header-includes=\emergencystretch=3em'
done
