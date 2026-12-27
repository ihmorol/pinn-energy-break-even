#!/usr/bin/env bash
# Still pictures of the machines, as machines/stills/<name>.png. Needs Chrome and the anatomy skill (see build.mjs).
#   bash experiments/results-pack/machines/stills.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
skill="${ANATOMY:-$HOME/.claude/skills/anatomy}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$here/stills"
# The focus frame is for keyboard users, not for a picture, and the pictures are on white.
sed 's/outline:2px solid #0072B2/outline:0/; s/--anatomy-card:#fbfbfa/--anatomy-card:#ffffff/; s/--anatomy-paper:#fbfbfa/--anatomy-paper:#ffffff/' "$here/index.html" > "$work/page.html"
shot() {
  node "$skill/scripts/capture.mjs" "$work/page.html" --select "#$2 .iso-svg" --reduced --theme light --wait 700 --out "$here/stills/$1.png" ${3:+--key "$3"} | grep -E "readout|rror" || true
}
export -f shot
export here skill work
printf '%s\n' "chip chip" "gate-1 gate 1" "gate-3 gate 3" "gate-5 gate 5" "ladder-1 ladder" "ladder-2 ladder ArrowRight" \
  "bench-1 bench 1" "bench-2 bench 2" "bench-3 bench 3" "bench-4 bench 4" "bench-5 bench 5" | xargs -P 3 -L 1 bash -c 'shot "$@"' _
