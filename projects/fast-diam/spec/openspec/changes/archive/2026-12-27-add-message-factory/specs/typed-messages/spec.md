# Spec Delta: typed-messages

## ADDED Requirements

### Requirement: Message is created only through its factory

`Message<DataT, ...>` SHALL не иметь публичного конструктора. Публичное создание SHALL идти через `Message::create(header, arena)` или `makeMessage<...>`; `decode...` использует ту же фабрику. `Message::create` SHALL проверить `MessageInfo<Message>::matches(header)` и непустую `ArenaPtr`, создать Message в этой арене и проверить материализацию required-групп; при отказе SHALL вернуть пустой `MessagePtr`. Конструктор `BaseMessage` SHALL оставаться protected.

#### Scenario: Direct Message construction is unavailable
- **WHEN** проверяется `std::is_constructible_v<Message<...>, const DiamHeader&, const ArenaPtr&>`
- **THEN** результат false; создание возможно только через фабричный метод.

#### Scenario: Factory rejects mismatched header or empty arena
- **WHEN** `Message::create` получает header с другим ключом или пустую `ArenaPtr`
- **THEN** он возвращает пустой `MessagePtr` и не создаёт Message.

#### Scenario: Factory constructs valid message and materializes required groups
- **WHEN** header совпадает с `MessageInfo<Message>` и арена доступна
- **THEN** `Message::create` возвращает непустой `MessagePtr`, а required-группы готовы к encode.