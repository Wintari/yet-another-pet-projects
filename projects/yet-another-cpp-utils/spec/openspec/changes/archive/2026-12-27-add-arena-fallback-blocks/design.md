# Design

## Context

См. `proposal.md` — почему. Сейчас `Arena` — нетемплейный класс: геометрия (`blockSize`, `blockAlignment`) приходит из `BlockSource` в рантайме и кэшируется в арене. Блок состоит из `ArenaBlockHeader` (сейчас 8 байт: только intrusive link) и полезной области; `cursor`/`end` описывают текущий bump-блок, `blocks` — список всех удержанных блоков. `growAndAllocate` умеет только запросить у источника ещё один блок того же размера; если запрос больше свежего блока или источник вернул `nullptr`, возвращается `nullptr`. `BlockSource` не принимает размер блока, поэтому попросить «большой блок» у источника нельзя.

## Goals / Non-Goals

**Goals:**

- запрос, не помещающийся в свежий обычный блок, обслуживается dedicated-блоком;
- отказ `BlockSource::allocateBlock()` запускает heap fallback, а не отказ аллокации;
- bump-путь, публичный API, `BlockSource` и `BlockAllocator` не меняются;
- source-блоки возвращаются источнику, heap-блоки освобождаются парным aligned `operator delete`.

**Non-Goals:**

- корзины size-классов, per-message размер блока, изменение концепта `BlockSource`;
- fallback при неудачном первом блоке в `makeArena` (создание по-прежнему возвращает пустой `Ptr`);
- резервирование/статистика памяти и новые публичные методы.

## Decisions

### D1. Dedicated-блок — отдельное выровненное heap-выделение

`ArenaBlockHeader` получает `std::size_t heapAlignment = 0`: 0 означает обычный блок из источника, ненулевое значение — heap-блок, выделенный `::operator new(totalBytes, std::align_val_t {heapAlignment}, std::nothrow)`. Указатель освобождается парным `::operator delete(header, std::align_val_t {heapAlignment})`. Отдельный список не нужен: блок остаётся в том же `blocks` (везде `pushFront`, домашний блок всегда в хвосте, `reset()` идёт от фронта).

Альтернатива «размер блока из `message.size()`» отклонена: геометрия арены рантаймовая и общая для всех блоков, а пользовательский `BlockAllocator` имеет compile-time `blockSize`. Корзины отклонены: аллокации живут до `reset()`/разрушения арены и не освобождаются по одной, а значение должно быть непрерывным — всё равно понадобился бы отдельный large-путь.

### D2. Проверка «влезает в свежий обычный блок» — до аллокации

Используется уже существующий `details::worstFirstBlockPadding(headerBytes, geometry.blockAlignment, alignment)` (он же применён в `createArena`):

```cpp
constexpr std::size_t headerBytes = sizeof(details::ArenaBlockHeader);
const std::size_t afterHeader = geometry.blockSize - headerBytes;
const std::size_t worstPadding =
    details::worstFirstBlockPadding(headerBytes, geometry.blockAlignment, alignment);
if (worstPadding > afterHeader) return allocateDedicated(size, alignment);
if (size > afterHeader - worstPadding) return allocateDedicated(size, alignment);
```

Это необходимое и достаточное условие при соблюдении контракта источника (база кратна `blockAlignment`). После успешного `source.allocateBlock()` вызов `details::alignedBlockPayload(...)` обязан вернуть не `nullptr`; `nullptr` здесь означает нарушение контракта источника и ведёт к `std::terminate()`, а не к fallback.

Альтернатива «сначала попробовать выделить, потом решить, влезло ли» отклонена: она делает лишний вызов источника и смешивает «не поместилось» с ошибкой контракта.

### D3. Отказ источника — тоже fallback

Если запрос помещается в свежий обычный блок, но `source.allocateBlock()` вернул `nullptr`, арена выделяет из aligned `operator new` обычный блок `geometry.blockSize` (с `geometry.blockAlignment`) и делает его текущим bump-блоком. Если и это не удалось — пробует dedicated-блок точного размера и возвращает `nullptr` только при его отказе. `BlockSource` после этого — предпочтительный источник, а не жёсткий лимит; это фиксируется в README.

Альтернатива «на отказе источника сразу `nullptr`» отклонена по решению пользователя. Альтернатива «на каждый последующий запрос отдельный dedicated-блок» хуже: после исчерпания пула арена дробилась бы на блок на запрос.

### D4. Размер и выравнивание dedicated-блока

```cpp
const std::size_t usedAlignment = std::max(alignment, alignof(std::max_align_t));
const std::size_t padding = details::alignmentPadding(sizeof(details::ArenaBlockHeader), usedAlignment);
if (size > std::numeric_limits<std::size_t>::max() - sizeof(details::ArenaBlockHeader) - padding)
    return nullptr;
const std::size_t totalBytes = sizeof(details::ArenaBlockHeader) + padding + size;
```

Затем `::operator new(totalBytes, std::align_val_t {usedAlignment}, std::nothrow)`, placement-new заголовка с `heapAlignment = usedAlignment`, `blocks.pushFront`, возврат `base + sizeof(header) + padding`. `cursor`/`end` не меняются: dedicated-блок одноразовый и не становится текущим. Запрос с `alignment > blockAlignment` тоже обслуживается — через `align_val_t`.

### D5. Освобождение — один диспетчер

```cpp
if (blockHeader->heapAlignment != 0)
    ::operator delete(blockHeader, std::align_val_t {blockHeader->heapAlignment});
else
    source.releaseBlock(source.context, blockHeader);
```

Через него идут `reset()` и `ArenaDeleter` (в последнем `source` уже скопирован в локальную переменную до `~Arena()`). После `reset()` все указатели, как и раньше, недействительны.

### D6. Стиль и compile-time

- guard-style: ранние `return`, без вложенных `if`;
- `constexpr std::size_t headerBytes = sizeof(details::ArenaBlockHeader);`; `worstFirstBlockPadding`/`alignmentPadding` уже `constexpr`;
- никаких хрупких `static_assert` на конкретные числа (4080 и т. п.) — границы в тестах считаются от `geometry.blockSize` и `sizeof(ArenaBlockHeader)`;
- `geometry.blockSize`, `geometry.blockAlignment`, `size` и `alignment` у нешаблонного `allocate` остаются рантаймом: `Arena` намеренно нетемплейная.

## Risks / Trade-offs

- Заголовок блока растёт с 8 до 16 байт → ёмкость обычного блока уменьшается (4088 → 4080 для 4096-байтного блока). [Митигация: тесты и границы вычисляются от `sizeof`.]
- `BlockSource` теперь не жёсткий лимит: при `nullptr` арена уходит в heap. [Митигация: явно описать в README; пользователю, которому нужен жёсткий предел, нужен отдельный режим — вне scope.]
- Dedicated-блоки не видны учёту пользовательского источника (аллокация идёт мимо него). [Митигация: документировать; опциональный sized-hook в `BlockSource` — возможное продолжение, не в этом change.]
- `operator new` и `operator delete` должны получать совместимый `align_val_t`; alignment хранится в заголовке. [Митигация: один диспетчер освобождения, тесты с alignment > `blockAlignment`.]
- Переполнение при `header + padding + size` проверяется до `operator new`. [Митигация: тест `SIZE_MAX`.]
- Горячий bump-путь не меняется; новая ветка только в `growAndAllocate`. [Митигация: после реализации прогнать существующие тесты/замеры; заявлений об ускорении без данных нет.]

## Migration Plan

1. Спека (этот change) → тесты `arenaTests.cpp` (старые ожидания «слишком большой = `nullptr`» и «отказ источника = `nullptr`» заменяются на fallback) → реализация `arena.hpp` и README.
2. Проверки yautils: configure/build/ctest, `runClangFormat.py`, `runClangTidy.py`, `runCppcheck.py`, отдельная ASan+UBSan сборка.
3. Ветка + PR в yet-another-cpp-utils (squash merge после ревью пользователя), затем архивация change.
4. После вливания — обновить `GIT_TAG` FetchContent в fast-diam на merge-коммит и прогнать тесты/добавить регрессионный тест длинного leaf-значения. Откат — вернуть прежний pin.

## Open Questions

Нет.
