#!/bin/sh
# Library Management System - DFD level 1.
# Layout and verify the drawing, then render it to a 300 dpi A3 PNG.
set -e
cd "$(dirname "$0")"
python3 build.py
python3 render.py
google-chrome --headless --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=4961,3508 \
  --screenshot="$PWD/dfd1.png" "file://$PWD/render.html"
echo "wrote dfd1.png (4961 x 3508 px = A3 landscape at 300 dpi)"
