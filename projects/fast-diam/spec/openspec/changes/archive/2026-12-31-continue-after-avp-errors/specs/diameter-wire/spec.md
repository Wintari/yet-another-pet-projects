# Spec Delta

## MODIFIED Requirements

### Requirement: Structural validation scope

`decode` SHALL проверять структуру wire/CCF: границы, длины, version и length, флаги, обязательность, правила unknown M-bit, разрядность типов и кардинальность известных AVP. AVP-ошибка после выбора схемы SHALL записываться как первая ошибка (`ErrorPtr`), если она ещё не сохранена; разбор SHALL продолжаться до конца грамматически доступного сообщения. Дубликат `Required`/`Optional` AVP, превышение `max` или недобор `min` для `Repeated` SHALL давать `AvpOccursTooManyTimesError` или `AvpOccursTooFewTimesError`. Невалидная AVP length/framing MAY остановить разбор только текущего уровня; вышестоящий Grouped уровень с известной длиной SHALL продолжать разбор со следующего AVP. Семантические TS-инварианты (условные/XOR-правила и валидность значения enum) SHALL быть отложены в будущую валидацию.

#### Scenario: Missing required AVP
- **WHEN** в сообщении нет обязательного для грамматики AVP и до этого не было ошибок
- **THEN** decode возвращает `MissingRequiredAvpError` вместе с частично разобранным сообщением, если оно материализовано

#### Scenario: Structurally valid, semantically invalid
- **WHEN** сообщение нарушает только TS-семантику, но не wire/CCF
- **THEN** decode его принимает

#### Scenario: Invalid AVP value is non-fatal for the remaining scan
- **WHEN** известный AVP содержит невалидное значение, а после него есть корректные AVP
- **THEN** первая ошибка сохраняется, а последующие известные поля всё равно разбираются

### Requirement: Decode reports the first error detected by its implementation

При наличии нескольких ошибок decode SHALL возвращать только одну — первую ошибку, обнаруженную реализацией. Порядок обнаружения ошибок MAY зависеть от реализации, в том числе между ошибками внутри grouped-поля и ошибками в другом AVP (RFC 6733 §7). Обнаружение ошибки SHALL NOT прекращать разбор остальных AVP, пока их границы известны.

#### Scenario: Error inside an earlier grouped AVP need not win
- **WHEN** grouped AVP с ошибкой встречается в wire раньше другого ошибочного AVP
- **THEN** decode MAY вернуть ошибку любого из этих AVP, если именно её реализация обнаружила первой.

#### Scenario: Exactly one error is returned
- **WHEN** сообщение содержит несколько независимых ошибок
- **THEN** результат содержит один ErrorPtr, а не набор ошибок.

### Requirement: Unknown mandatory AVP is recoverable

Неизвестный AVP с установленным M-битом SHALL создавать `UnknownMandatoryAvpError` для этого AVP и сохраняться как первая ошибка, если ошибок ещё не было, но SHALL NOT прерывать разбор. Decoder SHALL пропустить AVP по его padded length и продолжить разбор оставшихся AVP сообщения и текущего Grouped AVP. Если ошибка уже сохранена, последующие ошибки SHALL игнорироваться; разбор при этом продолжается по доступным границам. Неизвестный AVP без M-бита сохраняет существующее поведение: игнорируется либо попадает в wildcard.

#### Scenario: Unknown mandatory between known fields
- **WHEN** сообщение содержит известные поля до и после неизвестного AVP с M=1
- **THEN** результат содержит сообщение и `UnknownMandatoryAvpError` с контекстом этого AVP; известные поля до и после него разобраны

#### Scenario: Multiple unknown mandatory AVPs
- **WHEN** сообщение содержит несколько неизвестных AVP с M=1
- **THEN** error pointer указывает на первую ошибку; последующие ошибки не создаются и не заменяют её

#### Scenario: Unknown mandatory inside a known Grouped AVP
- **WHEN** неизвестный AVP с M=1 находится внутри известного Grouped AVP
- **THEN** ошибка относится к вложенному AVP; внешний Grouped AVP не переклассифицируется и Failed-AVP-иерархия не синтезируется
