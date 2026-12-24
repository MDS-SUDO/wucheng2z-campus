#!/usr/bin/env bash
# Build the browser version. The Web platform requires the Compatibility renderer.
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT_BIN="${GODOT_BIN:-$PWD/tools/godot/Godot_v4.8-stable_linux.x86_64}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$PWD/tools/godot/templates_xdg}"
cp project.godot project.godot.bak
trap 'mv -f project.godot.bak project.godot' EXIT
sed -i 's#renderer/rendering_method="forward_plus"#renderer/rendering_method="gl_compatibility"#' project.godot
mkdir -p build/web
cp assets/fonts/OFL.txt build/web/OFL.txt
cp tools/web_readme.txt build/web/README.txt
"$GODOT_BIN" --headless --path . --import
"$GODOT_BIN" --headless --path . --export-release "Web" build/web/index.html
echo "Web build written to build/web"
