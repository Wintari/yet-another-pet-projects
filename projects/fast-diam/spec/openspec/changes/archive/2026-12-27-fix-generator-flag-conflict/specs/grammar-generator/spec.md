# Spec Delta: grammar-generator

## ADDED Requirements

### Requirement: AVP flag rule columns are mutually exclusive

Генератор SHALL отклонять любое пересечение колонок правил AVP-флагов (Must, May, Should not, Must not), независимо от числа букв в колонке. Ошибка SHALL быть `GrammarError` до записи сгенерированных файлов; однобуквенные `M`, `P`, `V` не являются исключением.

#### Scenario: Single-letter flag conflict is rejected
- **WHEN** AVP имеет `Must=M` и `Must not=M` (или другую пару колонок с общим однобуквенным флагом)
- **THEN** валидатор грамматики завершается с ошибкой до генерации C++.

#### Scenario: Disjoint flag columns are accepted
- **WHEN** один и тот же флаг не встречается в двух колонках
- **THEN** валидатор грамматики принимает AVP и генерация продолжается.