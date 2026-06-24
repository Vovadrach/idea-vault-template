#!/usr/bin/env python3
"""SessionStart hook: refresh the index and print a one-line backlog banner.

Surfaces idea status into the agent's context every session so nothing rots
silently. Stays silent if the vault is empty. Flags ideas going stale (inbox or
backlog untouched for STALE_DAYS+).
"""
import json
import os
import subprocess
import sys
from datetime import date

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(VAULT, ".index.json")
STALE_DAYS = 21

subprocess.run([sys.executable, os.path.join(VAULT, "scripts", "reindex.py")],
               capture_output=True)

try:
    with open(INDEX, encoding="utf-8") as f:
        idx = json.load(f)
except (OSError, ValueError):
    sys.exit(0)

if not idx.get("total"):
    sys.exit(0)

c = idx.get("counts", {})
inbox, backlog, active = c.get("inbox", 0), c.get("backlog", 0), c.get("active", 0)
blocked = sum(1 for e in idx["ideas"] if e.get("blocked"))

stale = 0
today = date.today()
for e in idx["ideas"]:
    if e.get("status") in ("inbox", "backlog") and e.get("mtime"):
        try:
            age = (today - date.fromisoformat(e["mtime"])).days
            if age >= STALE_DAYS:
                stale += 1
        except ValueError:
            pass

parts = [f"💡 Idea Vault — inbox:{inbox} backlog:{backlog} active:{active}"]
if blocked:
    parts.append(f"⛔blocked:{blocked}")
if stale:
    parts.append(f"⚠️{stale} протухають (>{STALE_DAYS}д)")
parts.append("→ skill `idea`")
print(" ".join(parts))
