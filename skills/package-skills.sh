#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

for dir in */; do
    dir="${dir%/}"
    zip -r "${dir}.zip" "${dir}"
    echo "Zipped: ${dir}.zip"
done
