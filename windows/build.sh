#!/bin/bash
# Builds Maktabati-Setup.exe for Windows on a Linux computer. Needs curl, unzip, git, uv (https://docs.astral.sh/uv/) and makensis (NSIS 3).
#   bash windows/build.sh <empty working folder>        MAKENSIS and UV can name the two programs
set -euo pipefail
cd "$(dirname "$0")"; W=$(mkdir -p "$1" && realpath "$1"); PYTHON=3.12.10; UV=${UV:-uv}; MAKENSIS=${MAKENSIS:-makensis}
V=$(grep -oP "'version':'\K[0-9.]+" ../skill/shamela-search/scripts/mcp_server.py); OUT=$W/Maktabati-Setup.exe
[ -e "$W/build" ] && { echo "$W/build is already there. Use an empty folder."; exit 1; }
mkdir "$W/build"; curl -fsSL -o "$W/python.zip" "https://www.nuget.org/api/v2/package/python/$PYTHON"      # the official Python for Windows
unzip -q "$W/python.zip" 'tools/*' -d "$W/build"; mv "$W/build/tools" "$W/build/python"; P=$W/build/python; L=$P/Lib/site-packages
"$UV" pip install -q --python-platform x86_64-pc-windows-msvc --python-version 3.12 --only-binary :all: --target "$L" -r ../skill/shamela-search/requirements.txt
"$UV" pip freeze --path "$L" > "$W/packages.txt"
cp "$L/sklearn/.libs/msvcp140.dll" vcruntime/*.dll "$P/"    # runtime libraries of Visual C++ (signed by Microsoft, from vc_redist.x64.exe), missing on a fresh Windows
python3 check_dlls.py "$P"
rm -rf "$P/include" "$P/libs" "$L/torch/include" "$L/bin" "$L/share"; find "$L/torch" -name '*.lib' -delete       # only needed for compiling
find "$P" -name __pycache__ -prune -exec rm -rf {} +
mkdir "$W/build/app"; (cd .. && git archive HEAD:skill/shamela-search) | tar x -C "$W/build/app"
# compiled files, so that the first start is not slow; any Python 3.12 can make them
UV_PYTHON_INSTALL_DIR=$W/python312 "$UV" python install -q --no-bin 3.12; PY312=$(ls "$W"/python312/cpython-3.12*/bin/python3.12 | head -1)
(cd "$W/build" && "$PY312" -m compileall -q -j 0 --invalidation-mode unchecked-hash -x '/(tests?|lib2to3|idlelib|turtledemo)/' python/Lib app >/dev/null) || true      # a few files are examples for other versions
[ "$(find "$W/build" -name '*.pyc' | wc -l)" -gt 5000 ] || { echo "compiling failed"; exit 1; }
echo "longest path inside the program folder: $(cd "$W/build" && find . -type f | awk '{print length($0)}' | sort -n | tail -1)"
"$MAKENSIS" -V2 -INPUTCHARSET UTF8 "-DVERSION=$V" "-DBUILD=$W/build" "-DOUT=$OUT" "-DKB=$(du -sk "$W/build" | cut -f1)" maktabati.nsi
ls -l "$OUT"; sha256sum "$OUT"
