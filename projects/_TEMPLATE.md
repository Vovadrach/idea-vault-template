---
project: <name>                # must equal the directory name under the projects root
path: ~/Projects/<name>
type: app                      # app | service | library | tool | meta
stack: []                      # key frameworks/langs, e.g. [next, supabase, langgraph]
profiled_at: 2026-01-01        # when this card was last built/refreshed
commit: <short-sha>            # project git HEAD at profiling time (staleness check)
depends_on: []                 # other project names this one relies on
used_by: []                    # other project names that rely on this one
---

## Призначення
<one paragraph: what this project IS and the problem it solves>

## Архітектура
<distilled: main layers, data flow, runtime shape. Not exhaustive — the gist that
lets the agent reason about where a new idea fits.>

## Ключові модулі / фічі
- <module/feature> — <what it does>

## Точки входу / де що шукати   (context map)
<!-- The most valuable section: tells the agent WHERE to open code when the card
     isn't enough, so deepening is targeted instead of a full re-scan. -->
- <concern> → <relative/path/in/repo>

## Взаємозв'язки
<how this project relates to others; shared contracts, APIs, data>

## Відкриті напрями
<known areas where ideas tend to land; rough roadmap themes>
