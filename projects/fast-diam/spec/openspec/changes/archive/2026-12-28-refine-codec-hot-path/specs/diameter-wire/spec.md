# Spec Delta

## ADDED Requirements

### Requirement: Structural validation preserves first-error order

Перенос проверок из горячего пути decode SHALL сохранять прежний порядок first-error. Для каждого AVP в wire-порядке: границы/длина → flags известного поля → дубликат non-repeated → значение; unknown поле проверяется на Mandatory-bit. Missing required и repeated min — после успешного сканирования всех AVP. Возвращается первая ошибка; разбор не продолжается после неё.

#### Scenario: Duplicate before invalid value
- **WHEN** второй non-repeated AVP с тем же ключом имеет некорректное значение
- **THEN** результат — AvpOccursTooManyTimesError, а не InvalidAvpValueError.

#### Scenario: Invalid value before later duplicate
- **WHEN** первый AVP имеет некорректное значение, а позже встречается дубликат
- **THEN** результат — InvalidAvpValueError из первого AVP.

#### Scenario: Repeated field occurrences
- **WHEN** поле Repeated встречается несколько раз (и не превышает конечный max, если он задан)
- **THEN** это не считается дубликатом, и все элементы декодируются.
