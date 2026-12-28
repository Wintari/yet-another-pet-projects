# Spec Delta

## MODIFIED Requirements

### Requirement: First vertical slice is S6a ULR/ULA

Грамматика S6a Update-Location SHALL покрывать полный именованный набор ULR/ULA из TS 29.272 V18.6.0 и транзитивное замыкание AVP Grouped, необходимых для этих полей. Legacy-поля старых версий спецификации SHALL NOT входить в strict-схему. Принятие SHALL включать типизированный round-trip новых top-level и вложенных полей и реалистичные ~900-байтные ULR/ULA fixtures.

#### Scenario: ULR/ULA round-trip
- **WHEN** референсный ULR или ULA декодирован и закодирован обратно
- **THEN** повторный decode даёт эквивалентные значения полей

#### Scenario: Full named field closure
- **WHEN** сгенерированы UlrData, UlaData и SubscriptionDataData
- **THEN** новые top-level и вложенные Subscription-Data поля доступны в round-trip test, а полный именованный набор содержит 29/18/49 полей соответственно

#### Scenario: Slice acceptance checks
- **WHEN** срез заявлен готовым
- **THEN** ctest, clang-format, clang-tidy и cppcheck зелёные, а локальный benchmark выполнен вне репозитория на ~900-байтных ULR/ULA fixtures без legacy-полей
