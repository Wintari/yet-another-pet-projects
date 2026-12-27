# Spec Delta: typed-messages

## ADDED Requirements

### Requirement: Grouped value has explicit no-create and get-or-create paths

`Avp<..., GroupedValue, ...>` SHALL предоставлять `value()` и `valueOrNew()`. `value()` SHALL вернуть текущий указатель или `nullptr` и SHALL NOT создавать Grouped Data. `valueOrNew()` SHALL создать и привязать Data, если указатель пуст. Non-const `operator->` и `operator*` SHALL использовать путь `valueOrNew()`, а const-версии — путь `value()`. Неудачная материализация SHALL оставлять указатель пустым.

#### Scenario: value does not create grouped data
- **WHEN** у свежего `Avp<Grouped>` указатель пуст и вызывается `value()`
- **THEN** `value()` возвращает `nullptr`, данные не создаются и повторный `value()` также возвращает `nullptr`.

#### Scenario: valueOrNew creates grouped data
- **WHEN** у `Avp<Grouped>` с пустым указателем вызывается `valueOrNew()` при доступной арене
- **THEN** возвращается созданный указатель, а последующий `value()` возвращает тот же указатель.

#### Scenario: Non-const grouped operators take the valueOrNew path
- **WHEN** non-const `operator->` или `operator*` используется на `Avp<Grouped>` с пустым указателем
- **THEN** данные создаются, как при `valueOrNew()`; const-версии возвращают только результат `value()` и ничего не создают.

### Requirement: Optional value access separates presence-preserving read from write

`Optional<AvpT>` SHALL предоставлять `value()` и `valueOrNew()`. `value()` SHALL NOT создавать Grouped Data и SHALL NOT менять presence. `valueOrNew()` SHALL выставлять presence при успехе (для Grouped — после создания Data). Non-const `operator->`/`operator*` SHALL использовать `valueOrNew()`, const-версии — `value()`. `set()` и non-const `get()` SHALL выставлять presence; const `get()` SHALL NOT. Для inline-значений `value()` возвращает указатель на хранимое значение.

#### Scenario: value read does not mark optional present
- **WHEN** у отсутствующего `Optional` вызывается `value()` (для scalar или Grouped)
- **THEN** указатель возвращается без создания Grouped Data, а `exists()` остаётся false.

#### Scenario: valueOrNew marks optional present
- **WHEN** у отсутствующего `Optional` вызывается `valueOrNew()`
- **THEN** для Grouped создаются данные, `exists()` становится true, и возвращается ненулевой указатель.

#### Scenario: set and non-const get mark optional present
- **WHEN** у свежего `Optional` вызывается `set()` или non-const `get()`
- **THEN** `exists()` становится true; const-`get()` его не меняет.

#### Scenario: Optional operators follow valueOrNew and value
- **WHEN** отсутствующий `Optional` читается через const `operator->` или `operator*`
- **THEN** создание не происходит и presence не меняется; non-const версия использует `valueOrNew()` и выставляет presence.