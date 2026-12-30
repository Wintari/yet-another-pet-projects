# Design: message-api-naming

## ProxiablePolicy

Новый enum в namespace fastdiam: `ProxiablePolicy { NotAllowed, Allowed }`. Пятый параметр шаблона Message называется `proxiablePolicy`, default — `NotAllowed`. `MessageInfo::proxiableAllowed` остаётся bool и вычисляется как `proxiablePolicy == ProxiablePolicy::Allowed`; runtime-проверка P-бита и фабрик не меняется.

## Имена параметров

Шаблонный параметр типа `MessageType` называется `messageType`, а не `kindValue`. В message.hpp убраны все `*Value`-суффиксы: `applicationIdValue → applicationId`, `commandCodeValue → commandCode`, `headerValue → header`, `arenaValue → arena`. `CommandCode<Id>`/`AnyCommandCode` не меняются.

## Конструктор и арена

Private constructor получает только `ArenaPtr& arena`: он проверяет наличие арены, сам берёт `arena.get()` для `bindArenaToData`, а `BaseMessage` создаётся с пустым deleter-ом. В `create`/`createFromBorrowedArena` владение передаётся через `adoptArena(std::move(arena))` только после `requiredGroupedFieldsMaterialized`; так сохранена семантика borrowed arena и устранена двойная передача raw-pointer.

## Генерация

Alias выглядит так: `Message<Data, AppId, CommandCode<316>, MessageType::Answer, ProxiablePolicy::Allowed>`. Для сообщений без PXY генерируется `ProxiablePolicy::NotAllowed`. ErrorAnswer использует `ProxiablePolicy::Allowed`. ColumnLimit генератора остаётся 0.
