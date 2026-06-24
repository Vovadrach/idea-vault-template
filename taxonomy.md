# Taxonomy — controlled vocabulary

The agent normalizes every idea against this registry so listing/filtering stays
reliable as the vault grows. When capturing or triaging: reuse an existing tag if
it fits; only invent a new one when nothing matches, and then ADD it here. Keep
tags lowercase, English, kebab-case, singular. This file is the single source of
truth for tags, app-areas, repos, types, and the priority/effort scales.

> This is a **starter** vocabulary. It ships intentionally thin — the lists below
> grow organically as you capture ideas. Treat every `_(extend me)_` as an
> invitation; the agent adds rows here whenever a genuinely new term appears.

## Types
- `feature`     — adds a capability to an existing app
- `project`     — large, multi-task effort (has children)
- `tool`        — standalone utility / CLI / script
- `integration` — connect to an external system / API
- `bug`         — something broken to fix
- `research`    — investigate / spike / decide (no shipping commitment)

## Priority scale
`high` · `medium` · `low`  — urgency × impact. Default `medium` until triaged.

## Effort scale
`S` (<1 day) · `M` (1–3 days) · `L` (>3 days / multi-task).  Default unset until
there's enough understanding to estimate. Drives "what to build next" together
with priority.

## App areas
<!-- which part of the product an idea touches. Add rows as new areas appear. -->
- `ui`        — user interface / screens
- `backend`   — server / API / business logic
- `infra`     — infrastructure / deploy / ops
- `auth`      — authentication / accounts
- _(extend me)_

## Projects  (idea → which project it belongs to)
<!-- Every idea has a `project:` field = a directory name under the projects root
     (default ~/Projects). Each project has a context-profile card in
     `projects/<name>.md` (architecture / features / context map). The cheap registry
     is `projects/.registry.json` (built by scripts/projects.py). Heavy code analysis
     is done by the `project-profiler` subagent, never inline. Keep in sync with
     projects/*.md.

     Add your real projects here once you start routing ideas to them, e.g.:
       - `my-app` → `~/Projects/my-app`  (app)
-->
- `idea-vault` → `~/Projects/idea-vault`  (meta, self)
- _(extend me — add your projects)_

## Categories  (the emergent architectural layer — NOT listed here)
<!-- Categories are higher-level directions/themes that crystallize FROM ideas; they
     live as evolving notes in `categories/<name>.md`, not in this static file. Ideas
     reference them via `categories: [name]`. Tags (below) stay atomic; categories sit
     ABOVE tags. The `vault-curator` subagent creates/renames/merges/splits them and
     re-sorts ideas autonomously within rules; `scripts/categories.py` keeps member
     lists + the registry. See AGENTS.md "Categories are EMERGENT". -->

## Relationship types  (used in `related: [type:id]`)
<!-- typed links between ideas so slices/bundles are meaningful. reindex.py builds
     backlinks automatically; slice.py weighs links when clustering. -->
- `relates`       — generic association (default when no type given)
- `complements`   — work well together / one enhances the other (symmetric)
- `depends-on`    — needs the other done first (directional; affects build order)
- `blocks`        — inverse of depends-on
- `duplicate-of`  — near-duplicate (triage merges these)
(Hierarchy uses `parent:`; same-surface uses the `screen:` field — see below.)

## Screens / surfaces  (`screen:` field — finer than app-area)
<!-- a concrete UI surface or endpoint several ideas may touch. Lets you take a
     slice "everything for the dashboard screen". Add rows as they appear. -->
- `dashboard`, `settings`, `login`
- _(extend me)_

## Tags
<!-- flat registry. Group loosely for readability. Reuse before inventing. -->
- sync, offline, realtime
- export, import, pdf, csv
- ui, ux, performance, refactor
- auth, accounts, security
- notifications, search, analytics
- ai-agent, copilot, memory
- _(extend me)_
