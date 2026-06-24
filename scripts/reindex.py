#!/usr/bin/env python3
"""Rebuild .index.json from the frontmatter + body of every idea file.

Dependency-free (stdlib only). The folder under ideas/<stage>/ is the single
source of truth for status — there is NO status field in frontmatter. The agent
reads this index instead of opening every file; full detail lives in the files.

Usage:  python3 scripts/reindex.py
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDEAS = os.path.join(VAULT, "ideas")
INDEX = os.path.join(VAULT, ".index.json")

# Lifted into the index. Keep small — the index must stay cheap to read.
SCALAR_FIELDS = ["id", "title", "type", "priority", "effort", "project",
                 "app-area", "screen", "repo", "parent", "created", "updated",
                 "completed", "blocked"]
LIST_FIELDS = ["tags", "related", "categories"]

# Stages whose ideas are "hot" (shown by default). done/dropped are archival.
HOT_STAGES = {"inbox", "backlog", "active"}

CHECK_OPEN = re.compile(r"^\s*[-*]\s+\[ \]\s+")
CHECK_DONE = re.compile(r"^\s*[-*]\s+\[[xX]\]\s+")


def parse(text):
    """Return (frontmatter_dict, body_str). Minimal YAML subset:
    `key: value` and `key: [a, b, c]` inline lists; no nesting."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block = text[3:end].strip("\n")
    body = text[end + 4:]
    data = {}
    for line in block.splitlines():
        line = line.rstrip()
        if not line or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, _, val = line.partition(":")
        key, val = key.strip(), val.strip()
        if val.startswith("["):
            end = val.find("]")
            inner = val[1:end] if end != -1 else val[1:]
            items = [v.strip().strip("'\"") for v in inner.split(",")]
            data[key] = [v for v in items if v]
        else:
            h = val.find(" #")          # strip inline YAML comment
            if h != -1:
                val = val[:h]
            data[key] = val.strip().strip("'\"")
    return data, body


def task_progress(body):
    done = open_ = 0
    for line in body.splitlines():
        if CHECK_DONE.match(line):
            done += 1
        elif CHECK_OPEN.match(line):
            open_ += 1
    total = done + open_
    return {"done": done, "total": total} if total else None


def main():
    entries = []
    if os.path.isdir(IDEAS):
        for stage in sorted(os.listdir(IDEAS)):
            stage_dir = os.path.join(IDEAS, stage)
            if not os.path.isdir(stage_dir):
                continue
            for fn in sorted(os.listdir(stage_dir)):
                if not fn.endswith(".md"):
                    continue
                path = os.path.join(stage_dir, fn)
                with open(path, encoding="utf-8") as f:
                    fm, body = parse(f.read())
                e = {"file": os.path.relpath(path, VAULT), "status": stage}
                for k in SCALAR_FIELDS:
                    if k in fm:
                        e[k] = fm[k]
                for k in LIST_FIELDS:
                    if fm.get(k):
                        e[k] = fm[k]
                e.setdefault("id", os.path.splitext(fn)[0])
                e.setdefault("title", e["id"])
                tp = task_progress(body)
                if tp:
                    e["tasks"] = tp
                # mtime → staleness without needing a manual `updated` field
                e["mtime"] = datetime.fromtimestamp(
                    os.path.getmtime(path), timezone.utc).date().isoformat()
                entries.append(e)

    # Backlinks: if A declares `related: [type:B]`, give B an incoming link from A.
    # `parent:` also contributes a part-of backlink to the parent. Lets any idea see
    # everything connected to it from a single index read.
    by_id = {e["id"]: e for e in entries}

    def split_link(s):  # "type:id" → (type, id); bare "id" → ("relates", id)
        if ":" in s:
            t, _, tid = s.partition(":")
            return t.strip(), tid.strip()
        return "relates", s.strip()

    for e in entries:
        for raw in e.get("related", []):
            ltype, tid = split_link(raw)
            tgt = by_id.get(tid)
            if tgt is not None:
                tgt.setdefault("backlinks", []).append(f"{ltype}:{e['id']}")
        par = e.get("parent")
        if par and par in by_id:
            by_id[par].setdefault("backlinks", []).append(f"part-of:{e['id']}")

    by_stage, by_project, by_category = {}, {}, {}
    for e in entries:
        by_stage[e["status"]] = by_stage.get(e["status"], 0) + 1
        if e["status"] in HOT_STAGES:
            proj = e.get("project", "—")
            by_project[proj] = by_project.get(proj, 0) + 1
            for cat in e.get("categories", []):
                by_category[cat] = by_category.get(cat, 0) + 1

    index = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "total": len(entries),
        "hot": sum(v for k, v in by_stage.items() if k in HOT_STAGES),
        "counts": by_stage,
        "by_project": by_project,
        "by_category": by_category,
        "ideas": entries,
    }
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write("\n")

    counts_str = ", ".join(f"{k}:{v}" for k, v in sorted(by_stage.items())) or "empty"
    print(f"reindexed {len(entries)} ideas → .index.json  [{counts_str}]")


if __name__ == "__main__":
    sys.exit(main())
