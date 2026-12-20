#!/usr/bin/env bash
# Siapkan mesin render di sesi cloud. Pakai: bash setup.sh
set -e
python3 -c "import cv2" 2>/dev/null || pip install --break-system-packages -q opencv-python-headless
python3 -c "import numpy, PIL" || pip install --break-system-packages -q numpy pillow
command -v ffmpeg >/dev/null || { echo "ffmpeg tidak ada"; exit 1; }
ls /usr/share/fonts/opentype/inter/Inter-Regular.otf >/dev/null 2>&1 || echo "PERINGATAN: font Inter tidak ditemukan"
[ -f peta_indonesia.json ] || echo "PERINGATAN: peta_indonesia.json belum ada (dibutuhkan elemen map)"
for f in bedah_engine.py illus.py inworld_fill.py; do python3 -m py_compile "$f"; done
echo "SIAP"
