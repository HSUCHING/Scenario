#!/usr/bin/env bash
# Run a capture on a private X display without altering the game viewport.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
server=${XVFB_BIN:-$(command -v Xvfb || true)}
if [[ ! -x "$server" ]]; then
  echo "Install Xvfb or point XVFB_BIN at the Xvfb executable." >&2
  exit 1
fi
mkdir -p review
scratch=$(mktemp -d "$root/review/display.XXXXXXXX")
"$server" -displayfd 3 -screen 0 2880x1620x24 -nolisten tcp -noreset \
  3>"$scratch/number" >"$scratch/Xvfb.log" 2>&1 &
pid=$!
close_recording_display() {
  kill -TERM "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
}
trap close_recording_display EXIT
for ((i=0; i<100; i++)); do
  if [[ -s "$scratch/number" ]]; then break; fi
  if ! kill -0 "$pid" 2>/dev/null; then break; fi
  sleep .1
done
number=$(cat "$scratch/number")
if [[ ! "$number" =~ ^[0-9]+$ ]]; then
  cat "$scratch/Xvfb.log" >&2
  echo "Could not start a private X display." >&2
  exit 1
fi
export DISPLAY=":$number"
if [[ $# -eq 0 ]]; then set -- stills; fi
if [[ "${1:-}" == wukang ]]; then
  shift
  python3 -u source/wukang_film.py "$@"
else
  python3 source/tour_film.py "$@"
fi
