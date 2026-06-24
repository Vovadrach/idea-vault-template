---
project: idea-vault
path: ~/Projects/idea-vault
type: meta
stack: [markdown, python-stdlib, claude-code-skill, obsidian-bases]
profiled_at: 2026-01-01
commit: meta
depends_on: []
used_by: []
---

## Призначення
AI-native backlog для ідей/проєктів/фіч, яким керує виключно агент через глобальний
скіл `idea`. Користувач диктує думки природною мовою; агент фіксує дослівно і
прогресивно структурує. Obsidian — шар читання/перегляду. Self-referential: ідеї про
сам vault теж тут. (Це приклад картки-профілю — твої реальні проєкти отримають такі ж
картки через subagent `project-profiler`.)

## Архітектура
Файлове сховище (без БД). Одна ідея = живий markdown-документ (вербатим-лог + синтез).
Папка `ideas/<stage>/` = статус. Python-скрипти (stdlib) тримають дешеві індекси;
хуки Claude Code тримають їх свіжими; subagent'и роблять важку роботу в ізоляції;
Obsidian читає ті самі файли. Чотири шари: ідеї → проєкти (контекст) → зв'язки (граф)
→ категорії (емерджентна таксономія).

## Ключові модулі / фічі
- `ideas/{inbox,backlog,active,done,dropped}/` — стадії (папка = статус)
- `projects/*.md` — картки контексту проєктів (+ `.registry.json`)
- `categories/*.md` — емерджентні напрями (членство з `categories:`; `[[links]]` авто)
- `taxonomy.md` — словник (теги/екрани/area/типи/зв'язки/шкали)
- `Ideas.base` — Obsidian Bases кокпіт (Inbox/Backlog/Active/проєкти/напрями)
- scripts: `reindex` · `links` · `categories` · `projects` · `slice` · `session_banner`
  · `reindex_guard` · `obs.sh`
- агентний шар (вкладений у репо, ставиться `install.sh`): skill `claude/skills/idea/`
  · agents `idea-triage`, `project-profiler`, `vault-curator`

## Точки входу / де що шукати   (context map)
- протокол агента → `AGENTS.md` + `claude/skills/idea/SKILL.md`
- схема індексу ідей / прогрес задач → `scripts/reindex.py`
- зрізи/пакети → `scripts/slice.py`; граф у Obsidian → `scripts/links.py`
- емерджентні категорії → `scripts/categories.py` + `claude/agents/vault-curator.md`
- реєстр проєктів / staleness → `scripts/projects.py`
- Obsidian-міст → `scripts/obs.sh`, `.obsidian/app.json`, `Ideas.base`
- хуки → `claude/hooks.snippet.json` (SessionStart банер + PostToolUse reindex)
- встановлення агентного шару → `install.sh`

## Взаємозв'язки
Зв'язаний з усіма проєктами під `~/Projects/` через `projects/<name>.md`; кожна ідея
маршрутизується полем `project:`. Профілює сам себе (ця картка, `type: meta` — не
перевіряється на staleness).

## Відкриті напрями
Семантичний пошук при зростанні; Notion-дзеркало для перегляду; Advanced URI для
фокусу графа; віддалений git-бекап.
