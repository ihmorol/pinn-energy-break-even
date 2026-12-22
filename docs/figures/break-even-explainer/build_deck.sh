#!/bin/sh
# Usage: sh build_deck.sh <python with lxml> <pptx skill scripts folder>
set -e
node deck.mjs
cp "$2/apply_theme.js" build/apply_theme.cjs && node build/apply_theme.cjs build/deck-static.pptx build/theme.json
"$1" -X utf8 animate.py build/deck-static.pptx build/timing.json deck.pptx
"$1" -X utf8 "$2/office/validate.py" deck.pptx
"$1" -X utf8 check_deck.py deck.pptx
