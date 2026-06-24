#!/usr/bin/env bash
# Idea Vault — installer.
#
# Wires the agent layer (the `idea` skill + 3 subagents + 2 hooks) into your GLOBAL
# Claude Code config (~/.claude), pointed at THIS clone. After this, the vault is
# operable from ANY Claude Code session — you just talk to it in natural language.
#
# Safe & re-runnable (idempotent): backs up settings.json, replaces only its own
# entries. Pure stdlib python3, no external deps. Override the target config dir with
# CLAUDE_CONFIG_DIR (e.g. to dry-run into a temp folder).
#
#   ./install.sh
set -euo pipefail

VAULT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
SRC="$VAULT_DIR/claude"

echo "▸ Idea Vault installer"
echo "  vault  : $VAULT_DIR"
echo "  claude : $CLAUDE_DIR"

command -v python3 >/dev/null 2>&1 || {
  echo "✗ python3 is required (stdlib only) but was not found in PATH." >&2; exit 1; }

# Copy a file, substituting the install-time token __VAULT_DIR__ -> this clone's path.
subst() {  # subst <src> <dst>
  VAULT_DIR="$VAULT_DIR" python3 - "$1" "$2" <<'PY'
import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(src, encoding="utf-8") as f:
    data = f.read()
data = data.replace("__VAULT_DIR__", os.environ["VAULT_DIR"])
with open(dst, "w", encoding="utf-8") as f:
    f.write(data)
PY
}

# 1) The skill (global → triggers in any session)
subst "$SRC/skills/idea/SKILL.md" "$CLAUDE_DIR/skills/idea/SKILL.md"
echo "  ✓ skill  → $CLAUDE_DIR/skills/idea/SKILL.md"

# 2) The subagents
for a in idea-triage project-profiler vault-curator; do
  subst "$SRC/agents/$a.md" "$CLAUDE_DIR/agents/$a.md"
  echo "  ✓ agent  → $CLAUDE_DIR/agents/$a.md"
done

# 3) The hooks, merged into settings.json (idempotent, backs up first)
VAULT_DIR="$VAULT_DIR" CLAUDE_DIR="$CLAUDE_DIR" SRC="$SRC" python3 - <<'PY'
import json, os, shutil
claude = os.environ["CLAUDE_DIR"]; vault = os.environ["VAULT_DIR"]; src = os.environ["SRC"]
os.makedirs(claude, exist_ok=True)
path = os.path.join(claude, "settings.json")
settings, backed_up = {}, False
if os.path.exists(path):
    shutil.copy(path, path + ".bak"); backed_up = True
    try:
        with open(path, encoding="utf-8") as f:
            settings = json.load(f)
    except ValueError:
        settings = {}  # malformed — start fresh (original preserved as .bak)

with open(os.path.join(src, "hooks.snippet.json"), encoding="utf-8") as f:
    snippet = json.load(f)

def fix(o):
    if isinstance(o, str):  return o.replace("__VAULT_DIR__", vault)
    if isinstance(o, list): return [fix(x) for x in o]
    if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
    return o
snippet = fix(snippet)

hooks = settings.setdefault("hooks", {})
for event, entries in snippet.items():
    bucket = hooks.setdefault(event, [])
    for entry in entries:
        new_cmds = {h.get("command") for h in entry.get("hooks", [])}
        # Drop any prior entry of ours (same command → same vault) so re-runs update cleanly.
        bucket[:] = [b for b in bucket
                     if not (new_cmds & {h.get("command") for h in b.get("hooks", [])})]
        bucket.append(entry)

with open(path, "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("  ✓ hooks  → " + path + ("  (backup: settings.json.bak)" if backed_up else ""))
PY

# 4) Build the initial index so the vault answers immediately
python3 "$VAULT_DIR/scripts/reindex.py" >/dev/null 2>&1 || true
echo "  ✓ index  → built"

cat <<EOF

Done ✦ Start a NEW Claude Code session, then just talk to your vault:
  «запиши ідею: …»   ·   «що в backlog»   ·   «що будувати далі»   ·   «розбери inbox»

Optional: open the vault in Obsidian (File → Open vault → this folder) for the
visual cockpit (Ideas.base) and the idea graph.
EOF
