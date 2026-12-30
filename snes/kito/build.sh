#!/bin/sh
# KITO rom. ./build.sh          assemble    ./build.sh data   also redo the tables   ./build.sh all   everything from nothing
set -e; cd "$(dirname "$0")"; PY=${PY:-.venv/bin/python}; mkdir -p build deliverable
[ "$1" = all ] && { clang -O3 -shared -fPIC -o build/core.dylib model/core.c; clang -O3 -ffast-math -shared -fPIC -o build/kito.dylib model/kito.c; $PY gen/hero.py; $PY gen/world.py; $PY gen/light.py; $PY gen/quant.py; }
[ "$1" = all -o "$1" = music ] && $PY gen/music.py
[ "$1" = all -o "$1" = data -o "$1" = music ] && $PY gen/things.py
rm -f build/bank0.sfc; asar --no-title-check $DEFS rom/main.asm build/bank0.sfc 2>&1 | head -${EL:-40}
$PY gen/link.py ${OUT:-deliverable/kito.sfc}
