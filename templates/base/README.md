# base — общие шаблоны проекта

Не зависят от языка/стека; используются при создании нового пет-проекта в контейнере `projects/<slug>/`.

- `project-AGENTS.md` — шаблон `projects/<slug>/AGENTS.md` (инструкции проекта в контейнере);
- `project-README.md` — шаблон README code-репозитория `projects/<slug>/<slug>/README.md`;
- `project-openspec-config.yaml` — шаблон `projects/<slug>/spec/openspec/config.yaml` (конфиг OpenSpec store);
- `adr.md` — шаблон записи о решении.

Store проекта — `projects/<slug>/spec/` с id `<slug>`; в code-репозитории каталога `openspec/` нет — только код, тесты и README. OpenSpec-команды проекта выполняются с `--store <slug>`.

Стековые шаблоны — в `templates/<stack>/` (см. [../README.md](../README.md)).
