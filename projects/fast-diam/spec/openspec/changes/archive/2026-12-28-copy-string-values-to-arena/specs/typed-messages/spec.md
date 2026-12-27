# Spec Delta: typed-messages

## MODIFIED Requirements

### Requirement: Optional value access without get

`Optional<AvpT>` SHALL предоставлять `value()` и `valueOrNew()` и SHALL NOT предоставлять `get()`. `value()` SHALL NOT создавать Grouped Data и SHALL NOT менять presence. `valueOrNew()` SHALL выставлять presence при успехе (для Grouped — после создания Data). Non-const `operator->`/`operator*` SHALL использовать `valueOrNew()`, const-версии — `value()`. `set()` SHALL возвращать `bool` и выставлять presence только после успешного присваивания; при `false` presence SHALL NOT меняться. Для inline-значений `value()` возвращает указатель на хранимое значение.

#### Scenario: value read does not mark optional present
- **WHEN** у отсутствующего `Optional` вызывается `value()` (для scalar или Grouped)
- **THEN** указатель возвращается без создания Grouped Data, а `exists()` остаётся false.

#### Scenario: valueOrNew marks optional present
- **WHEN** у отсутствующего `Optional` вызывается `valueOrNew()`
- **THEN** для Grouped создаются данные, `exists()` становится true, и возвращается ненулевой указатель.

#### Scenario: set marks optional present
- **WHEN** у свежего `Optional` вызывается `set()` и присваивание успешно
- **THEN** `set()` возвращает true, а `exists()` становится true.

#### Scenario: failed string set leaves optional absent
- **WHEN** у `Optional<String Avp>` без привязанной арены вызывается `set()`
- **THEN** `set()` возвращает false, `exists()` остаётся false, значение не меняется.

#### Scenario: Optional has no get accessor
- **WHEN** программа пытается обратиться к `get()` у `Optional`
- **THEN** такая перегрузка отсутствует (выражение ill-formed); доступны только `value()`, `valueOrNew()` и операторы.

#### Scenario: Optional operators follow valueOrNew and value
- **WHEN** отсутствующий `Optional` читается через const `operator->` или `operator*`
- **THEN** создание не происходит и presence не меняется; non-const версия использует `valueOrNew()` и выставляет presence.

## ADDED Requirements

### Requirement: String and octet values copy into the arena

`Avp` для `StringValue`/`OctetStringValue` SHALL при `set()` копировать байты в привязанную арену; `get().view()` SHALL указывать на эту копию. `set()` SHALL возвращать `bool`: true при успехе, false при отсутствии арены или нехватке памяти, не меняя прежнее значение. Пустое присваивание SHALL успешно делать view пустым без аллокации. Decode SHALL давать view на копию в арене, а не на входной буфер.

#### Scenario: Set copies from a mutable source
- **WHEN** у привязанного `Avp<StringValue>` вызывается `set()` со view на изменяемый буфер, после чего буфер перезаписывается
- **THEN** `get().view()` всё ещё содержит исходные байты — view указывает на копию в арене.

#### Scenario: Set without arena or memory fails safely
- **WHEN** у строкового/октетного `Avp` нет арены или арена не может выделить память
- **THEN** `set()` возвращает false, а прежнее значение остаётся без изменений.

#### Scenario: Decoded bytes survive input buffer overwrite
- **WHEN** после `decode` входной wire-буфер перезаписывается
- **THEN** строковые и октетные view указывают на копии в арене и сохраняют исходные значения.
