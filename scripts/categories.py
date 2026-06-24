#!/usr/bin/env python3
"""Category (theme/MOC) maintenance — the self-refining sorting layer.

Source of truth for membership is each idea's `categories: [name]` frontmatter.
This script:
  1. Regenerates the `## Учасники` `[[wikilink]]` block in every categories/<name>.md
     from the index (so the Obsidian graph always reflects reality; no drift).
  2. Detects EMERGENT clusters: tags shared by >= EMERGE_MIN hot ideas that are not
     yet covered by any category → suggestions for the curator to crystallize.
  3. Writes categories/.registry.json (canonical names, aliases, counts, suggestions).

Heavy re-conceptualization (naming, merging, splitting, re-sorting) is done by the
`vault-curator` subagent; this script is the cheap, deterministic plumbing.

Usage:  python3 scripts/categories.py
"""
import json
import os
import re
import sys

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS_DIR = os.path.join(VAULT, "categories")
INDEX = os.path.join(VAULT, ".index.json")
REGISTRY = os.path.join(CATS_DIR, ".registry.json")
EMERGE_MIN = 3
HOT = {"inbox", "backlog", "active"}

MEMBERS_RE = re.compile(
    r"(<!-- members:auto.*?-->)(.*?)(<!-- /members -->)", re.DOTALL)


def parse_fm(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    block = text[3:end] if end != -1 else ""
    fm = {}
    for line in block.splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if v.startswith("["):
            end = v.find("]")
            inner = v[1:end] if end != -1 else v[1:]
            fm[k] = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()]
        else:
            h = v.find(" #")            # strip inline YAML comment
            if h != -1:
                v = v[:h]
            fm[k] = v.strip().strip("'\"")
    return fm


def load_index():
    with open(INDEX, encoding="utf-8") as f:
        return json.load(f)


def main():
    os.makedirs(CATS_DIR, exist_ok=True)
    idx = load_index()
    ideas = idx["ideas"]

    cat_files = [f for f in sorted(os.listdir(CATS_DIR))
                 if f.endswith(".md") and not f.startswith("_")]

    categories, covered_names = [], set()
    for fn in cat_files:
        path = os.path.join(CATS_DIR, fn)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        fm = parse_fm(text)
        name = fm.get("category", os.path.splitext(fn)[0])
        aliases = fm.get("aliases", []) if isinstance(fm.get("aliases"), list) else []
        names = {name, *aliases}
        covered_names |= names

        members = [e for e in ideas
                   if names & set(e.get("categories", []))]
        members.sort(key=lambda e: e["id"])
        lines = [f"- [[{e['id']}]] — {e.get('title', e['id'])} ({e['status']})"
                 for e in members] or ["_(поки порожньо)_"]
        block = "\n".join(lines)
        new_text, n = MEMBERS_RE.subn(
            lambda m: f"{m.group(1)}\n{block}\n{m.group(3)}", text)
        if n and new_text != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_text)
        categories.append({
            "category": name, "aliases": aliases,
            "status": fm.get("status", "emerging"),
            "members": len(members), "file": os.path.relpath(path, VAULT),
        })

    # Emergent clusters: tags carried by >= EMERGE_MIN hot ideas, where those ideas
    # are not yet (all) covered by some category.
    tag_ideas = {}
    for e in ideas:
        if e["status"] not in HOT:
            continue
        already = bool(set(e.get("categories", [])) & covered_names)
        for t in e.get("tags", []):
            tag_ideas.setdefault(t, {"ids": [], "uncovered": 0})
            tag_ideas[t]["ids"].append(e["id"])
            if not already:
                tag_ideas[t]["uncovered"] += 1
    suggestions = [
        {"tag": t, "ideas": d["ids"], "uncovered": d["uncovered"]}
        for t, d in tag_ideas.items()
        if len(d["ids"]) >= EMERGE_MIN and d["uncovered"] >= EMERGE_MIN
        and t not in covered_names
    ]
    suggestions.sort(key=lambda s: -s["uncovered"])

    registry = {
        "total": len(categories),
        "categories": categories,
        "emergent_suggestions": suggestions,
    }
    with open(REGISTRY, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)
        f.write("\n")

    msg = f"categories: {len(categories)}"
    if suggestions:
        msg += " | emergent: " + ", ".join(
            f"{s['tag']}({s['uncovered']})" for s in suggestions[:5])
    print(msg)


if __name__ == "__main__":
    sys.exit(main())
