# Tasks

## 1. Tests first

- [x] 1.1 `avpDecoderTests.cpp`: перевернуть отложенные сценарии — duplicate Optional → `AvpOccursTooManyTimesError` (maximum 1); numbers=4 при max=3 → TooMany; numbers=0 при min=1 → TooFew; numbers=3 (max) → успех.
- [x] 1.2 `avpTests.cpp`: static_assert, что `Optional::get()` недоступен и что `value()`/`valueOrNew()` доступны; обновить тесты, использовавшие `optional.get()`.
- [x] 1.3 Обновить все оставшиеся `optional.get()` в тестах на `value()`/`valueOrNew()`/`operator*`; убедиться, что новые cardinality-ограничения не ломают валидные фикстуры.

## 2. Implementation

- [x] 2.1 `avp.hpp`: добавить `isRepeated` в `Required`/`Optional`/`Repeated`; убрать `Optional::get()` и скрыть inherited; `AvpFieldLookup`/`makeFieldLookup` расширить `isRepeated`.
- [x] 2.2 `avpDecoder.hpp`: отказ duplicate singular, проверка `maxValue` перед `emplaceBack`, проверка `minCount` после цикла.
- [x] 2.3 Убедиться, что `Repeated`-поля не считаются дубликатами, а `optional`/`required` с max1 — считаются; проверить границы Min/Max включительно.

## 3. Verification

- [x] 3.1 Debug `ctest` all pass; ASan `ctest` all pass.
- [x] 3.2 `runClangFormat.py`, `runClangTidy.py --build-dir build`, `runCppcheck.py --build-dir build`, `generator/generate.py --check`, `openspec validate --all --store fast-diam` pass.
- [x] 3.3 Review diff; update spec and archive after verification.

## Workflow follow-up

- Commit on feature branch/PR; squash merge; verify + archive the change.