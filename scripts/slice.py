#!/usr/bin/env python3
"""Compute a coherent SLICE (bundle) of related ideas from .index.json.

Two modes:
  --seed <id>        cluster around one idea (weighted by shared signals + links)
  --screen/--tag/--area/--project <value>   all hot ideas sharing that attribute

Signals & weights (seed mode):
  explicit link (related/backlink, 1 hop)  5   (depends-on/blocks noted for ordering)
  explicit link, 2nd hop                   2
  same parent                              4
  same screen                              4
  same app-area                            2
  shared tag (each)                        1
  same project                             1
Only hot ideas (inbox/backlog/active) unless --all. Output: human summary + JSON
(so the agent can turn the bundle into a combined work prompt).

Usage:
  python3 scripts/slice.py --seed 2026-06-03-offline-sync
  python3 scripts/slice.py --screen order-detail
  python3 scripts/slice.py --tag sync --limit 10
"""
import json
import os
import sys

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(VAULT, ".index.json")
HOT = {"inbox", "backlog", "active"}


def split_link(s):
    if ":" in s:
        t, _, tid = s.partition(":")
        return t.strip(), tid.strip()
    return "relates", s.strip()


def links_of(e):
    """All (type, id) links touching e, both directions."""
    out = []
    for raw in e.get("related", []):
        out.append(split_link(raw))
    for raw in e.get("backlinks", []):
        out.append(split_link(raw))
    if e.get("parent"):
        out.append(("part-of", e["parent"]))
    return out


def load():
    with open(INDEX, encoding="utf-8") as f:
        return json.load(f)


def parse_args(argv):
    opts = {"limit": 8, "all": False}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--all":
            opts["all"] = True
            i += 1
        elif a.startswith("--") and i + 1 < len(argv):
            opts[a[2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    opts["limit"] = int(opts.get("limit", 8))
    return opts


def seed_cluster(idx, seed_id, include_all):
    by_id = {e["id"]: e for e in idx["ideas"]}
    seed = by_id.get(seed_id)
    if not seed:
        return None, []
    pool = [e for e in idx["ideas"]
            if e["id"] != seed_id and (include_all or e["status"] in HOT)]
    seed_tags = set(seed.get("tags", []))
    direct = {tid: lt for lt, tid in links_of(seed)}
    # 2nd-hop link ids
    second = set()
    for tid in list(direct):
        nb = by_id.get(tid)
        if nb:
            second.update(t for _, t in links_of(nb))
    second -= set(direct) | {seed_id}

    scored = []
    for e in pool:
        score, why = 0, []
        if e["id"] in direct:
            score += 5
            why.append(f"link:{direct[e['id']]}")
        elif e["id"] in second:
            score += 2
            why.append("link:2hop")
        if seed.get("parent") and e.get("parent") == seed.get("parent"):
            score += 4
            why.append("same-parent")
        if seed.get("screen") and e.get("screen") == seed.get("screen"):
            score += 4
            why.append(f"screen:{seed['screen']}")
        if seed.get("app-area") and e.get("app-area") == seed.get("app-area"):
            score += 2
            why.append(f"area:{seed['app-area']}")
        shared = seed_tags & set(e.get("tags", []))
        if shared:
            score += len(shared)
            why.append("tags:" + "/".join(sorted(shared)))
        if seed.get("project") and e.get("project") == seed.get("project"):
            score += 1
            why.append("same-project")
        if score > 0:
            scored.append((score, e, why))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return seed, scored


def attr_cluster(idx, key, val, include_all):
    field = {"screen": "screen", "tag": "tags", "area": "app-area",
             "project": "project"}[key]
    res = []
    for e in idx["ideas"]:
        if not (include_all or e["status"] in HOT):
            continue
        v = e.get(field)
        ok = (val in v) if isinstance(v, list) else (v == val)
        if ok:
            res.append(e)
    PRI = {"high": 0, "medium": 1, "low": 2}
    EFF = {"S": 0, "M": 1, "L": 2}
    res.sort(key=lambda e: (PRI.get(e.get("priority"), 3), EFF.get(e.get("effort"), 3)))
    return res


def fmt(e):
    bits = [e.get("type", "?"), e.get("priority", "?")]
    if e.get("effort"):
        bits.append(e["effort"])
    if e.get("tasks"):
        bits.append(f"{e['tasks']['done']}/{e['tasks']['total']}✓")
    return f"{e['title']} — {' · '.join(bits)}  [{e['id']}] ({e['status']})"


def main():
    opts = parse_args(sys.argv[1:])
    idx = load()
    out = {"mode": None, "seed": None, "bundle": []}

    if "seed" in opts:
        seed, scored = seed_cluster(idx, opts["seed"], opts["all"])
        if seed is None:
            print(f"seed not found: {opts['seed']}")
            return 1
        out["mode"] = "seed"
        out["seed"] = seed["id"]
        print(f"🌱 SLICE around: {fmt(seed)}")
        if not scored:
            print("  (нічого пов'язаного не знайдено)")
        for score, e, why in scored[:opts["limit"]]:
            out["bundle"].append({"id": e["id"], "title": e["title"],
                                  "score": score, "why": why, "project": e.get("project")})
            print(f"  • [{score:>2}] {fmt(e)}  ← {', '.join(why)}")
        extra = len(scored) - opts["limit"]
        if extra > 0:
            print(f"  …+{extra} слабші зв'язки")
    else:
        for key in ("screen", "tag", "area", "project"):
            if key in opts:
                res = attr_cluster(idx, key, opts[key], opts["all"])
                out["mode"] = key
                out["seed"] = opts[key]
                print(f"🍰 SLICE by {key}={opts[key]}  ({len(res)} ідей)")
                for e in res[:opts["limit"]]:
                    out["bundle"].append({"id": e["id"], "title": e["title"],
                                          "project": e.get("project")})
                    print(f"  • {fmt(e)}")
                if len(res) > opts["limit"]:
                    print(f"  …+{len(res) - opts['limit']}")
                break
        else:
            print(__doc__)
            return 2

    print("\n--JSON--\n" + json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
