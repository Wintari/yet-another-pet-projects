# OpenSpec в этом репозитории

- `specs/` — постоянные capability-спеки. Источник истины о текущем поведении.
- `changes/` — активные change-планы: proposal, delta-спеки, design, tasks.
- `changes/archive/` — архив завершённых change. История, не источник истины.
- `config.yaml` — язык артефактов, правила и контекст для агента.

Процесс и команды: [docs/WORKFLOW.md](../docs/WORKFLOW.md). Окружение: [docs/ENVIRONMENT.md](../docs/ENVIRONMENT.md).

Быстрые команды:

```powershell
openspec list
openspec list --specs
openspec validate --all
```
