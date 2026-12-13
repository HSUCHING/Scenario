#!/bin/zsh
set -eu
cd "${0:a:h}"
engine="/Applications/Godot.app/Contents/MacOS/Godot"
if [[ ! -x "$engine" ]]; then
    engine="$(command -v godot || true)"
fi
if [[ -z "$engine" ]]; then
    echo "需要 Godot 4.7，请用编辑器打开 game/project.godot。"
    exit 1
fi
# Let Godot detect all changed resources, including linked maps and new GLBs.
"$engine" --headless --path game --import
exec "$engine" --path game --rendering-driver metal "$@"
