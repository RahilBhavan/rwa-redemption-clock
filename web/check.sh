#!/bin/bash
set -euo pipefail
root=$(pwd)
out=$(realpath -m "${1:-dist}")
python -m unittest discover -s tests -v
mkdir -p "$out"
python -m scripts.figure --check --output "$out/figure.png"
python -m scripts.build "$out" --browser
