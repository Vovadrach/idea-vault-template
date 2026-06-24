# 💡 Idea Vault

**An AI-native idea backlog operated entirely by a Claude Code agent.**

You never edit files by hand. You just *talk* — in a Claude Code session you say a
thought ("I want to add X", "what should I build next?", "triage my inbox") and the
agent captures it verbatim, sharpens it into a self-contained task brief, routes it to
the right project, and files it. [Obsidian](https://obsidian.md) (optional) is the
read-only window onto the result — live tables and an idea graph.

This repository is a **clean starter template**. Clone it, run one installer, and it
becomes *your* vault, wired to *your* projects on *your* machine. Nothing here is tied
to any particular company or codebase.

---

## What you get

- **One idea = one markdown file.** The folder it sits in *is* its status
  (`inbox → backlog → active → done / dropped`). No status field, no database.
- **A capture agent** (the `idea` skill) — the full protocol for catching, clarifying,
  and grounding ideas. Triggers automatically when you share a thought in any session.
- **Three subagents** that do the heavy work in isolated context:
  - `idea-triage` — batch-enrich the inbox and move items to the backlog.
  - `project-profiler` — build a compact "context card" for one of *your* codebases so
    ideas can be routed and reasoned about without re-reading the whole repo.
  - `vault-curator` — let higher-level **categories** (themes/directions) emerge from
    your accumulated ideas, then rename/merge/split them as they sharpen.
- **A few stdlib-only Python scripts** that keep cheap indexes fresh (no dependencies).
- **Two Claude Code hooks**: a one-line backlog banner at session start, and an
  automatic reindex whenever the vault changes.
- **Obsidian integration** (optional): an `Ideas.base` cockpit (Inbox / Backlog /
  Active / by-project / by-category tables) and a materialized link graph.

The mental model in one line: **catch → clarify → ground.** The vault holds a finished
*task brief* for each idea — not a loose note, and not an implementation plan.

---

## Requirements

- [Claude Code](https://claude.com/claude-code) (the CLI / app).
- `python3` (standard library only — nothing to `pip install`).
- *(optional)* [Obsidian](https://obsidian.md), if you want the visual cockpit + graph.

---

## Install

```bash
git clone https://github.com/<you>/idea-vault-template.git ~/Projects/idea-vault
cd ~/Projects/idea-vault
./install.sh
```

`install.sh` wires the agent layer into your **global** Claude Code config (`~/.claude`),
pointed at this clone, so the vault works from *any* session:

- copies the `idea` skill → `~/.claude/skills/idea/`
- copies the 3 subagents → `~/.claude/agents/`
- merges the 2 hooks into `~/.claude/settings.json` (it **backs the file up** first and
  only touches its own entries — safe to re-run)
- builds the initial index

> You can clone into any folder name you like — the scripts locate themselves and the
> Obsidian vault name follows the folder. Re-run `./install.sh` if you ever move the clone.

Then start a **new** Claude Code session and just talk:

```
запиши ідею: автозбереження чернеток на дашборді
що в backlog?
що будувати далі?
розбери inbox
```

(The agent converses in your language — examples above are Ukrainian; English works too.)

---

## Connect it to your own projects

Every idea belongs to a **project**. By default the vault looks for your codebases in
`~/Projects/` (override with the `IDEA_PROJECTS_ROOT` env var).

1. Tell the agent which project an idea is for ("...in my-app") — or let it infer from
   your wording. If it's unsure, it asks once.
2. The first time it needs deep context about one of your codebases, it spawns
   `project-profiler`, which writes a compact card to `projects/<name>.md`. That card —
   architecture + a "where to find what" map — is how the agent understands your code
   without re-scanning it on every idea.
3. Add your projects to the `## Projects` list in [`taxonomy.md`](taxonomy.md) as they
   appear (the agent does this for you when routing).

The shipped `projects/idea-vault.md` is an example profile card (the vault profiling
itself). Your real projects get the same treatment.

---

## How it's organized

```
AGENTS.md            ← the protocol anchor (the full model & rules)
taxonomy.md          ← controlled vocabulary (types/tags/areas/screens/scales)
Home.md              ← Obsidian landing note
Ideas.base           ← Obsidian "Bases" cockpit (live tables)
ideas/               ← one idea = one .md; the subfolder is its status
  inbox/ backlog/ active/ done/ dropped/
projects/            ← per-project context cards (+ _TEMPLATE.md)
categories/          ← emergent direction notes (+ _TEMPLATE.md)
scripts/             ← stdlib-only engine (reindex, links, categories, slice, …)
claude/              ← the agent layer that install.sh deploys into ~/.claude
  skills/idea/SKILL.md
  agents/{idea-triage,project-profiler,vault-curator}.md
  hooks.snippet.json
install.sh           ← one-shot wiring of the agent layer to this clone
```

The files are always the single source of truth. Scripts and Obsidian both read the
same markdown — neither is the brain; the agent is.

---

## Notes

- **Customize freely.** Read [`AGENTS.md`](AGENTS.md) to understand the model, then bend
  `taxonomy.md`, the templates, and the skill to your own workflow.
- **Manual reindex** (rarely needed; hooks do it automatically):
  `python3 scripts/reindex.py && python3 scripts/links.py`
- **Uninstall**: remove `~/.claude/skills/idea/`, the three `~/.claude/agents/*.md`, and
  the two hook entries from `~/.claude/settings.json` (a `.bak` from install is alongside it).
