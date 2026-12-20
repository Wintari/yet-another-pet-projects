# Агентное окружение

Проверено 2026-12-20 на этой машине:

- DeepSeek Harness 0.3.0-rc.4 (desktop);
- Node.js 22.20.0;
- OpenSpec CLI 2.4.1, установлен глобально через npm;
- профиль OpenSpec: `custom` (core-набор + `verify`), в проекте `skillsScope: project`.

## Что настроено

- OpenSpec инициализирован в корне: `openspec/specs/`, `openspec/changes/`, `openspec/config.yaml`.
- Скиллы OpenSpec стоят в `.agents/skills/`: `openspec`, `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-update-change`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-verify-change`.
- Там же локальный скилл `new-pet-project` — заводит новый проект по шаблону.
- `AGENTS.md` в корне — постоянный контракт для агентов.
- CI: `.github/workflows/openspec-validate.yml` запускает `openspec validate --all` на push и pull request.

## Как это видит DSH

- Корень проекта — ближайший предок с `.git`, то есть корень этого репозитория.
- Скиллы DSH читает из `<projectRoot>/.agents/skills`; `.dsh/skills` (если появится) имеет более высокий приоритет и может перекрыть одноимённый скилл. Здесь `.dsh/skills` не используется.
- `AGENTS.md` DSH подгружает из корня проекта до текущего каталога. `AGENTS.local.md` и `CLAUDE.local.md` — личные оверлеи, они в `.gitignore`.
- CLI должен быть в PATH: OpenSpec-скиллы вызывают команду `openspec`.

## Проверить

```powershell
openspec --version
openspec config list
openspec list --specs
openspec validate --all
```

В чате DSH набери `/openspec` — роутер должен загрузиться и показать состояние. Если каталог скиллов не обновился, открой новый чат.

## Обновить

```powershell
npm install -g @fission-ai/openspec@latest
openspec update
openspec --version
```

`openspec update` запускается из корня репозитория и обновляет скиллы до версии установленного CLI. Сгенерированные `openspec-*` скиллы не редактируй вручную — правки в `openspec/config.yaml` и `docs/` переживут обновление.

Профиль OpenSpec — машинная настройка (не коммитится). Сейчас включены `propose`, `explore`, `apply`, `update`, `sync`, `archive`, `verify` из `%APPDATA%\openspec\config.json`. Добавить или убрать workflow:

```powershell
openspec config profile   # интерактивный выбор
openspec update           # применить в этом репозитории
```

## Ограничения и заметки

- Один OpenSpec-корень на весь репозиторий. Не запускай `openspec init` в `projects/<slug>/`: DSH не увидит вложенные `.agents/skills` без отдельной настройки `customSkillDirs` у плагина `skill-filesystem`.
- `openspec validate` проверяет структуру, а не соответствие коду. Соответствие подтверждают тесты, ревью и проверки из `## Checks`.
- OpenSpec CLI по умолчанию собирает анонимную статистику. Отключить: `openspec config set telemetry.enabled false`.
