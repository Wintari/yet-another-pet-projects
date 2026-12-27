# Реестр проектов

Каждый пет-проект — отдельный Git-репозиторий. Машиночитаемый список — [`projects.json`](../projects.json): `slug`, полный `repo` (clone URL), `description`, `status`. Контейнер проекта — `projects/<slug>/`: в нём `AGENTS.md`, `spec/` (OpenSpec store с id `<slug>`) и `.agents/skills/`; code-репозиторий лежит глубже, в `projects/<slug>/<slug>/`, и в хаб не коммитится.

<!-- BEGIN PROJECTS -->
| Slug | Репозиторий | Статус | Описание |
|---|---|---|---|
| `yet-another-cpp-utils` | `git@github.com:Wintari/yet-another-cpp-utils.git` | `active` | C++20 utility libraries and a reusable CMake module |
| `fast-diam` | `git@github.com:Wintari/fastDiam.git` | `design` | C++20 Diameter codec, typed message model, routing and schema generator |
<!-- END PROJECTS -->

Статусы: `idea` → `design` → `prototype` → `active` → `paused` → `archived`.

Команды из корня:

```powershell
python scripts/projects.py list
python scripts/projects.py sync       # клонировать отсутствующие и fast-forward существующие
python scripts/projects.py status     # ветка и изменения по клонам
python scripts/projects.py add <slug> <full-repo-url> --description "..." --status idea
python scripts/projects.py render     # перегенерировать таблицу выше
python scripts/projects.py check      # проверить манифест и таблицу (CI)
```

`repo` — полный clone URL, который понимает `git clone`: HTTPS, SSH, self-hosted GitLab, `file://` и т. п. Скрипт не разбирает хост и не достраивает URL. Для HTTPS-ссылок таблица делает кликабельную ссылку, SSH-строки показываются кодом.

У каждого проекта свой OpenSpec store `projects/<slug>/spec/` с id `<slug>`: внутри `spec/openspec/` и `spec/.openspec-store/store.yaml`; он коммитится в хаб. В code-репозитории каталога `openspec/` нет — только код, тесты и README. Команды OpenSpec для проекта выполняй с `--store <slug>` из контейнера, корня хаба или cwd code-репозитория: без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не store. В корневом `openspec/` остаются только изменения самого хаба.
