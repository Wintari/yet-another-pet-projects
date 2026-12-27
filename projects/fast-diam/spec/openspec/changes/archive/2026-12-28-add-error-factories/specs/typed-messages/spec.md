# Spec Delta: typed-messages

## REMOVED Requirements

### Requirement: Message factory fills the header
**Reason**: Требование описывало свободную `makeMessage` и не содержало нового контракта арены. После переноса в `Message::create` и удаления `makeMessage` текст заменён.
**Migration**: См. «Message factories fill the header» и «Message is created only through static factories».

### Requirement: Message is created only through its factory
**Reason**: Текст ссылался на `makeMessage` и запрещал пустую арену; новый контракт — арена последний необязательный аргумент, при пустой создаётся арена по умолчанию.
**Migration**: См. «Message is created only through static factories».

## ADDED Requirements

### Requirement: Message factories fill the header

`Message::create(hopByHopId, endToEndId, proxiable = false, retransmitted = false, ArenaPtr arena = {})` SHALL создавать сообщение с version=1, applicationId/commandCode/R/E из `MessageInfo`, а P/T-биты и оба ID — из аргументов. Арена SHALL быть последним необязательным аргументом; при пустом `ArenaPtr` фабрика SHALL создать арену сама. Message-Length SHALL NOT храниться в DTO.

#### Scenario: Message factory fills the header
- **WHEN** вызывается `Ulr::create(hopByHopId, endToEndId, proxiable, retransmitted)`
- **THEN** version=1, applicationId, commandCode и R/E-биты взяты из `MessageInfo`, P/T-биты и оба ID — из аргументов, а Message-Length не хранится в DTO

### Requirement: Message is created only through static factories

`Message<DataT, ...>` SHALL не иметь публичного конструктора и свободная `makeMessage` SHALL отсутствовать. Публичное создание SHALL идти только через перегрузки `Message::create(...)`; арена SHALL быть последним необязательным `ArenaPtr`-аргументом со значением `{}` по умолчанию. `Message::create(header, arena = {})` SHALL проверить `MessageInfo<Message>::matches(header)`, затем при пустой арене создать новую `Arena::create()` или использовать переданную, создать Message в арене и проверить материализацию required-групп. При несовпадении header или отказе аллокации SHALL вернуть пустой `MessagePtr`. Конструктор `BaseMessage` SHALL оставаться protected.

#### Scenario: Direct Message construction is unavailable
- **WHEN** проверяется `std::is_constructible_v<Message<...>, const DiamHeader&, const ArenaPtr&>`
- **THEN** результат false; создание возможно только через фабричные методы.

#### Scenario: Factory rejects mismatched header
- **WHEN** `Message::create(header, arena)` получает header с другим ключом
- **THEN** он возвращает пустой `MessagePtr` и не создаёт Message.

#### Scenario: Factory supplies a default or uses an explicit arena
- **WHEN** `Message::create(header)` вызывается без арены, с пустой `ArenaPtr` или с переданной ареной
- **THEN** при совпадающем header первыми двумя вызовами фабрика создаёт арену сама, а в третьем использует переданную; возвращается непустой `MessagePtr` и required-группы готовы к encode.

#### Scenario: Factory constructs valid message and materializes required groups
- **WHEN** header совпадает с `MessageInfo<Message>` и арена доступна
- **THEN** `Message::create` возвращает непустой `MessagePtr`, а required-группы готовы к encode.