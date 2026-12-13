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
if [[ ! -d game/.godot/imported || game/car.glb -nt game/car.glb.import || game/Bund.glb -nt game/Bund.glb.import ]]; then
    "$engine" --headless --path game --import
fi
exec "$engine" --path game --rendering-driver metal "$@"
