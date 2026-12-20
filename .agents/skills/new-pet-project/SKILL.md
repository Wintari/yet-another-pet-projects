---
name: new-pet-project
description: Start a new pet project in this root repo. Scaffolds projects/<slug>/README.md from the template, registers the project in projects/README.md, and suggests the first OpenSpec change. Use when the user wants to add or start a new pet project.
---

# Новый пет-проект

Заводит каркас проекта в `projects/<slug>/`. Не пишет код приложения.

## Шаги

1. Определи `slug`.
   - Возьми из аргументов пользователя или предложи kebab-case из названия и подтверди, если неоднозначно.
   - Формат: `^[a-z0-9]+(?:-[a-z0-9]+)*$`, до 48 символов. Не `readme`, не `template`.
   - Если `projects/<slug>/` уже существует — остановись и скажи об этом.
2. Прочитай `docs/templates/project-README.md` и `projects/README.md`.
3. Создай `projects/<slug>/README.md` по шаблону. Заполни:
   - заголовок — человекочитаемое название;
   - `Slug` — `<slug>`;
   - `Статус` — `idea`;
   - `Стек` — `TBD`, если пользователь не назвал стек;
   - `Цель` — одним-двумя предложениями из идеи пользователя;
   - `Не-цели` — оставь заготовку, если пользователь их не назвал;
   - `## Checks` — оставь «Пока нет — добавить вместе с первым кодом.»
4. Добавь строку в таблицу `projects/README.md` (если есть строка-заглушка «Пока нет проектов» — замени её):

   | Slug | Проект | Статус | Спека |
   |---|---|---|---|
   | `<slug>` | <Название> | `idea` | — |

   Строки держи по алфавиту slug.
5. Ничего не запускай в `openspec/` и не создавай код, манифесты или зависимости. Предложи следующий шаг:
   `/openspec-propose <slug>-bootstrap <краткое описание первой задачи>`.
6. Покажи созданные файлы. Не делай `git add`/`git commit` без просьбы.

## Границы

- Только `projects/<slug>/README.md` и строка в `projects/README.md`.
- Не трогай `AGENTS.md`, `openspec/` и другие проекты.
