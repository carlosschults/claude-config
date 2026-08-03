#!/usr/bin/env bash
# Installs custom Claude Code skills to ~/.claude/skills/.
# Safe to re-run — existing skills are overwritten with the latest version.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SOURCE="$SCRIPT_DIR/skills"
SKILLS_DEST="$HOME/.claude/skills"

mkdir -p "$SKILLS_DEST"

count=0
for dir in "$SKILLS_SOURCE"/*/; do
    [ -d "$dir" ] || { echo "No skill directories found in $SKILLS_SOURCE"; exit 0; }
    name="$(basename "$dir")"
    cp -r "$dir" "$SKILLS_DEST/$name"
    echo "Installed: $name"
    (( count++ )) || true
done

echo ""
echo "Done. $count skill(s) installed to $SKILLS_DEST"
