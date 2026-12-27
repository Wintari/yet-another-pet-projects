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

Первый срез грамматики SHALL ограничиться S6a Update-Location (ULR/ULA) из TS 29.272 и необходимыми для них базовыми AVP RFC 6733. Он SHALL считаться принятым, когда ULR и ULA декодируются в типизированные поля, кодируются обратно, проходят референсный round-trip, а структурно битые примеры дают первый Ptr<Error>.

#### Scenario: ULR/ULA round-trip
- **WHEN** референсный ULR или ULA декодирован и закодирован обратно
- **THEN** повторный decode даёт эквивалентные значения полей

#### Scenario: Slice acceptance checks
- **WHEN** срез заявлен готовым
- **THEN** ctest, clang-format, clang-tidy и cppcheck зелёные, а локальный benchmark выполнен вне репозитория

### Requirement: Generated header layout and interface namespaces

Генератор SHALL раскладывать AVP по `fastdiam/avps/...`, а message-заголовки — по интерфейсным группам `fastdiam/messages/<interfaceGroup>/<message>.hpp`, без `generated` в include-пути. AVP-типы SHALL находиться в `namespace fastdiam`, message-типы — в `fastdiam::<interfaceGroup>`. Имя группы — lowerCamel без подчёркиваний; парные интерфейсы используют одну группу.

#### Scenario: S6a/S6d interface pair
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/s6aS6d/ulr.hpp` и `.../ula.hpp`, message-типы доступны как `fastdiam::s6aS6d::Ulr`/`Ula`, а общие AVP остаются в `namespace fastdiam` и путях `fastdiam/avps/...`.

#### Scenario: Message header dependencies
- **WHEN** сгенерирован message-заголовок
- **THEN** он включает только нужные AVP и `core/message.hpp`, но не `core/decode.hpp` или `core/encode.hpp`

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<s6aS6d::Ula, s6aS6d::Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.
