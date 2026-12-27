# Proposal

## Why

`Arena` сейчас отказывает любому запросу, который не помещается в свежий обычный блок: для 4096-байтного блока это чуть меньше 4 КиБ. Из-за этого валидное Diameter-значение (например, длинный `UTF8String`/`OctetString`) декодируется как `OutOfMemoryError`, хотя размер сообщения допускает до 16 МиБ. Нужен путь для больших единичных аллокаций и fallback при исчерпании `BlockSource`, не меняющий быстрый bump-путь и контракт `BlockSource`.

## What Changes

- `Arena` получает dedicated-блок: запрос, который не помещается в свежий обычный блок с учётом выравнивания, удовлетворяется отдельным блоком нужного размера из выровненного `operator new`; bump-позиция при этом не меняется.
- Если `BlockSource::allocateBlock()` вернул `nullptr` на запрос, который помещается в обычный блок, арена не возвращает `nullptr` сразу: она выделяет из выровненного `operator new` обычный блок того же размера и делает его текущим bump-блоком; если и это не удалось — пробует dedicated-блок.
- Заголовок блока помнит alignment heap-выделения: `reset()` и финальный deleter освобождают source-блоки через исходный источник, а heap-блоки — через парный aligned `operator delete`.
- Обычный bump-путь, публичный API (`allocate`, `create`, `createArray`, `reset`), `BlockSource` и `BlockAllocator` не меняются. Геометрия обычного блока остаётся рантайм-значением из источника.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `arena`: рост, невозможные/слишком большие запросы, отказ источника, владение блоками и `reset()` — добавляется dedicated/fallback-путь и освобождение heap-блоков.

## Impact

- Код: `libs/allocators/include/yautils/allocators/arena.hpp`; тесты `libs/allocators/tests/arenaTests.cpp`; README библиотеки allocators.
- Потребители: fastDiam после вливания обновит пинящий commit в FetchContent и получит возможность декодировать длинные leaf-значения.
- Вне scope: изменение концепта `BlockSource`, корзины size-классов, per-message размер блока, возобновление работы после провала первого выделения при `makeArena`.
