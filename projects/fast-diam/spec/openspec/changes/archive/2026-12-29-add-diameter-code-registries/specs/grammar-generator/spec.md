## ADDED Requirements

### Requirement: Reference code registries

Генератор SHALL читать `sources/*-registry.json` как отдельный validation-layer: schema 1, `applicationIds`, `commandCodes`, `avpCodes` (`code`, `vendor`, `name`, `dataType`) и result codes. Реестр SHALL NOT добавлять AVP/message в grammar и SHALL NOT генерировать C++ типы.

#### Scenario: Registry entries do not become generated types
- **WHEN** в TS 29.230 registry есть AVP, не используемый ни одной grammar
- **THEN** генератор не создаёт для него C++ тип

#### Scenario: Registry lookup is keyed by vendor and code
- **WHEN** AVP имеет vendor 0 и code 263
- **THEN** validator ищет запись по паре (0, 263), не смешивая vendor-0 и vendor-10415 namespace

### Requirement: Registry validation severity

`registry_issues` SHALL сообщать о неизвестном (vendor, code), name/dataType-mismatch, неизвестном Application-ID или command code. По умолчанию это warnings; `--strict-registry` SHALL завершать генератор `GrammarError` до записи файлов. Неиспользуемые записи реестра SHALL быть допустимы.

#### Scenario: Missing or mismatched registry row is a warning
- **WHEN** grammar содержит AVP, отсутствующий в реестре или с другим name/type
- **THEN** обычный запуск печатает `registry warning` и продолжает генерацию

#### Scenario: Strict registry mode blocks generation
- **WHEN** при `--strict-registry` найдено хотя бы одно расхождение
- **THEN** генератор не пишет headers и завершается ошибкой

#### Scenario: RFC 6733 registry is clean
- **WHEN** проверяется RFC 6733 grammar против `rfc6733-registry.json`
- **THEN** `registry_issues` возвращает пустой список

### Requirement: Multi-source grammar loading

Генератор SHALL по умолчанию загружать все `sources/*.md` и объединять их в одну `Grammar`. `--source` SHALL быть repeatable; структурные duplicate checks SHALL быть глобальными. Enum-каталоги и registry-файлы SHALL также загружаться по glob `*-enumerations.json`/`*-registry.json`.

#### Scenario: Default load uses all reviewed source files
- **WHEN** запущен генератор без `--source`
- **THEN** он читает все `sources/*.md` и склеивает AVP, groups и messages

#### Scenario: Duplicate across source files is rejected
- **WHEN** два source-файла объявляют один AVP code/vendor или имя
- **THEN** структурная validation сообщает GrammarError до записи
