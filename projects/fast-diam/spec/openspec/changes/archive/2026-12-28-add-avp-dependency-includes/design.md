# Design

## Context

`_message_avp_dependencies` рекурсивно собирает target-файлы для message; AVP-заголовки получали только фиксированный набор core-заголовков.

## Decisions

### D1. Общий обход зависимостей

Переименовать helper в `_avp_dependencies(field_names, ...)` и вызывать для message и для каждого AVP-файла; из результатов AVP-файла удалять `target`. Include добавлять после core-заголовков в детерминированном порядке.

### D2. Тесты

`generateFilesTests.py` строит `Grammar` из RFC primitive и 3GPP Grouped с полем RFC AVP; проверяет наличие ietf include и отсутствие self include. Отдельно same-file тест. `flagRulesTests.py` остаётся.

## Risks / Trade-offs

- Циклы Grouped уже отклоняются `validate`; include-граф будет DAG.
- Для текущей грамматики все Grouped в одном файле, поэтому `generate.py --check` должен остаться без изменений.