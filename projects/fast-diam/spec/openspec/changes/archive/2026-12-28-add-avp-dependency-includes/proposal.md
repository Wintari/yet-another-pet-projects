# Proposal

## Why

`generate_files` вычисляет зависимости AVP для message-заголовков, но AVP-заголовки не включают другие AVP-заголовки. Если Grouped из одного сгенерированного файла (например, `3gpp/ts29272.hpp`) ссылается на AVP из другого (`ietf/base.hpp`), такой заголовок не компилируется сам по себе. Сейчас дефект латентен: все текущие Grouped находятся в RFC-файле.

## What Changes

- Обобщить обход зависимостей на список имён полей; для каждого AVP-заголовка подключать внешние AVP-заголовки, содержащие транзитивные `Grouped`-ссылки; исключать собственный target.
- Добавить `generateFilesTests.py` с синтетической грамматикой cross-file dependency; текущий вывод `--check` не меняется.
- Обновить README генератора для запуска тестов.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `grammar-generator`: include-зависимости сгенерированных AVP-заголовков.

## Impact

`generator/generate.py`, новый `generator/generateFilesTests.py`, `generator/README.md`; на текущем срезе сгенерированные файлы не меняются.