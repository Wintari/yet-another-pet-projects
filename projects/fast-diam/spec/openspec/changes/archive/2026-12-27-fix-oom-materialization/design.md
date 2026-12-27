# Design

## Context

См. `proposal.md`. Сейчас `details::materializeRequiredGroupedField` вызывает `field.operator->()` и отбрасывает результат; `Avp<Grouped>::operator->` сохраняет указатель после `arena->create`, даже если рекурсивный bind частично не удался. `makeMessage` возвращает такой объект как валидный, а `encode` в release пишет AVP нулевой полезной длины.

## Goals / Non-Goals

**Goals:** не дать OOM превратиться в тихий неверный wire; сохранить no-exception API; для decode использовать существующий `OutOfMemoryError`, для `makeMessage` — пустой `MessagePtr`.

**Non-Goals:** новый тип ошибки, публичные сигнатуры, ленивая семантика Required-grouped, обработка OOM при создании `Error`, переделка `BlockSource`/heap-fallback.

## Decisions

### D1. Материализация возвращает успех

`details::materializeRequiredGroupedField`, `materializeRequiredGroupedData` и `bindArenaToData` получают `bool`-результат. Для non-required и не-Grouped полей результат — `true`; для Required-grouped — признак ненулевого `operator->()`. `materializeRequiredGroupedData` обходит все поля через `forEachField` и накапливает `false` через `and`, не прерывая обход.

### D2. `Avp<Grouped>::operator->` не публикует частичный результат

После `arena->create<ValueType>()` указатель присваивается полю `value` только если `bindArenaToData` вернул `true`. Иначе `value` остаётся `nullptr`, operator-> возвращает `nullptr`, а уже выделенные узлы остаются мусором в арене до её уничтожения. Повторный non-const вызов может повторить попытку.

### D3. Фабрика и decode

`Message` конструктор игнорирует результат bind (он не может вернуть ошибку). `makeMessage` после `arena->create<TypedMessageT>` проверяет `details::requiredGroupedFieldsMaterialized(const DataT&)` — const-обход, не создающий данные. При `false` разрушает только что созданное сообщение штатным `MessagePtr` и возвращает пустой `MessagePtr`.

`decodeTypedMessageAfterHeader` после создания `MessagePtr` также проверяет `requiredGroupedFieldsMaterialized` и при `false` возвращает `OutOfMemoryError` (`requestedBytes = sizeof(DataType)`). Это гарантирует OOM как первую ошибку до разбора AVP: иначе при отсутствии required-group в wire вернулся бы `MissingRequiredAvpError`, хотя первопричина — отказ материализации. Дополнительный const-обход по полям — плата, он не аллоцирует.

### D4. Тесты

В `encodeTests.cpp` — unit-тест helper-логики: `bindArenaToData` с null-ареной возвращает false и оставляет required-group `nullptr`; `requiredGroupedFieldsMaterialized` для такого Data — false; после bind с реальной ареной — true и группа создана.

Добавлен отдельный TU `core/tests/materializationOomTests.cpp` с test-only заменой aligned `operator new(..., nothrow)` (одноразовый отказ) и `OneBlockSource`. Он покрывает: `makeMessage` возвращает пустой `MessagePtr` без частичного сообщения; ленивый optional `operator->` возвращает `nullptr`, не выставляет `exists()` и успешно повторяет попытку после восстановления; `decode` с исчерпанной ареной возвращает `OutOfMemoryError`, а контрольный запуск без отказа — `MissingRequiredAvpError`. Замена new действует только внутри этого тестового исполняемого файла; это стандартный допускаемый C++ приём, не меняющий production-код.

## Risks / Trade-offs

- Неудачная попытка оставляет в арене уже выделенные частичные узлы → память освобождается только вместе с ареной. [Риск ограничен OOM-путём и не является утечкой.]
- Декоративная проверка makeMessage делает дополнительный проход по полям при каждом создании исходящего сообщения → проход только читает указатели и не аллоцирует; при необходимости позже можно заменить на флаг готовности в BaseMessage.
- Прямое создание `Message` через `arena->create<T>(header, arena)` в обход фабрики может дать объект с `nullptr` в required-group. [Контракт публичного API — `makeMessage`; отдельный пункт о валидации конструктора не входит в этот change.]
- Ранняя проверка в decode добавляет один проход по полям на каждый успешный decode → проход только читает указатели; при необходимости позже заменить на флаг готовности в `BaseMessage`.
- Если при создании сообщения память закончилась, то `decode` вернёт `OutOfMemoryError` до проверки структуры AVP. [Это согласуется с новым требованием: первопричина — OOM.]