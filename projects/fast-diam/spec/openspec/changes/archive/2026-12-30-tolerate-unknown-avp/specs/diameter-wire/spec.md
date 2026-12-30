# Spec Delta

## MODIFIED Requirements

### Requirement: Structural validation scope

`decode` SHALL проверять структуру wire/CCF: границы, длины, version и length, флаги, обязательность, правила unknown M-bit, разрядность типов и кардинальность известных AVP. AVP-ошибка после выбора схемы SHALL записываться как первая ошибка (`ErrorPtr`). Неизвестный AVP с M=1 SHALL NOT останавливать разбор. Остальные AVP-ошибки SHALL завершать скан, но если первая ошибка уже сохранена, возвращается она. Дубликат `Required`/`Optional` AVP, превышение `max` или недобор `min` для `Repeated` SHALL давать `AvpOccursTooManyTimesError` или `AvpOccursTooFewTimesError`. Невалидная AVP length/framing или нехватка памяти MAY остановить скан. Семантические TS-инварианты (условные/XOR-правила и валидность значения enum) SHALL быть отложены в будущую валидацию.

#### Scenario: Missing required AVP
- **WHEN** в сообщении нет обязательного для грамматики AVP и до этого не было ошибок
- **THEN** decode возвращает `MissingRequiredAvpError` вместе с частично разобранным сообщением, если оно материализовано

#### Scenario: Structurally valid, semantically invalid
- **WHEN** сообщение нарушает только TS-семантику, но не wire/CCF
- **THEN** decode его принимает

### Requirement: First error and Ptr<Error> result

`decodeMessage` SHALL возвращать `std::pair<MessagePtr<MessageT>, ErrorPtr>`, а `decode<Registry>` — `std::pair<BaseMessagePtr, ErrorPtr>`: первым идёт указатель на сообщение, вторым — указатель на ошибку. При успехе сообщение непустое, error pointer SHALL быть `nullptr`; новый Error SHALL NOT создаваться. При ошибке error pointer SHALL указывать на первую обнаруженную ошибку. Если сообщение уже материализовано, message pointer SHALL оставаться непустым: частичное сообщение сохраняет уже разобранные поля. Если ошибка возникла до выбора схемы или материализации сообщения, message pointer SHALL быть `nullptr`. `Error` SHALL NOT содержать Diameter Result-Code.

#### Scenario: Success
- **WHEN** сообщение структурно корректно
- **THEN** первый элемент результата содержит сообщение, второй равен `nullptr`; Error не создаётся

#### Scenario: Failure
- **WHEN** ошибка обнаружена после материализации сообщения
- **THEN** результат содержит и непустой message pointer, и ненулевой `ErrorPtr` с первой ошибкой

#### Scenario: Failure before message materialization
- **WHEN** ошибка заголовка или неизвестный ключ маршрутизации не дали выбрать/создать сообщение
- **THEN** message pointer равен `nullptr`, а error pointer указывает на ошибку

## ADDED Requirements

### Requirement: Unknown mandatory AVP is recoverable

Неизвестный AVP с установленным M-битом SHALL создавать `UnknownMandatoryAvpError` для этого AVP и сохраняться как первая ошибка, если ошибок ещё не было, но SHALL NOT прерывать разбор. Decoder SHALL пропустить AVP по его padded length и продолжить разбор оставшихся AVP сообщения и текущего Grouped AVP. Если ошибка уже сохранена, последующие ошибки SHALL игнорироваться. Неизвестный AVP без M-бита сохраняет существующее поведение: игнорируется либо попадает в wildcard. Остальные AVP-ошибки после сохранённой unknown-ошибки SHALL останавливать скан, но возвращать уже сохранённую первую ошибку.

#### Scenario: Unknown mandatory between known fields
- **WHEN** сообщение содержит известные поля до и после неизвестного AVP с M=1
- **THEN** результат содержит сообщение и `UnknownMandatoryAvpError` с контекстом этого AVP; известные поля до и после него разобраны

#### Scenario: Multiple unknown mandatory AVPs
- **WHEN** сообщение содержит несколько неизвестных AVP с M=1
- **THEN** error pointer указывает на первую ошибку; последующие ошибки не создаются и не заменяют её

#### Scenario: Unknown mandatory inside a known Grouped AVP
- **WHEN** неизвестный AVP с M=1 находится внутри известного Grouped AVP
- **THEN** ошибка относится к вложенному AVP; внешний Grouped AVP не переклассифицируется и Failed-AVP-иерархия не синтезируется

### Requirement: Decoded message and error share Arena ownership

Если decode возвращает и сообщение, и ошибку, оба объекта SHALL владеть `ArenaPtr` на одну и ту же арену. Освобождение любого из них первым SHALL NOT инвалидировать другой; арена освобождается только после освобождения последнего владельца. На успехе владельцем арены остаётся только сообщение (error pointer равен `nullptr`).

#### Scenario: Message outlives error
- **WHEN** error pointer уничтожен, а сообщение ещё используется
- **THEN** сообщение и его AVP-данные остаются валидными

#### Scenario: Error outlives message
- **WHEN** message pointer уничтожен, а ошибка ещё используется
- **THEN** Error и его AVP-контекст остаются валидными до освобождения последнего владельца
