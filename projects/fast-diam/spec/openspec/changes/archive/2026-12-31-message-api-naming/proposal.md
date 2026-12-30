# Proposal: message-api-naming

## Why

Параметры шаблона `Message` с суффиксом `Value` (`kindValue`, `proxiableAllowedValue`) не читаются, а голый bool пятым аргументом делает alias вида `Message<..., true>` неочевидным. В `message.hpp` почти все параметры имали `*Value`-суффикс, а конструктор получал и `ArenaPtr`, и сырой `Arena*` одновременно — лишний параметр и коллизия имён.

## What Changes

- Добавить `enum class ProxiablePolicy : std::uint8_t { NotAllowed, Allowed }` и пятый параметр `ProxiablePolicy proxiablePolicy = ProxiablePolicy::NotAllowed`.
- Переименовать шаблонный параметр `kindValue` → `messageType`; убрать `*Value`-суффиксы всех параметров `message.hpp` (`applicationId`, `commandCode`, `header`, `arena`).
- `Message` constructor SHALL принимать только `ArenaPtr& arena`, сам извлекать `Arena*` для binding и получать владение через `adoptArena` после успешной материализации.
- Генератор SHALL печатать `ProxiablePolicy::Allowed`/`ProxiablePolicy::NotAllowed` в каждом Message alias.
- Обновить тесты, README и главные спеки; поведение декодера/роутинга не меняется.

## Capabilities

### Modified Capabilities

- `typed-messages`: PXY metadata теперь enum-параметр, имя `messageType`.
- `grammar-generator`: alias выводят ProxiablePolicy; генератор не передаёт bool.

## Impact

`fastdiam/core/message.hpp`, generated Message aliases, тесты, README и docs/spec. Публичный API: пятый template-аргумент теперь `ProxiablePolicy`, а не bool.
