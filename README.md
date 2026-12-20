# yet-another-pet-projects

Корневой репозиторий для пет-проектов и небольших библиотек. Единого приложения здесь нет: у каждого проекта своя папка, а общие правила, спецификации и агентные скиллы живут в корне.

Сейчас это стартовый каркас: проектов ещё нет.

## Структура

| Путь | Назначение |
|---|---|
| `projects/<slug>/` | Один пет-проект: код, тесты и собственный README. |
| [`projects/README.md`](projects/README.md) | Реестр проектов. |
| [`openspec/`](openspec/) | OpenSpec: постоянные спеки и активные change-планы. |
| [`docs/`](docs/) | Общие соглашения, шаблоны и заметки об окружении. |
| [`.agents/skills/`](.agents/skills/) | Скиллы DeepSeek Harness: OpenSpec и локальные. |
| [`AGENTS.md`](AGENTS.md) | Контракт для агентов; DSH загружает его автоматически. |

## Как работать

Открой корень репозитория в DeepSeek Harness (DSH) и используй скиллы:

- `/openspec` — роутер: спроси, что делать дальше, или опиши задачу словами;
- `/openspec-explore` — обсудить идею до плана;
- `/openspec-propose <change-id>` — создать change-план (proposal, delta-спеки, design, tasks);
- `/openspec-apply-change <change-id>` — реализовать задачи;
- `/openspec-verify-change <change-id>` — проверить реализацию против плана;
- `/openspec-archive-change <change-id>` — влить дельты в постоянные спеки и отправить change в архив;
- `/new-pet-project <slug> <идея>` — завести новый пет-проект по шаблону.

Нетривиальное изменение поведения идёт через OpenSpec. Мелкие правки (опечатка, форматирование) можно делать напрямую. Полный процесс — [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Проверка

```powershell
openspec validate --all
openspec list --specs
```

Эти же проверки OpenSpec запускаются в GitHub Actions на каждый push и pull request (`.github/workflows/openspec-validate.yml`).

## Окружение

- DSH читает [AGENTS.md](AGENTS.md) и скиллы из `.agents/skills/`.
- OpenSpec CLI 2.4.1 установлен глобально; скиллы подключены в project scope (`skillsScope: project`).
- В машинный профиль OpenSpec добавлен workflow `verify`; остальные опциональные workflow выключены.
- Установка, обновление и детали — [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md).
