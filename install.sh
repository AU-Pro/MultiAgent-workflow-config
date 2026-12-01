#!/usr/bin/env bash
set -euo pipefail

# Mount MultiAgent-workflow-config for T3 Code (Antigravity global config ONLY).
# Intentionally does NOT mount into ~/.codex, ~/.cursor, or ~/.claude so
# standalone Codex/Cursor/Claude sessions never accidentally trigger T3 workflows.

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GEMINI_CONFIG_DIR="$HOME/.gemini/config"
GEMINI_RULES_DIR="$GEMINI_CONFIG_DIR/rules"
SKILLS_JSON="$GEMINI_CONFIG_DIR/skills.json"
GEMINI_MD="$GEMINI_CONFIG_DIR/GEMINI.md"
ROUTER_LINK="$GEMINI_RULES_DIR/t3-workflow-router.md"
ROUTER_SRC="$REPO_DIR/rules/t3-workflow-router.md"

mkdir -p "$GEMINI_CONFIG_DIR" "$GEMINI_RULES_DIR"

# 1. Link global router rule -> ~/.gemini/config/rules/t3-workflow-router.md AND ~/.gemini/config/GEMINI.md
# Both symlinks resolve to the exact same canonical file, so Antigravity deduplicates them automatically.
ln -sf "$ROUTER_SRC" "$ROUTER_LINK"
echo "Linked $ROUTER_LINK -> $ROUTER_SRC"

if [ -L "$GEMINI_MD" ]; then
  rm "$GEMINI_MD"
elif [ -f "$GEMINI_MD" ]; then
  BACKUP="$GEMINI_MD.bak.$(date +%Y%m%d%H%M%S)"
  echo "Backing up existing $GEMINI_MD -> $BACKUP"
  mv "$GEMINI_MD" "$BACKUP"
fi
ln -s "$ROUTER_SRC" "$GEMINI_MD"
echo "Linked $GEMINI_MD -> $ROUTER_SRC"

# 2. Register skills directory in ~/.gemini/config/skills.json (preserving existing entries if any)
python3 - "$SKILLS_JSON" "$REPO_DIR/skills" <<'PY'
import json
import os
import sys

skills_json_path = sys.argv[1]
skills_dir = sys.argv[2]
home = os.path.expanduser("~")
entry_path = "~/" + os.path.relpath(skills_dir, home) if skills_dir.startswith(home + os.sep) else skills_dir

data = {}
if os.path.exists(skills_json_path):
    with open(skills_json_path, "r", encoding="utf-8") as f:
        raw = f.read().strip()
        if raw:
            data = json.loads(raw)

entries = data.get("entries", [])
desired = {
    "path": entry_path,
    "include_only": [
        "t3-eng-workflow",
        "t3-doc-workflow",
        "t3-personal-workflow",
    ],
}

updated = False
for i, item in enumerate(entries):
    if isinstance(item, dict) and item.get("path") in (entry_path, skills_dir):
        entries[i] = desired
        updated = True
        break

if not updated:
    entries.append(desired)

data["entries"] = entries
with open(skills_json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")

print(f"Updated {skills_json_path} with entry: {entry_path}")
PY

echo "Done! Mounted T3 Code workflows for Antigravity only (~/.gemini/config)."
echo "Note: ~/.codex, ~/.cursor, and ~/.claude were intentionally left untouched."
