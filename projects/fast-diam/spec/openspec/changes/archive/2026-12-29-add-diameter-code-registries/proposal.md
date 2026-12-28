## Why

Генератор не проверял, существуют ли используемые Application-ID, command codes и AVP codes в официальных реестрах. Нужны два reviewed JSON-реестра — RFC 6733 и TS 29.230 — и отдельный validator без превращения реестров в источник C++-типов.

## What Changes

- Добавлены `sources/rfc6733-registry.json` и `sources/ts29230-registry.json`
- Добавлена загрузка всех `sources/*.md` (multi-source) и всех `*-enumerations.json`/`*-registry.json`.
- `registry_issues()` проверяет AVP code/name/type, Application-ID и command code; по умолчанию это warnings, `--strict-registry` делает их ошибкой.
- Mixed S6a source removed: Phase 0 содержит только RFC 6733 grammar/enums/registry; TS 29.272 returns in Phase 1.

## Capabilities

### Modified Capabilities

- `grammar-generator`

## Impact

Generator input/view, его CLI и тесты; публичный C++ API не меняется. Реестры не генерируют типы.
