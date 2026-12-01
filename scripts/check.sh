#!/bin/bash
# Checks that the JSON files parse, that every file the manifest names exists, that the
# theme files match the palettes and that the Soft variant passes its contrast limits.
set -eu
cd "$(dirname "$0")/.."
for f in orca-plugin.json palette/*.json themes/*.json terminal/*.json; do
    jq empty "$f"
done
for f in $(jq -r '.contributes[][].path' orca-plugin.json); do
    [ -f "$f" ] || { echo "missing: $f" >&2; exit 1; }
done
python3 scripts/generate.py --check
python3 scripts/contrast.py
echo "All checks passed."
