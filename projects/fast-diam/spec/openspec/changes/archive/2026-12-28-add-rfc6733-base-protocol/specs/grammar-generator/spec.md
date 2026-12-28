## ADDED Requirements

### Requirement: RFC 6733 base protocol coverage

Грамматика SHALL покрывать все 49 AVP RFC 6733, 14 message-типов (семь командных пар) и их enum-значения. Группа Failed-AVP SHALL входить в граф AVP. Числовые Application-ID установлены только там, где RFC 6733 закрепляет их за базовой командой.

#### Scenario: Full RFC 6733 catalog
- **WHEN** разобран reviewed RFC 6733 source
- **THEN** в нём 49 RFC AVP, 14 RFC message-типов и 54 enum-каталога

#### Scenario: Fixed and application-specific base commands
- **WHEN** сгенерированы RFC message-алиасы
- **THEN** CER/CEA, DPR/DPA, DWR/DWA имеют ApplicationId<0>, а RAR/RAA, STR/STA, ASR/ASA, ACR/ACA — AnyApplicationId

### Requirement: Message Application-ID metadata

Message с CCF-заголовком без числового Application-ID SHALL требовать явной строки `Application-Id: <uint32>` либо `Application-Id: any` между Source и ccf-блоком. Генератор SHALL отклонять отсутствие metadata, её конфликт с числовым id и unknown metadata.

#### Scenario: Any metadata resolves missing header id
- **WHEN** CCF имеет < Diameter Header: 258, REQ > и `Application-Id: any`
- **THEN** MessageSpec.application_id равен None и генерируется AnyApplicationId

#### Scenario: Missing metadata is an error
- **WHEN** в CCF нет числового application-id и нет metadata
- **THEN** генератор завершается GrammarError до записи файлов

### Requirement: Wildcard AVP grammar fields

Генератор SHALL принимать `*[AVP]` и `1*{AVP}` только как последнее repeated-поле сообщения или группы. Такое поле SHALL генерироваться как `Repeated<RawAvp>`; в message оно называется `extraAvps`, в группе — `avps`. Wildcard-поле SHALL исключаться из поиска AVP-зависимостей и проверки циклов.

#### Scenario: Message wildcard renders extraAvps
- **WHEN** CCF содержит `* [ AVP ]` последним
- **THEN** в Data-структуре появляется Repeated<RawAvp, 0U, ...> extraAvps

#### Scenario: Failed-AVP wildcard renders avps
- **WHEN** Grouped Failed-AVP содержит `1* { AVP }`
- **THEN** FailedAvpData содержит Repeated<RawAvp, 1U, ...> avps

#### Scenario: Non-trailing wildcard is rejected
- **WHEN** wildcard AVP не последний или не repeated
- **THEN** генератор сообщает GrammarError до записи C++

### Requirement: C++ keyword field identifiers

Если C++-идентификатор поля, образованный из имени AVP, совпадает с ключевым словом C++ (например, Class даёт class), генератор SHALL добавить суффикс Avp (classAvp) и сохранить его во всех обращениях к полю.

#### Scenario: Class keyword becomes classAvp
- **WHEN** сообщение содержит AVP Class
- **THEN** сгенерированное поле называется classAvp и компилируется как C++20
