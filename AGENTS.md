# Idea Vault — AI-native, living-document backlog

An idea/project backlog operated **entirely by an AI agent**. The human never
browses it; all interaction is natural language through the `idea` skill
(`~/.claude/skills/idea/SKILL.md`), which holds the full protocol. This is the anchor.

## Core model: catch, clarify, ground (NOT a spec, NOT a plan)
The vault is a single point where sparks of inspiration are caught and grounded to a
real project. The agent's ONE job when the user shares a thought: **record it
faithfully, clarify its essence, unfold its potential, ground it to a project** —
inventing NOTHING beyond the core idea. An idea evolves over several conversations; two
layers, kept strictly separate:
1. **`## Лог думок` is sacred** — append-only, verbatim, dated. Record EXACTLY what the
   user said, every time. Never edit or delete past entries.
2. **`## Промт` + `## Розкриття` are the agent's synthesis** — `## Промт` is the prompt-task
   sent into work: a clear, concrete request to an AI agent (what to do, how it should work,
   why), sharp and concise, no fluff. `## Розкриття` unfolds it — one coherent prose block
   giving the fuller picture for the agent (facts optional, as a secondary aid afterward).

**Target form:** every idea file is driven to ONE end state — a **complete, self-contained
formulation of a task, written as a ТЗ addressed to an AI agent**: task fully formulated,
facts clearly stated and unfolded, intent unambiguous, ready to act on. Hold the line
between WHAT/WHY (formulate completely) and HOW (the building agent derives it).

**Hard boundaries:** no subtasks / implementation steps (the agent that builds the idea
discovers its own tasks); no "open questions", doubts, risks, or edge cases (a ТЗ asserts,
it doesn't ask); invent nothing beyond the user's intent; no interrogating the user; no
full scans or architecture-quizzing for its own sake — a targeted look to understand
context (when the idea relates to something existing) is fine, but only to ground the
formulation, never to describe the implementation or label the task "augment/fix" (see
Context discipline). The agent is a catcher and clarifier of inspiration who leaves behind
a finished task brief, not an architect drawing an implementation plan.

## Every idea belongs to a PROJECT
The vault is linked to all codebases under the projects root (default `~/Projects/`,
incl. itself). Each project has a cached **context-profile card** at
`projects/<name>.md` — a distilled cache of its architecture, features, and a
"where to find what" map. This is how the agent understands an idea without
re-reading the whole codebase.

**Routing (on capture):** determine the idea's `project:`.
- If the user names it → use it.
- Else infer from the wording against the project cards / registry.
- If ambiguous → ask with a short numbered list. Never guess silently.

**Context discipline (critical):** when an idea relates to part of the project that
already exists, the agent takes a *targeted* look at how that area works and where it sits
in the architecture (what it connects to) — via the project's context map
(`projects/<name>.md`), never a full scan — **purely to understand the context and
formulate the task correctly and coherently.** This grounding is for the agent, not
content for the file: the blocks stay a clear, general task and never describe the current
implementation or label it "augment/fix". For a purely new idea with nothing relevant to
look at, capture stays lightweight. Profile cards and the `project-profiler` subagent serve
this and the build phase. Cheap registry: `projects/.registry.json` (`python3 scripts/projects.py`).

## Categories are EMERGENT and self-refining (the architectural layer)
Tags are atomic; **categories** are the higher-level directions/themes/architecture
branches that crystallize FROM accumulated ideas. They are not fixed up front:
- An idea references its direction(s) via `categories: [name]` (source of truth).
- Each category is a note at `categories/<name>.md` with an **evolving precise
  formulation** (`## Формулювання`), `aliases:` (old names after a rename), a status
  (emerging→established→merged/retired), and an append-only `## Еволюція формулювання`.
- Membership lists (`## Учасники`, `[[wikilinks]]`) are **auto-generated** by
  `scripts/categories.py` from ideas' `categories:` — never hand-edited (no drift).
- As a direction accumulates a critical mass and a sharper formulation emerges, it is
  re-thought: renamed (old name → alias), merged, or split, and ideas re-sorted. This
  is done **autonomously within rules** by the `vault-curator` subagent, which logs
  every change. `scripts/categories.py` surfaces EMERGENT clusters (tags shared by ≥3
  uncovered hot ideas) to drive this. Trigger curation on demand or on a schedule.

## Obsidian as the READ/SEE layer (not the brain)
Principle: our files are the source of truth and the agent does all thinking
(capture, classify, synthesize, slice, curate). Obsidian only VISUALIZES — it must
never become the sole place a fact lives. Two projections strengthen it:
- **Graph web**: `scripts/links.py` materializes each idea's relationships into a
  managed `## Зв'язки` block as `[[wikilinks]]` (from frontmatter `related`/`parent`/
  `categories` + computed backlinks), so the graph shows the full depends-on/complements
  web — not just category edges. Idempotent (no mtime churn). Run after `reindex.py`.
- **Cockpit**: `Ideas.base` (Obsidian Bases) gives live tables — Inbox, Backlog, Active,
  by-project, by-category. The human browses without asking the agent. Open via
  `scripts/obs.sh dash`. Status = folder, so views filter on `file.inFolder("ideas/<stage>")`.

## Obsidian integration (CONNECTED)
The vault is registered and open in the Obsidian app. Drive the GUI from a session with
`scripts/obs.sh` (wraps the `obsidian://` URI via `open`; no plugin/CLI dependency):
`obs.sh note <id> | cat <name> | project <name> | search <q> | vault`. `.obsidian/app.json`
is configured: `[[wikilinks]]`, auto-update links on rename (`alwaysUpdateLinks` — keeps
links intact when the curator renames a category), and `userIgnoreFilters` hides
`scripts/` + `_TEMPLATE.md` from graph/search. Files remain the single source of truth;
Obsidian is a navigation/graph/visual layer over them.

## Obsidian-readiness (this IS a valid Obsidian vault)
Design choices made so Obsidian / Obsidian CLI plug in later with zero migration:
- Plain markdown + YAML frontmatter; `tags:` and `aliases:` are native Obsidian props.
- Category notes link members as `[[idea-id]]` (ids = filenames) → Obsidian graph &
  backlinks "just work"; category notes act as Maps of Content (MOCs).
- `aliases:` make renames non-breaking for links and search.
- Machine artifacts are dotfiles (`.index.json`, `.registry.json`) so Obsidian ignores
  them; templates are `_TEMPLATE.md`.
- The files stay the single source of truth — Obsidian CLI becomes an extra navigation/
  search/visualization tool over the same files, not a replacement. Our scripts and
  Obsidian operate on identical markdown.

## Ideas are a connected graph — take SLICES, not just single items
Chaotic, separately-captured ideas often turn out related (same project, same screen,
complementary, or one depends on another). The vault makes that explicit so you can
pull a coherent **slice/bundle** to work on at once:
- **Typed links**: `related: [complements:id, depends-on:id, ...]` (types in taxonomy).
  `reindex.py` auto-computes **backlinks**, so any idea sees everything pointing at it.
- **Shared dimensions**: `project`, `screen` (UI surface), `app-area`, `tags`, `parent`.
- **`scripts/slice.py`** clusters around a seed idea (weighted by links + shared
  dimensions) or by an attribute (`--screen/--tag/--area/--project`) → a ranked bundle.
- On capture, proactively detect & record typed links to existing ideas, and set
  `screen` when a concrete surface is clear. This is what makes future slicing work.
- When the user wants to take something into work, propose the bundle (not just the one
  idea) and offer to assemble a single combined work prompt from it.

## Hard rules
- **One idea = one markdown file.**
- **The folder IS the status.** `ideas/<stage>/` ∈ {inbox, backlog, active, done,
  dropped}. Moving the file = changing status. There is **no `status` field** in
  frontmatter — the folder is the only source of truth.
- **Before capturing, search the index** for an existing match. If it's a refinement
  of an existing idea, APPEND to that file — don't create a duplicate.
- **Move files with `git mv`** to preserve history (vault is a git repo).
- **After any create/move/edit, reindex:** `python3 scripts/reindex.py`
  (a PostToolUse hook also does this; both for files and `mv` via Bash).
- **To list/search, read `.index.json` first.** Open a full file only when drilling
  into one idea. Content search: `rg -i <term> ideas/`.
- **Normalize tags/area/repo against `taxonomy.md`.** Reuse before inventing.

## Frontmatter schema
Core fields (always present):
```yaml
id: 2026-06-03-short-slug      # date + kebab slug; also the filename
title: Human-readable title
type: feature                  # feature | project | tool | integration | bug | research
project: my-app      # which project this lands in (dir name + projects/<name>.md)
tags: [maps, import]           # 2–4 atomic labels from taxonomy.md
priority: medium               # low | medium | high   (default medium)
created: 2026-06-03
updated: 2026-06-05            # bump on every refinement
```
Optional — add ONLY when genuinely obvious from the user's words, never forced, never
asked about:
```yaml
effort: M                      # S | M | L
app-area: orders               # from taxonomy.md
screen: order-detail           # concrete UI surface (from taxonomy.md)
repo: my-app         # codebase (from taxonomy.md)
categories: [offline-first]    # emergent direction(s); note in categories/<name>.md
parent: 2026-05-20-epic-slug   # nests under a bigger project
related: [complements:other-id, depends-on:another-id]   # typed links (see taxonomy)
blocked: "waiting on API keys" # presence = blocked, value = reason
completed: 2026-06-10          # only in done/
```
(No `status` field — the folder is the truth.)

## Body template — the canonical final form (a ТЗ for an AI agent)
```markdown
## Промт
<The prompt-task to send into work — a clear, concrete request addressed to an AI agent:
what to do, how it should work, and why, distilled from what the user said. Sharp and
concise, no fluff. The "how" stays at the level the user expressed, never an invented plan.>

## Розкриття
<Unfolds the prompt for the agent — ONE coherent block of prose giving the fuller picture:
the intended behavior in context and what "done" looks like, flowing naturally rather than
as a list, strictly within the user's intent. Optionally, a short list of task facts may
follow afterward as a secondary aid. Not implementation steps, not subtasks, not questions.>

## Лог думок   (append-only, verbatim — НІКОЛИ не редагувати минулі записи)
- 2026-06-03 — "точні слова користувача"
```
No `## Задачі`, no "open questions" — a finished task formulation, not a plan.

Cross-link to your Claude Code memory facts (the per-project `memory/` dir under
`~/.claude/projects/…`) via `related:` or inline when relevant.
