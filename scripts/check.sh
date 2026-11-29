#!/bin/bash
# Checks that the JSON files parse and that every file the manifest names exists.
set -eu
cd "$(dirname "$0")/.."
for f in orca-plugin.json themes/*.json terminal/*.json; do
    jq empty "$f"
done
for f in $(jq -r '.contributes[][].path' orca-plugin.json); do
    [ -f "$f" ] || { echo "missing: $f" >&2; exit 1; }
done
echo "All checks passed."
