# Spec Delta: typed-messages

## REMOVED Requirements

### Requirement: Required field presence
**Reason**: Текст и сценарии фиксировали отложенную проверку дубликатов и `Repeated` min/max; по RFC 6733 эта проверка теперь включена.
**Migration**: Требования о presence и cardinality перенесены в «Required field presence and AVP occurrence cardinality» и «AVP occurrence cardinality».

### Requirement: Optional value access separates presence-preserving read from write
**Reason**: `Optional::get()` дублировал `value()`; после удаления `get()` и изменения правил presence текст и сценарии требования изменены.
**Migration**: Использовать `Optional::value()` / `Optional::valueOrNew()` и операторы; см. «Optional value access without get».

## MODIFIED Requirements

### Requirement: Enumerated stores underlying numeric

Сгенерированный Enumerated SHALL быть `enum class` с underlying-типом `int32_t` или `uint32_t`. `Avp<Enum>` SHALL хранить значение типа `EnumT` и возвращать его как `EnumT`; в underlying-целое значение преобразуется только на wire-границе (encode/decode). Неизвестные числовые значения SHALL сохраняться; их проверка отложена.

#### Scenario: Unknown enum number survives
- **WHEN** в wire пришло числовое значение, отсутствующее среди именованных значений enum
- **THEN** значение сохраняется и возвращается как `EnumT`, а не как primitive int.

#### Scenario: Enum access preserves the enum type
- **WHEN** значение `Avp<EnumT>` читается через `get()`, `operator*` или `operator->`, а не-Grouped `Optional` — через `value()`, `operator*` или `operator->`
- **THEN** тип результата — `EnumT` (с const/ссылкой по контексту), не его underlying integer.

## ADDED Requirements

### Requirement: Required field presence and AVP occurrence cardinality

AVP-декодер SHALL проверять присутствие всех `Required` полей; отсутствие SHALL давать `MissingRequiredAvpError`. Для известных `Required` и `Optional` полей второе вхождение SHALL давать `AvpOccursTooManyTimesError` с maximum=1.

#### Scenario: Required AVP is missing
- **WHEN** в Data отсутствует Required поле
- **THEN** decode возвращает MissingRequiredAvpError

#### Scenario: Duplicate optional AVP is rejected
- **WHEN** Optional поле встречается дважды
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum=1 и кодом ошибочного AVP.

#### Scenario: Duplicate required AVP is rejected
- **WHEN** Required поле встречается дважды
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum=1.

### Requirement: Repeated AVP count bounds

Для `Repeated<AvpT, Min, Max>` число вхождений SHALL быть в диапазоне [Min, Max] включительно. Меньше Min SHALL давать `AvpOccursTooFewTimesError` с minimum и actual; больше Max SHALL давать `AvpOccursTooManyTimesError` с maximum. Повторения `Repeated`-поля не являются дубликатом singular AVP.

#### Scenario: Repeated below minimum is rejected
- **WHEN** `Repeated` поле встречается меньше Min раз
- **THEN** decode возвращает `AvpOccursTooFewTimesError` с minimum и actual.

#### Scenario: Repeated above maximum is rejected
- **WHEN** `Repeated` поле встречается больше Max раз
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum.

#### Scenario: Repeated bounds are inclusive
- **WHEN** `Repeated` поле встречается ровно Min или ровно Max раз
- **THEN** decode успешен, все элементы присутствуют в порядке wire.

### Requirement: Optional value access without get

`Optional<AvpT>` SHALL предоставлять `value()` и `valueOrNew()` и SHALL NOT предоставлять `get()`. `value()` SHALL NOT создавать Grouped Data и SHALL NOT менять presence. `valueOrNew()` SHALL выставлять presence при успехе (для Grouped — после создания Data). Non-const `operator->`/`operator*` SHALL использовать `valueOrNew()`, const-версии — `value()`. `set()` SHALL выставлять presence. Для inline-значений `value()` возвращает указатель на хранимое значение.

#### Scenario: value read does not mark optional present
- **WHEN** у отсутствующего `Optional` вызывается `value()` (для scalar или Grouped)
- **THEN** указатель возвращается без создания Grouped Data, а `exists()` остаётся false.

#### Scenario: valueOrNew marks optional present
- **WHEN** у отсутствующего `Optional` вызывается `valueOrNew()`
- **THEN** для Grouped создаются данные, `exists()` становится true, и возвращается ненулевой указатель.

#### Scenario: set marks optional present
- **WHEN** у свежего `Optional` вызывается `set()`
- **THEN** `exists()` становится true.

#### Scenario: Optional has no get accessor
- **WHEN** программа пытается обратиться к `get()` у `Optional`
- **THEN** такая перегрузка отсутствует (выражение ill-formed); доступны только `value()`, `valueOrNew()` и операторы.

#### Scenario: Optional operators follow valueOrNew and value
- **WHEN** отсутствующий `Optional` читается через const `operator->` или `operator*`
- **THEN** создание не происходит и presence не меняется; non-const версия использует `valueOrNew()` и выставляет presence.