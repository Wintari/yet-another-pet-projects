# grammar-generator Specification

## Purpose

Описывает вход генератора из официальных грамматик Diameter, проверку словаря, детерминированную генерацию C++-типов и фиксацию первого среза S6a ULR/ULA.

## Requirements

### Requirement: Spec-derived reviewable grammar input

Генератор SHALL читать только ревьюируемые текстовые файлы: CCF-блоки и каталог AVP, извлечённые из официальных RFC/3GPP, с указанием документа, версии и раздела. Он SHALL NOT читать PDF напрямую и SHALL NOT требовать рукописную TOML-схему. Каждый AVP SHALL иметь code, vendor, имя, wire-тип и AVP Flag rules (`Must`/`May`/`Should not`/`Must not`).

#### Scenario: Missing source reference
- **WHEN** определение AVP или CCF-блок не содержит ссылки на документ, версию и раздел
- **THEN** генератор сообщает ошибку грамматики до записи файлов

### Requirement: Grammar validation before generation

Генератор SHALL проверять грамматику до записи C++: уникальность AVP по паре (vendor, code) и по имени, существование ссылок, отсутствие циклов Grouped, корректность min/max и ключей сообщений. При нарушении генератор SHALL завершаться ошибкой, не создавая частичный вывод.

#### Scenario: Duplicate AVP code
- **WHEN** два определения имеют одни vendor и code
- **THEN** генератор завершается ошибкой с путём к обоим определениям

#### Scenario: Unknown reference or grouped cycle
- **WHEN** поле ссылается на отсутствующее имя или Grouped-типы замыкаются в цикл
- **THEN** генератор сообщает ошибку до записи файлов

### Requirement: Generated typed model

Генератор SHALL создавать C++20-типы Avp<Code, Vendor, ValueT, Flags, Mask>, Grouped-структуры XxxData и тела сообщений с полями Required/Optional/Repeated согласно CCF. Он SHALL также создавать привязку схемы к полному ключу (applicationId, commandCode, R, E). Результат SHALL компилироваться с C++20 и без исключений/RTTI.

#### Scenario: Compiling generated header
- **WHEN** генератор выдал заголовок выбранного среза
- **THEN** он компилируется как C++20 с -fno-exceptions -fno-rtti вместе с fastdiam::core

### Requirement: AVP and grouped naming

Сгенерированный тип AVP SHALL называться именем из спецификации; для Grouped payload SHALL использоваться суффикс Data. Суффикс Avp SHALL появляться только при реальном конфликте имён. Для primitive AVP отдельный Data-тип SHALL не создаваться.

#### Scenario: Generated Grouped and primitive names
- **WHEN** спецификация содержит Grouped AVP SupportedFeatures и primitive AVP SessionId
- **THEN** сгенерированы SupportedFeatures, SupportedFeaturesData и SessionId без лишнего Data-типа

### Requirement: Deterministic generated output

При одинаковом входе генератор SHALL выдавать побайтно идентичный C++: без timestamp, случайных имён и зависимости от порядка обхода; элементы SHALL быть стабильно отсортированы. `--check` SHALL перегенерировать во временный каталог и вернуть ненулевой код, если файлы в репозитории отличаются.

#### Scenario: Repeated generation is identical
- **WHEN** генератор запущен дважды на одном входе
- **THEN** полученные файлы совпадают побайтно

#### Scenario: Stale generated code
- **WHEN** сгенерированный C++ в репозитории не совпадает с результатом --check
- **THEN** --check завершается ненулевым кодом

### Requirement: Generated output belongs to fastDiam

Генератор, исходные грамматики и документация SHALL находиться в контейнере проекта рядом с документацией, вне code-репозитория fastDiam. Сгенерированный C++ SHALL коммититься в fastDiam и считаться производным артефактом; ручные правки generated-файлов не допускаются.

#### Scenario: Where generated code lives
- **WHEN** генерация выполнена успешно
- **THEN** исходные данные остаются в контейнере, а C++-результат лежит в fastDiam и участвует в сборке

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

### Requirement: Generated header layout and flat namespace

Генератор SHALL раскладывать вывод по `fastdiam/avps/...` (общий AVP-словарь по источнику) и `fastdiam/messages/...` (сообщения по приложению/TS), без сегмента `generated` в публичном include-пути. Все сгенерированные типы SHALL находиться в плоском `namespace fastdiam`, а не в namespace, зеркалирующих подпапки. Message-заголовок SHALL содержать только сообщения выбранного command-файла и SHALL NOT включать `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/3gpp/ts29272/ulr.hpp` и `.../ula.hpp`, общие RFC-AVP — в `fastdiam/avps/ietf/base.hpp`, TS-AVP — в `fastdiam/avps/3gpp/ts29272.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.

### Requirement: AVP flag rule columns are mutually exclusive

Генератор SHALL отклонять любое пересечение колонок правил AVP-флагов (Must, May, Should not, Must not), независимо от числа букв в колонке. Ошибка SHALL быть `GrammarError` до записи сгенерированных файлов; однобуквенные `M`, `P`, `V` не являются исключением.

#### Scenario: Single-letter flag conflict is rejected
- **WHEN** AVP имеет `Must=M` и `Must not=M` (или другую пару колонок с общим однобуквенным флагом)
- **THEN** валидатор грамматики завершается с ошибкой до генерации C++.

#### Scenario: Disjoint flag columns are accepted
- **WHEN** один и тот же флаг не встречается в двух колонках
- **THEN** валидатор грамматики принимает AVP и генерация продолжается.

### Requirement: Generated AVP headers include cross-file Grouped dependencies

Сгенерированный AVP-заголовок SHALL включать заголовки других сгенерированных файлов, которые определяют AVP, используемые в его `Grouped`-полях (включая транзитивно вложенные `Grouped`). Собственный заголовок SHALL NOT включаться. Include-директивы SHALL быть детерминированно отсортированы. Для текущего среза, где все `Grouped` находятся в одном файле, вывод не меняется.

#### Scenario: Grouped AVP references an AVP from another generated header
- **WHEN** `Grouped` AVP из `ts29272.hpp` содержит поле AVP из `ietf/base.hpp`
- **THEN** сгенерированный `ts29272.hpp` содержит `#include <fastdiam/avps/ietf/base.hpp>` и не содержит собственный include.

#### Scenario: Nested cross-file dependency is included
- **WHEN** Grouped-поле ссылается на Grouped из другого файла, который ссылается на AVP из третьего файла
- **THEN** заголовок-потребитель включает оба transitive-заголовка без циклов.

#### Scenario: Same-file dependency is not self-included
- **WHEN** все AVP Grouped-поля определены в том же файле
- **THEN** собственный заголовок не включается, а состав текущих четырёх выходных файлов и их include-блоки не меняются.
