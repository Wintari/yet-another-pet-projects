# Spec Delta: typed-messages

## MODIFIED Requirements

### Requirement: Arena binding for constructed fields

При создании `Message` или нового Grouped `Data` SHALL вызываться reflection-bind: все arena-aware поля (строковые, октетные, Grouped `Avp`, `Repeated`) получают указатель на корневую арену. Вложенный Grouped `Data`, созданный `operator->`, SHALL биндиться тем же helper. Binding и arena storage не входят в публичный API Avp.

#### Scenario: Constructed message has bound arena
- **WHEN** сообщение создано `Ulr::create(...)` без декодирования
- **THEN** его `Repeated`-могут добавлять элементы через `emplaceBack()` без аргумента, а Grouped `operator->` создаёт Data в арене

### Requirement: Required grouped fields are materialized after arena binding

После привязки арены к созданному `Message` или новому Grouped `Data` каждое поле `Required<Avp<..., GroupedValue, ...>>` SHALL иметь созданные данные в этой арене; материализация SHALL быть рекурсивной для вложенных Required-grouped. Не-const `operator->`, лениво создающий новое Grouped `Data`, SHALL применять то же правило, чтобы результат был готов к encode. До привязки арены данные не создаются. Если аллокация арены для этой материализации не удалась, действует требование «Required grouped materialization failure is reported».

#### Scenario: Fresh message encodes required grouped data without manual access
- **WHEN** `Message::create(...)` returns a message with a Required grouped field and `encodedSize`/`encode` are called without touching that field
- **THEN** encoding succeeds and decode returns the required grouped data.

#### Scenario: Nested required grouped fields are materialized recursively
- **WHEN** a Required grouped Data contains another Required grouped field
- **THEN** both grouped values are materialized after arena binding and survive an encode/decode round-trip.

#### Scenario: Lazy optional grouped creation materializes nested required groups
- **WHEN** a non-const `operator->` lazily creates an Optional grouped Data
- **THEN** its nested Required grouped fields are materialized too and are ready for encode.

### Requirement: Required grouped materialization failure is reported

Если при привязке арены или ленивом создании Grouped Data аллокация для Required-grouped (включая вложенные) не удалась, частично материализованное поле SHALL NOT считаться готовым. Non-const `operator->` SHALL вернуть `nullptr`; `Message::create` SHALL вернуть пустой `MessagePtr`; `decode` SHALL вернуть `OutOfMemoryError`, если эта ошибка встречена раньше другого нарушения.

#### Scenario: Failed factory materialization returns no message
- **WHEN** `Message::create(...)` не смог материализовать Required-grouped поле из-за нехватки памяти арены
- **THEN** он возвращает пустой `MessagePtr`, а не сообщение с `nullptr` в обязательной группе.

#### Scenario: Lazy grouped creation reports allocation failure
- **WHEN** non-const `operator->` не смог выделить или рекурсивно материализовать Required-grouped Data
- **THEN** `operator->` возвращает `nullptr` и не публикует частично созданные данные как готовое поле.

#### Scenario: Decode reports OOM instead of producing a partial message
- **WHEN** разбор сообщения требует повторной материализации Required-grouped поля и арена снова не может её выделить
- **THEN** `decode` возвращает `OutOfMemoryError`, а не успешное сообщение с пустой группой.
