#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -n "${BLENDER_BIN:-}" ]; then
    bin="$BLENDER_BIN"
elif command -v blender >/dev/null 2>&1; then
    bin=blender
else
    bin=/Applications/Blender.app/Contents/MacOS/Blender
fi
exec "$bin" -b --factory-startup -Y "$@"
