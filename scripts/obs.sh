#!/usr/bin/env bash
# Thin wrapper around the obsidian:// URI scheme so the agent can drive the Obsidian
# app from a Claude Code session — no plugins or external CLI needed (uses macOS `open`).
# The vault stays the single source of truth; this only opens views for the human.
#
# Usage:
#   obs.sh vault                 open the idea-vault
#   obs.sh note <idea-id>        open an idea note (basename, no .md)
#   obs.sh cat <category>        open a category note
#   obs.sh project <name>        open a project profile note
#   obs.sh search <query...>     open global search with a query
set -euo pipefail
# Obsidian vault name = the folder this repo was cloned into (portable, no hardcoding).
VAULT="$(basename "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)")"

enc() { python3 -c 'import sys,urllib.parse as u; print(u.quote(sys.argv[1]))' "$1"; }
go()  { open "obsidian://$1"; }

cmd="${1:-vault}"; shift || true
case "$cmd" in
  vault)   go "open?vault=$(enc "$VAULT")" ;;
  dash)    go "open?vault=$(enc "$VAULT")&file=$(enc "Ideas.base")" ;;
  note)    go "open?vault=$(enc "$VAULT")&file=$(enc "${1:?id}")" ;;
  cat)     go "open?vault=$(enc "$VAULT")&file=$(enc "categories/${1:?name}")" ;;
  project) go "open?vault=$(enc "$VAULT")&file=$(enc "projects/${1:?name}")" ;;
  search)  go "search?vault=$(enc "$VAULT")&query=$(enc "$*")" ;;
  *) echo "unknown: $cmd (vault|dash|note|cat|project|search)" >&2; exit 2 ;;
esac
echo "→ obsidian: $cmd ${*:-}"
