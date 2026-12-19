#!/usr/bin/env bash
# PostToolUse hook: after an agent writes or edits a .py file, apply Ruff formatting and safe
# fixes to that file, so style never needs a separate turn. Fail-open: always exits 0, so a
# missing uv or a Ruff hiccup never blocks the agent. `make check` remains the real gate.
set -u
input=$(cat)
file=$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null)
case "$file" in
  *.py) ;;
  *) exit 0 ;;
esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
command -v uv >/dev/null 2>&1 || exit 0
uv run --frozen ruff format --quiet "$file" >/dev/null 2>&1
uv run --frozen ruff check --fix --quiet "$file" >/dev/null 2>&1
exit 0
