# Proposal: generic ErrorAnswer

## Why

Сейчас генератор выпускает 82 отдельных `*Error`-алиаса — по одному на каждый Answer-binding. Все они используют одинаковый `ErrorAnswerData`, `MessageType::Error` и `proxiableAllowed=true`, а различаются только application-id и command-code, которые уже есть в заголовке. Это дублирует один и тот же тип и требует регистрировать error-тип отдельно для каждой пары.

## What Changes

- Вместо 82 per-answer Error-алиасов генерируется один `fastdiam::any::ErrorAnswer` в `fastdiam/messages/ietf/any/errorAnswer.hpp`; `ErrorAnswerData` объявлен в том же заголовке и namespace `fastdiam::any`.
- `ErrorAnswer` имеет `AnyApplicationId` и any-command-code: wildcard-маршрут определяется по E-flag (`MessageType::Error`).
- Маршрутизация идёт по трём уровням: exact `(appId, commandCode)` → any-app `(commandCode)` → any-app + any-command. Отдельного «fixed app + any command» уровня нет.
- `MessageInfo` получает `hasFixedCommandCode`; `Message` умеет создавать сообщение с переданным command-code (`createWithApplicationIdAndCommandCode`).

## Capabilities

### Modified Capabilities

- `grammar-generator`: один generic error-тип вместо per-answer alias.
- `typed-messages`: any-command metadata, wildcard matches и создание сообщения с command-code.
- `diameter-wire`: порядок wildcard-маршрутов и допустимые ключи.

## Impact

Меняются `fastdiam/core/message.hpp`, `fastdiam/core/decode.hpp`, `generator/generate.py`, generated headers, generator/runtime tests и README. Публичный API: удаляются 82 alias, добавляются `fastdiam::any::ErrorAnswer` и `Message::createWithApplicationIdAndCommandCode`.
