#!/usr/bin/env python3
"""PostToolUse hook guard: reindex only when something inside the vault changed.

Handles BOTH cases:
  - Write/Edit/MultiEdit/NotebookEdit → inspect the file path(s)
  - Bash (mv/rm/cp/git mv that move ideas between stages) → inspect the command
If the touched path / command references the vault, run reindex; otherwise exit
in microseconds so unrelated work in other projects is never slowed down.
"""
import json
import os
import subprocess
import sys

VAULT = os.path.abspath(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAULT_NAME = os.path.basename(VAULT)  # the vault folder name (portable, not hardcoded)

try:
    payload = json.load(sys.stdin)
except (ValueError, OSError):
    sys.exit(0)

ti = payload.get("tool_input", {}) or {}
touches_vault = False

# File-editing tools
candidates = []
for key in ("file_path", "path", "notebook_path"):
    if ti.get(key):
        candidates.append(ti[key])
for edit in ti.get("edits", []) or []:
    if isinstance(edit, dict) and edit.get("file_path"):
        candidates.append(edit["file_path"])
if any(os.path.abspath(p).startswith(VAULT) for p in candidates):
    touches_vault = True

# Bash tool: the vault path appears literally in the command (mv/git mv/rm/etc.)
cmd = ti.get("command", "")
if cmd and (VAULT_NAME in cmd or VAULT in cmd):
    touches_vault = True

if touches_vault:
    subprocess.run([sys.executable, os.path.join(VAULT, "scripts", "reindex.py")],
                   capture_output=True)
sys.exit(0)
