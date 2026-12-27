# Proposal

## Why

`Optional::set()` и non-const scalar-доступы не выставляют `present`, поэтому установленное значение молча пропускается при encode; при этом const-`operator->` не даёт явного способа прочитать grouped-значение без создания. Нужны явные пути `value()` (не создаёт и не меняет флаг) и `valueOrNew()` (создаёт и выставляет), а обычный non-const `operator->` должен использовать второй путь.

## What Changes

- `Avp<Grouped>` получает `value()` (только существующий указатель) и `valueOrNew()` (get-or-create); non-const `operator->`/`operator*` идут через `valueOrNew()`, const — через `value()`.
- `Optional` получает те же явные методы: `value()` не создаёт и не меняет presence, `valueOrNew()` создаёт (для Grouped) и выставляет presence при успехе.
- `Optional::set()` и non-const `get()` выставляют presence; const-`get()` и `value()` — нет. Const `operator->` равен `value()`, non-const — `valueOrNew()`.
- Тесты на presence, отсутствие создания и mapping операторов; дельта `typed-messages`.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: явный доступ к grouped/optional значению и правило presence при записи.

## Impact

`core/include/fastdiam/core/avp.hpp`, тесты `core/tests`; публичный API `Avp<Grouped>` и `Optional` расширяется методами `value()`/`valueOrNew()`. Поведение `Optional::set()`/non-const `get()` меняется (выставляют presence).