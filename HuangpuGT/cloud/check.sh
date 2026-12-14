#!/usr/bin/env bash
# Verify actual import and lap completion even if Godot exits zero on script errors.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
bin="${GODOT_BIN:-$root/.cache/godot}"
if [[ ! -x "$bin" && -z "${GODOT_BIN:-}" ]]; then bin=$(command -v godot || true); fi
if [[ -z "$bin" || ! -x "$bin" ]]; then
  echo 'First run bash cloud/setup.sh' >&2
  exit 1
fi
mkdir -p review .cache/test-home
# Do not depend on a writable login directory or read a player's saved lap.
export HOME="$root/.cache/test-home"
export XDG_DATA_HOME="$HOME/.local/share" XDG_CONFIG_HOME="$HOME/.config" XDG_CACHE_HOME="$HOME/.cache"
version=$("$bin" --version)
echo "$version"
[[ $version == 4.7.2.stable.* ]] || { echo 'Expected Godot 4.7.2 stable' >&2; exit 1; }
"$bin" --headless --path game --import >review/import.log 2>&1 || { tail -80 review/import.log; exit 1; }
for script in master reference; do
  "$bin" --headless --path game --script "../cloud/$script.gd" --check-only >"review/$script-check.log" 2>&1
done
"$bin" --headless --path game --quit-after 3 -- check 2>&1 | tee review/drive.log
"$bin" --headless --path game --script ../cloud/tour_check.gd --quit-after 180 2>&1 | tee review/tour-check.log
grep -q '^TOUR TEST shots 25 failures 0' review/tour-check.log
if grep -E 'ERROR:|SCRIPT ERROR|Parse Error|Failed to load|Failed loading|Error importing|Cannot open file' review/{import,drive,tour-check,master-check,reference-check}.log; then
  exit 1
fi
grep -Eq 'TEST [0-9]+ .*laps [1-9]' review/drive.log
grep -Eq '^TEST PASS true reset 28(\.0+)? 0(\.0+)?[[:space:]]*$' review/drive.log
echo 'PASS Godot project import, driving loop, camera checks and reset'
