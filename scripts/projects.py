#!/usr/bin/env python3
"""Project registry: discover projects under PROJECTS_ROOT and cross-reference
their context profile cards in the vault.

For each project directory it reports:
  - whether a profile card exists in vault/projects/<name>.md
  - the project's current git HEAD vs the commit the profile was built at
    (→ "stale" when they differ, so the agent knows to refresh)

This is the cheap registry the agent reads to route an idea to a project and to
decide whether the cached profile is fresh enough. Heavy code analysis happens in
the `project-profiler` subagent, not here.

Usage:  python3 scripts/projects.py
"""
import json
import os
import subprocess
import sys

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS_DIR = os.path.join(VAULT, "projects")
# Root that holds the actual codebases. Override with $IDEA_PROJECTS_ROOT.
PROJECTS_ROOT = os.environ.get(
    "IDEA_PROJECTS_ROOT", os.path.dirname(VAULT))  # default: parent of vault (~/Projects)
REGISTRY = os.path.join(PROJECTS_DIR, ".registry.json")


def git_head(path):
    try:
        out = subprocess.run(["git", "-C", path, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or None
    except Exception:
        return None


def profile_commit(profile_path):
    """Read `commit:` and `type:` from the profile frontmatter → (commit, type)."""
    commit = ptype = None
    try:
        with open(profile_path, encoding="utf-8") as f:
            txt = f.read()
    except OSError:
        return None, None
    if not txt.startswith("---"):
        return None, None
    end = txt.find("\n---", 3)
    block = txt[3:end] if end != -1 else txt
    for line in block.splitlines():
        s = line.strip()
        if s.startswith("commit:"):
            commit = line.split(":", 1)[1].strip().strip("'\"") or None
        elif s.startswith("type:"):
            ptype = line.split(":", 1)[1].strip().strip("'\"") or None
    return commit, ptype


def main():
    os.makedirs(PROJECTS_DIR, exist_ok=True)
    projects = []
    for name in sorted(os.listdir(PROJECTS_ROOT)):
        path = os.path.join(PROJECTS_ROOT, name)
        if not os.path.isdir(path) or name.startswith("."):
            continue
        profile = os.path.join(PROJECTS_DIR, f"{name}.md")
        has_profile = os.path.isfile(profile)
        head = git_head(path)
        pcommit, ptype = profile_commit(profile) if has_profile else (None, None)
        # `meta` = the vault profiling itself; it edits its own HEAD constantly, so
        # comparing to HEAD is meaningless → never flag it stale.
        stale = bool(has_profile and head and pcommit and head != pcommit
                     and ptype != "meta")
        projects.append({
            "name": name,
            "path": path,
            "is_git": head is not None,
            "head": head,
            "has_profile": has_profile,
            "profile": os.path.relpath(profile, VAULT) if has_profile else None,
            "profiled_commit": pcommit,
            "stale": stale,
        })

    registry = {
        "root": PROJECTS_ROOT,
        "total": len(projects),
        "missing_profile": [p["name"] for p in projects if not p["has_profile"]],
        "stale": [p["name"] for p in projects if p["stale"]],
        "projects": projects,
    }
    with open(REGISTRY, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)
        f.write("\n")

    line = f"projects: {len(projects)}"
    if registry["missing_profile"]:
        line += f" | no-profile: {', '.join(registry['missing_profile'])}"
    if registry["stale"]:
        line += f" | stale: {', '.join(registry['stale'])}"
    print(line)


if __name__ == "__main__":
    sys.exit(main())
