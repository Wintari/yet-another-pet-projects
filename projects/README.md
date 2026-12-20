# Реестр проектов

Каждый пет-проект — отдельный Git-репозиторий. Машиночитаемый список — [`projects.json`](../projects.json): `slug`, полный `repo` (clone URL), `description`, `status`. Локальные клоны кладутся в `projects/<slug>/` и в этот репозиторий не коммитятся.

<!-- BEGIN PROJECTS -->
| Slug | Репозиторий | Статус | Описание |
|---|---|---|---|
| — | Пока нет проектов | — | — |
<!-- END PROJECTS -->

Статусы: `idea` → `design` → `prototype` → `active` → `paused` → `archived`.

Команды из корня:

```powershell
node scripts/projects.mjs list
node scripts/projects.mjs sync       # клонировать отсутствующие и fast-forward существующие
node scripts/projects.mjs status     # ветка и изменения по клонам
node scripts/projects.mjs add <slug> <full-repo-url> --description "..." --status idea
node scripts/projects.mjs render     # перегенерировать таблицу выше
node scripts/projects.mjs check      # проверить манифест и таблицу (CI)
```

`repo` — полный clone URL, который понимает `git clone`: HTTPS, SSH, self-hosted GitLab, `file://` и т. п. Скрипт не разбирает хост и не достраивает URL. Для HTTPS-ссылок таблица делает кликабельную ссылку, SSH-строки показываются кодом.

У каждого проекта свой OpenSpec-корень: `projects/<slug>/openspec/` (коммитится в его репозиторий). В корневом `openspec/` остаются только изменения самого хаба.
