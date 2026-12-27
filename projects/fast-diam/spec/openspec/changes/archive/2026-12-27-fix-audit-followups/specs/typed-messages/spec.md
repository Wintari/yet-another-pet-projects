# Spec Delta: typed-messages

## ADDED Requirements

### Requirement: Const Optional access returns ValueType

`Optional<AvpT>` SHALL allow `operator*` and `operator->` on a const object when `ValueType` is not grouped. Dereference SHALL yield `ValueType` (for enumerated AVPs — the enum type, not its underlying integer) with const qualification; `operator->` SHALL return a pointer to the const value.

#### Scenario: Const leaf optional dereference
- **WHEN** a const `Optional<Avp<..., UTF8String, ...>>` is dereferenced
- **THEN** `operator*` returns `const UTF8String&` and `operator->` returns `const UTF8String*`.

#### Scenario: Const enum optional dereference
- **WHEN** a const `Optional<Avp<..., EnumT, ...>>` is dereferenced
- **THEN** `operator*` returns `const EnumT&` and `operator->` returns `const EnumT*`.

### Requirement: Required grouped fields are materialized after arena binding

После привязки арены к созданному `Message` или новому Grouped `Data` каждое поле `Required<Avp<..., GroupedValue, ...>>` SHALL иметь созданные данные в этой арене; материализация SHALL быть рекурсивной для вложенных Required-grouped. Не-const `operator->`, лениво создающий новое Grouped `Data`, SHALL применять то же правило, чтобы результат был готов к encode. До привязки арены данные не создаются.

#### Scenario: Fresh message encodes required grouped data without manual access
- **WHEN** `makeMessage<T>()` returns a message with a Required grouped field and `encodedSize`/`encode` are called without touching that field
- **THEN** encoding succeeds and decode returns the required grouped data.

#### Scenario: Nested required grouped fields are materialized recursively
- **WHEN** a Required grouped Data contains another Required grouped field
- **THEN** both grouped values are materialized after arena binding and survive an encode/decode round-trip.

#### Scenario: Lazy optional grouped creation materializes nested required groups
- **WHEN** a non-const `operator->` lazily creates an Optional grouped Data
- **THEN** its nested Required grouped fields are materialized too and are ready for encode.

### Requirement: Command code is limited to 24 bits

Тип `Message<DataT, applicationIdValue, commandCodeValue, kindValue>` SHALL быть ill-formed, если `commandCodeValue > 0xFFFFFFU`: command code в Diameter header 24-битный.

#### Scenario: Wide command code is rejected
- **WHEN** `Message` is instantiated with a command code greater than `0xFFFFFFU`
- **THEN** the translation is ill-formed with a diagnostic naming the command-code limit.

## MODIFIED Requirements

### Requirement: Enumerated stores underlying numeric

Сгенерированный Enumerated SHALL быть `enum class` с underlying-типом `int32_t` или `uint32_t`. `Avp<Enum>` SHALL хранить значение типа `EnumT` и возвращать его как `EnumT`; в underlying-целое значение преобразуется только на wire-границе (encode/decode). Неизвестные числовые значения SHALL сохраняться; их проверка отложена.

#### Scenario: Unknown enum number survives
- **WHEN** в wire пришло числовое значение, отсутствующее среди именованных значений enum
- **THEN** значение сохраняется и возвращается как `EnumT`, а не как primitive int.

#### Scenario: Enum access preserves the enum type
- **WHEN** значение `Avp<EnumT>` или не-Grouped `Optional` читается через `get()`, `operator*` или `operator->`
- **THEN** тип результата — `EnumT` (с const/ссылкой по контексту), не его underlying integer.
