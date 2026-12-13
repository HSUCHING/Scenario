#!/usr/bin/env bash
# Linux x86_64. Pin the project engine and reject incomplete downloads.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
version=4.7.2
engine="Godot_v${version}-stable_linux.x86_64"
digest=cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4
bin="$root/.cache/godot"
if [[ -n "${GODOT_BIN:-}" ]]; then
  [[ -x "$GODOT_BIN" && "$("$GODOT_BIN" --version)" == "$version".stable.* ]] || { echo "Expected Godot $version at GODOT_BIN" >&2; exit 1; }
  "$GODOT_BIN" --version
  exit 0
fi
if [[ -x "$bin" ]] && [[ "$("$bin" --version)" == "$version".stable.* ]]; then
  "$bin" --version
  exit 0
fi
if command -v godot >/dev/null && [[ "$(godot --version)" == "$version".stable.* ]]; then
  godot --version
  exit 0
fi
if [[ $(uname -sm) != "Linux x86_64" ]]; then
  echo "Please install Godot $version for $(uname -sm) on PATH." >&2
  exit 1
fi
mkdir -p .cache
tmp=$(mktemp -d "$root/.cache/engine.XXXXXXXX")
archive="$tmp/$engine.zip"
curl -fLsS --retry 3 --connect-timeout 15 --max-time 240 "https://github.com/godotengine/godot-builds/releases/download/$version-stable/$engine.zip" -o "$archive"
printf '%s  %s\n' "$digest" "$archive" | sha256sum --check -
unzip -q "$archive" "$engine" -d "$tmp"
chmod u+x "$tmp/$engine"
[[ "$("$tmp/$engine" --version)" == "$version".stable.* ]]
mv "$tmp/$engine" "$bin"
unlink "$archive"
rmdir "$tmp"
"$bin" --version
