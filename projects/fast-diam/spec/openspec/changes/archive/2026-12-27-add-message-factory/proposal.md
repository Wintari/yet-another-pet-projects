# Proposal

## Why

Сейчас `Message` имеет публичный конструктор и проверяет соответствие header/`MessageInfo` и непустую арену только через `assert`. В Release прямой вызов может создать `Message` с чужим ключом или null-ареной. Кроме того, инвариант «required-группы материализованы» проверяется уже после создания в каждой фабрике отдельно.

## What Changes

- Конструктор `Message<...>` становится приватным; добавляется публичный статический `Message::create(header, arena)`.
- `create` проверяет `MessageInfo<Message>::matches(header)` и непустую `ArenaPtr`, выделяет Message в арене, конструирует его приватным конструктором и проверяет материализацию required-групп; при любом отказе возвращает пустой `MessagePtr`.
- `makeMessage` и `decodeTypedMessageAfterHeader` используют `Message::create`; дублирующие проверки готовности из них уходят.
- `BaseMessage` конструктор остаётся `protected` (уже так); тесты: `Message` не is_constructible, `Message::create` с валидным/неподходящим header и пустой ареной.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: единственный публичный способ создать Message — фабрика `Message::create`/`makeMessage`/decode.

## Impact

`core/include/fastdiam/core/message.hpp`, `core/include/fastdiam/core/decode.hpp`, `core/tests/messageTests.cpp`; внешние прямой вызов `Message(...)` и `arena->create<SomeMessage>` больше не компилируются.