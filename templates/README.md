# Шаблоны стеков

Здесь лежат шаблоны и живые практики для конкретных языков и стеков. Корневые документы и `AGENTS.md` намеренно не знают деталей конкретного языка: всё стековое — в `templates/<stack>/`.

| Стек | Шаблон | Практики |
|---|---|---|
| C++ | [cpp/README.md](cpp/README.md) | [cpp/PRACTICES.md](cpp/PRACTICES.md) |

Общие (независимые от стека) шаблоны проекта — [templates/base/](base/README.md): README code-репозитория, `AGENTS.md` контейнера, OpenSpec store-конфиг, ADR.

## Как добавить новый стек

1. Создай `templates/<stack>/` (kebab-case: `rust`, `python`, `go`...).
2. Положи `README.md`: что копировать в проект и какими командами проверять (для `## Checks`).
3. Заведи `PRACTICES.md` — живой список практик именно этого стека (структуру можно взять из `cpp/PRACTICES.md`).
4. Положи файлы шаблона (конфиги, скрипты и т. п.).
5. Добавь строку в таблицу выше.
6. Не добавляй детали стека в корневые README/AGENTS/WORKFLOW/ENVIRONMENT — только ссылку на этот индекс.

Если практика общая для всех стеков — она идёт в `docs/`; если специфична — в `templates/<stack>/PRACTICES.md`.

Основание: [docs/adr/0003-stack-templates.md](../docs/adr/0003-stack-templates.md).
