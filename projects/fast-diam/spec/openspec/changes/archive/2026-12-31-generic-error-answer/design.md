# Design: generic ErrorAnswer

## Один тип

`ErrorAnswer` генерируется в `fastdiam/messages/ietf/any/errorAnswer.hpp` (namespace `fastdiam::any`) как
`Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, true>`.
`ErrorAnswerData` объявляется рядом с `ErrorAnswer` в том же заголовке и namespace `fastdiam::any`; `ietf/common` — для app-id 0, все AnyApplicationId-сообщения лежат в `ietf/any`.

## Any command code

Введены `CommandCode<Id>` (фиксированный command-code) и `AnyCommandCode` (wildcard) по аналогии с `ApplicationId`/`AnyApplicationId`. `Message` параметризуется типом `CommandCodeT`, `MessageInfo` — `hasFixedCommandCode = CommandCodeT::hasFixedCommandCode`. `matches` проверяет applicationId только при фиксированном app-id и commandCode только для `CommandCode<Id>`. `AnyCommandCode` с фиксированным app-id запрещён static_assert.

Новый фабричный метод `createWithApplicationIdAndCommandCode(appId, commandCode, hopByHop, endToEnd, ...)` используется для generic Error; `createWithApplicationId` для fixed-command делегирует ему.

## Маршруты

Ключ exact — `(applicationId, commandCode, kind)`. Дополнительно есть только два fallback-ключа: `anyApplicationRouteKey(commandCode, kind)` и `anyApplicationAnyCommandRouteKey(kind)`. Поиск: exact → any-app → any-app+any-command. Уровень fixed-app+any-command намеренно отсутствует.

## PXY

Все существующие Error-алиасы уже имели `proxiableAllowed=true`, поэтому generic `ErrorAnswer` с `true` не ослабляет проверку P-бита.

## Совместимость

Per-answer aliases удаляются (breaking API). Пользователь регистрирует `fastdiam::any::ErrorAnswer` один раз; `as<fastdiam::any::ErrorAnswer>()` работает для любого E=1 сообщения.
