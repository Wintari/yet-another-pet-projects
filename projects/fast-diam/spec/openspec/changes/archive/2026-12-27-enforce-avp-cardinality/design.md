# Design

## Context

См. `proposal.md`. После прошлых изменений `AvpFieldLookup` хранит `index/flags/flagsMask`, проверки дубликатов нет; `FieldDecoder<Repeated>` добавляет элементы без ограничений; `Optional` имеет и `get()` (унаследован, сейчас переопределён), и `value()` — дублирующие пути. RFC 6733 §3.2/§10 требует cardinality по CCF.

## Goals / Non-Goals

**Goals:** отклонять дубликат singular-полей по RFC; проверять `Repeated` Min/Max включительно; оставить единственное имя доступа `value()`/`valueOrNew()`.

**Non-Goals:** семантическая TS-валидация; проверка дубликатов неизвестных AVP; изменение `Repeated` storage; переименование `Avp::get()` у leaf-типов.

## Decisions

### D1. Признак repeated в метаданных

Добавить `static constexpr bool isRepeated` в `Required`/`Optional`/`Repeated` (false/false/true) и поле `bool isRepeated` в `AvpFieldLookup`, заполняемое в `makeFieldLookup`. Это позволяет отличить допустимое второе вхождение `Repeated` от дубликата singular поля без отдельной таблицы.

### D2. Дубликаты singular

В `AvpDecoder::decode` после проверки flags, если `field->isRepeated == false` и `seenMask.test(field->index)` — вернуть `makeDecodeError<AvpOccursTooManyTimesError>(arena, header, avpContextFromView(avp), 1U)`. `seenMask` уже выставляется только после успешного разбора поля.

### D3. `Repeated` min/max

Перед `emplaceBack` в `FieldDecoder<Repeated>::decode`: `field.size() >= maxValue` → `AvpOccursTooManyTimesError` с `maximum = maxValue` и контекстом текущего AVP. Так `Max=0` отклоняет первое вхождение, а ошибка имеет контекст превышающего occurrence.

После основного цикла (и существующей проверки missing required) — пройти поля через `forEachField`; для `FieldT::isRepeated` при `field.size() < FieldT::minCount` вернуть `AvpOccursTooFewTimesError` с ключом `FieldT::AvpType{code,vendor}`, `minimum`, `actual=field.size()`. Для не-Repeated helper возвращает пусто. Ошибка missing required сохраняет приоритет: она проверяется раньше min.

### D4. Удаление `Optional::get()`

Убрать перегруженные `Optional::get()` и скрыть унаследованный `get()` приватным `void get() = delete;` (обычный private `using` не компилируется для Optional<Grouped>, у которого базового get нет). Наши `value()`/`valueOrNew()` вызывают `AvpType::get()` явно, поэтому не зависят от скрытого имени. Внутренние decoder/encoder используют `AvpT&` (base), не `Optional`, и не затронуты. Все `optional.get()` в тестах заменить на `value()`/`*valueOrNew()`/`operator*`.

### D5. Тесты

`avpDecoderTests`: duplicate Optional → `AvpOccursTooManyTimesError` max 1; numbers 4 при max3 → TooMany (maximum 3); numbers 0 при min1 → TooFew (minimum1, actual0); numbers3 (граница max) → успех. `avpTests`: static_assert, что `get()` у `Optional` недоступен, `value()`/`valueOrNew()` доступны. Убрать тесты, ожидающие старую отложенную семантику. Обновить существующие Optional `.get()`-условия на `value()`.

## Risks / Trade-offs

- Ранее принимавшиеся дубликаты и нарушения Repeated min/max теперь становятся ошибками; это намеренное изменение по RFC. [Проверено тестами.]
- `isRepeated` добавляет байт в `AvpFieldLookup` (размер растёт с 3 до 4 байт; это статическая lookup-таблица, hot path не аллоцирует).
- Проверка min выполняется проходом `forEachField` после цикла → O(fieldCount) на decode. [Дёшево для ≤64 полей; при необходимости можно заменить маской.]
- Приватный `using AvpType::get` скрывает `get()` у Optional, но `Avp::get()` у leaf-типов остаётся; полное переименование get→value — отдельная задача.