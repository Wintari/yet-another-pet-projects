# Design

## Context

`Avp<StringValue/OctetStringValue>` хранит view и `Arena*`; bind вызывает `attachArena`. `AvpValueDecoder` уже копирует строки/октеты в арену, но `set()` не копирует. При простом добавлении копии в `set()` decode копировал бы дважды: сначала decoder, потом set.

## Decisions

### D1. set копирует в арену и сообщает результат

`Avp::set` для всех leaf-типов возвращает `bool` (numeric/enum всегда true). Для string/octet: при отсутствии арены — false; для непустого view — `copyToArena`, при неудаче false и прежнее значение без изменений; при успехе view из арены; пустое значение — пустой view без аллокации. `Optional::set` возвращает bool и выставляет present только после успеха.

### D2. Decode не копирует дважды

`AvpValueDecoder<String/Octet>::decode` (и публичный `decodeAvpValue`) по-прежнему возвращает arena-copy. В `AvpTargetDecoder` для string/octet добавляется приватный `setArenaView`, доступный friend-ом, который лишь присваивает уже arena-owned view; публичный `set` для этого не используется. Для остальных leaf типов путь прежний (`target.set`).

### D3. copyToArena перемещается в avp.hpp

Хелпер нужен и `set`, и decoder. Переносим его в details avp.hpp (до Avp) и удаляем дубль из avpDecoder.hpp; добавляем null-арена guard.

## Risks / Trade-offs

- `set` теперь bool и у numeric/enum возвращает true; игнорирование результата compile-совместимо, но для fallible string/octet caller должно проверять.
- `set` стоит аллокаций; явное присваивание в цикле растёт arena usage, как и раньше декодирование (без free).
- `Avp` standalone без app-bound arena не может set non-empty; тест будет связывать arena через существующий details bind.
- `Optional::set` теперь bool; на успешном пути поведение прежнее.