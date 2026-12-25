# Proposal

## Why

Нужны переиспользуемые примитивы для большого числа короткоживущих объектов: интрузивный односвязный список с готовыми стеком и очередью, шаблонный блочный аллокатор, нетемплейная arena и интрузивный умный указатель. Повторять ручной `new`/`delete` и хранить метаданные на каждый объект невыгодно, а шаблонная arena размножала бы код по типам. Цель — O(1)-выдача памяти из arena без аллокации на горячем пути, один источник блоков для первого блока и всех расширений и максимальное использование самих блоков для ссылок списков. Вне рамок: многопоточные `BlockAllocator` и `Arena`, автоматический вызов деструкторов объектов, освобождение отдельных выделений, перенос объекта через границу блока, `weak_ptr`, циклы владения, пользовательский источник памяти вместо `new` у `BlockAllocator`.

## What Changes

- Добавить header-only библиотеку `intrusiveContainers` с namespace `yautils::intrusive` и отдельными заголовками для каждой сущности: `link.hpp` (`Link<ValueT>`), `list.hpp` (`List<ValueT>` с O(1) операциями с обоих концов, `front`/`back`, `empty`, `size`, обходом и перемещением), `stack.hpp` (`Stack<ValueT>`) и `queue.hpp` (`Queue<ValueT>`). Узлы и ссылки не выделяют память и не принадлежат контейнерам.
- Добавить header-only библиотеку `allocators` с namespace `yautils::allocators`: шаблон `BlockAllocator<blockBytes, alignment, blocksPerChunk>` (`blockBytes` — любой размер не меньше `sizeof(void*)`, `alignment` — явная степень двойки не меньше `alignof(void*)` без `bit_ceil`, `blocksPerChunk` — число блоков в одном new-фрагменте) в `blockAllocator.hpp` и нетемплейную `Arena` в `arena.hpp`; concept `BlockSource` также выносится в отдельный `blockSource.hpp`. Блоки начинаются на адресах, кратных `alignment`, с шагом `alignUp(blockBytes, alignment)`. `BlockAllocator` расширяется сам, хранит свободные блоки в LIFO-стеке и new-фрагменты в интрузивном списке. `Arena` живёт в первом блоке, использует общий `List`, берёт размер и блоки у `makeArena(source)` либо у new-фолбэка `makeArena()` с `defaultArenaBlockSize = 4096`; оба возвращают `Ptr<Arena>`. `Arena::reset()` возвращает все блоки, кроме первого (home), и перематывает bump-позицию; `create<ValueT>(arguments...)` и `createArray<ValueT>(count)` размещают в arena объект или массив объектов.
- Добавить header-only библиотеку `intrusivePtr` с namespace `yautils::intrusive`: `Ptr<ValueT>` и фабрика `make` в `ptr.hpp`, атомарная CRTP-база `RefCounted<DerivedT>` в `refCounted.hpp`; счётчик ссылок находится в объекте, control block не создаётся. `Ptr<DerivedT>` неявно конвертируется в `Ptr<BaseT>` при приводимости указателей; `RefCounted<DerivedT>` допускает не-final `DerivedT` с виртуальным деструктором и необязательный шаблонный deleter, как у `std::unique_ptr`.
- Объявить три библиотеки в корневом `CMakeLists.txt` (`allocators` требует `intrusiveContainers` и `intrusivePtr`), добавить их CMake-описания, тесты, README и проверку установленного consumer-пакета.

## Capabilities

### New Capabilities

- `intrusive-containers`: интрузивный односвязный список и встроенный узел ссылки, операции с обоих концов, готовые LIFO-стек и FIFO-очередь, перемещение без владения элементами.
- `block-allocator`: шаблонная геометрия блоков, фрагменты заданного числа блоков, рост по `new`, LIFO-стек свободных блоков и список фрагментов.
- `intrusive-pointer`: владение объектом со счётчиком в самом объекте, атомарные retain/release, `RefCounted` и `make`.
- `arena`: нетемплейная arena в первом блоке, bump-выделение из блоков одного источника, интрузивный список блоков, `reset`, создание объектов и массивов, `makeArena` с фолбэком 4096 и владение через `Ptr`.

### Modified Capabilities

- `none`

## Impact

- Новые каталоги `libs/intrusiveContainers`, `libs/intrusivePtr`, `libs/allocators`; публичные заголовки лежат в `include/yautils/<library>/`, каждая сущность имеет собственный header. Namespace: `yautils::intrusive` (`Link`, `List`, `Stack`, `Queue`, `Ptr`, `RefCounted`, `make`), `yautils::allocators` (`BlockAllocator`, `Arena`, `BlockSource`, `makeArena`, `defaultArenaBlockSize`).
- `intrusiveContainers` не имеет зависимостей; `intrusivePtr` не имеет зависимостей; `allocators` требует `intrusiveContainers` и `intrusivePtr`. В `allocators` заголовки `blockAllocator.hpp`, `blockSource.hpp` и `arena.hpp` остаются отдельными. Существующие библиотеки и их API не меняются.
- Обновляются общий README, реестр под-библиотек и install-consumer. Внешних зависимостей нет; сохраняются C++20, `-fno-exceptions`, `-fno-rtti` и контракт `noexcept`.
