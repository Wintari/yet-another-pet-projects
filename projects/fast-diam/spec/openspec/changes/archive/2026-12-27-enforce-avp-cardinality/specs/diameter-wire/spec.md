# Spec Delta: diameter-wire

## MODIFIED Requirements

### Requirement: Structural validation scope

`decode` SHALL проверять структуру wire/CCF: границы, длины, version и length, флаги, обязательность, правила unknown M-bit, разрядность типов и кардинальность известных AVP. Дубликат `Required`/`Optional` AVP, превышение `max` или недобор `min` для `Repeated` SHALL давать `AvpOccursTooManyTimesError` или `AvpOccursTooFewTimesError` и останавливать разбор. Семантические TS-инварианты (условные/XOR-правила и валидность значения enum) SHALL быть отложены в будущую валидацию.

#### Scenario: Missing required AVP
- **WHEN** в сообщении нет обязательного для грамматики AVP
- **THEN** decode возвращает структурный Ptr<Error>

#### Scenario: Structurally valid, semantically invalid
- **WHEN** сообщение нарушает только TS-семантику, но не wire/CCF
- **THEN** decode его принимает