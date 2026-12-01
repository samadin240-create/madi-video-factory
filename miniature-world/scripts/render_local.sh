#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-preview}"
BLENDER_BIN="${BLENDER_BIN:-blender}"

case "$MODE" in
  preview) END_FRAME=119 ;;
  final)   END_FRAME=1440 ;;
  *) echo "Usage: bash miniature-world/scripts/render_local.sh [preview|final]"; exit 2 ;;
esac

mkdir -p miniature-world/output
"$BLENDER_BIN" -b --python miniature-world/blender/build_pilot.py -- \
  --end-frame "$END_FRAME" \
  --output-dir miniature-world/output

ffmpeg -y -framerate 24 -start_number 1 \
  -i miniature-world/output/frames/frame_%04d.png \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  miniature-world/output/the-tiny-builders-"$MODE".mp4

echo "Render selesai: miniature-world/output/the-tiny-builders-$MODE.mp4"
