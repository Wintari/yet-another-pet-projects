# Proposal

## Why

`_flag_arguments` пропускает однобуквенные пересечения колонок Must/May/Should not/Must not: условие `len(category) > 1` отключает проверку для `M`/`P`/`V`. Например, `Must=M`, `Must not=M` принимается и превращает must-not в must.

## What Changes

- Убрать условие `len(category) > 1`: пересечение любых двух колонок правил флагов SHALL быть ошибкой грамматики.
- Добавить Python-тесты валидатора: однобуквенные пересечения всех пар колонок отклоняются; взаимоисключающие колонки и валидные комбинации принимаются.
- Дельта `grammar-generator` и запись команды запуска тестов.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `grammar-generator`: валидация конфликтов колонок AVP-флагов.

## Impact

`generator/generate.py`, новый `generator/flagRulesTests.py`. Генерация существующего `s6a-ulr-ula.md` не меняется (`--check` проходит).