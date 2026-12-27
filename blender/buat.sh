#!/bin/sh
# Bangun ulang model/gt3rs.glb. Perlu: python dengan bpy, dan npm install.
set -e; cd "$(dirname "$0")/.."; T=$(mktemp -d)
python blender/ekspor.py $T/m.glb > $T/log 2>&1 || { tail -20 $T/log; exit 1; }
grep -E "^(rakit|sederhana|AO|GLB|\{)|not valid" $T/log
npx gltf-transform prune $T/m.glb $T/a.glb --keep-attributes true >/dev/null; npx gltf-transform weld $T/a.glb $T/b.glb >/dev/null
npx gltf-transform quantize $T/b.glb model/gt3rs.glb --quantize-position 14 --quantize-normal 10 | tail -1
