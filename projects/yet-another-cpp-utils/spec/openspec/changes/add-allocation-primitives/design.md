# Design

## Context

Мотивация и границы изменения заданы в `proposal.md`, обязательное поведение — в delta-спеках `specs/*/spec.md`. Проект использует header-only C++20-библиотеки в `yautils`, CMake-хелпер `cpp_utils_library` и сборку с `-fno-exceptions -fno-rtti`. Новые библиотеки следуют этим правилам, не меняют существующий API и не добавляют внешних зависимостей.

Геометрия блока: `blockBytes` — любой размер не меньше `sizeof(void*)` с представимой геометрией фрагмента; выравнивание задаётся отдельным шаблонным параметром `alignment`. Это степень двойки не меньше `alignof(void*)`, выбранная явно; никакого `bit_ceil` и вывода из размера нет.

## Goals / Non-Goals

**Goals:**

- Вынести односвязный интрузивный список в отдельный переиспользуемый примитив с готовыми `Stack` и `Queue` и применять список для стека свободных блоков, списка new-фрагментов и списка блоков arena.
- Получать блоки любого допустимого размера с явно заданным выравниванием из фрагментов по `blocksPerChunk` блоков, автоматически расти при исчерпании и переиспользовать недавно освобождённые блоки через LIFO-стек.
- Сохранить нетемплейную `Arena` при шаблонном `BlockAllocator`; разместить сам объект arena, счётчик владения и список блоков внутри её блоков.
- Свести горячий путь `allocate` к проверке остатка и сдвигу позиции; обращаться к источнику блоков только при исчерпании текущего блока и при освобождении arena.
- Сохранить безопасное владение arena через собственный `Ptr`, не заводя control block.

**Non-Goals:**

- потокобезопасные `BlockAllocator` и `Arena::allocate`; атомарность нужна только счётчикам ссылок;
- автоматический вызов деструкторов объектов, созданных в arena, индивидуальное освобождение объектов и возврат к старым хвостам не-home блоков;
- выделение одного объекта через несколько блоков, изменение размера блока или `blocksPerChunk` во время жизни аллокатора;
- пользовательский источник памяти вместо `new` внутри `BlockAllocator`, кеш фрагментов сверх LIFO-стека свободных блоков;
- `weak_ptr`, циклы владения, downcast-конвертации, массивы в `Ptr`;
- двусвязный список, произвольное удаление и прочие операции списка сверх нужных для LIFO-стека, FIFO-очереди и обхода.

## Decisions

### 1. Три библиотеки и зависимости

| Библиотека | Зависимости | Публичные имена |
|---|---|---|
| `intrusiveContainers` | нет | `Link<ValueT>`, `List<ValueT>`, `Stack<ValueT>`, `Queue<ValueT>` |
| `intrusivePtr` | нет | `Ptr<ValueT>`, `RefCounted<DerivedT>`, `make` |
| `allocators` | `intrusiveContainers`, `intrusivePtr` | `BlockAllocator<blockBytes, alignment, blocksPerChunk>`, `Arena`, `makeArena`, `defaultArenaBlockSize`, concept `BlockSource` |

Публичные заголовки лежат в `libs/<library>/include/yautils/<library>/`, то есть каждая библиотека имеет собственную подпапку в include-дереве; каждая сущность получает отдельный header. `intrusiveContainers`: `link.hpp`, `list.hpp`, `stack.hpp`, `queue.hpp`; `intrusivePtr`: `ptr.hpp` (`Ptr` и `make`) и `refCounted.hpp` (`RefCounted`); `allocators`: `blockAllocator.hpp`, `blockSource.hpp`, `arena.hpp`. `intrusiveContainers` и `intrusivePtr` делят общий namespace `yautils::intrusive` (`Link`, `List`, `Stack`, `Queue`, `Ptr`, `RefCounted`, `make`), а `allocators` использует `yautils::allocators` (`BlockAllocator`, `Arena`, `BlockSource`, `makeArena`, `defaultArenaBlockSize`). Все библиотеки header-only (`cpp_utils_library(...)` без `SOURCES`) и объявляются в корневом `CMakeLists.txt`; `allocators` объявляется как `REQUIRES intrusiveContainers intrusivePtr`. Раздельные CMake-опции сохраняют независимые слои: контейнеры, владение и аллокаторы. Объединение аллокаторов обосновано их общей задачей и тем, что `Arena` обычно получает блоки от `BlockAllocator`; вместе с тем `arena.hpp` не включает `blockAllocator.hpp` и принимает любой `BlockSource`. Отдельная библиотека `memory` отвергнута: она смешала бы владение с аллокацией и стала бы слишком широким зонтиком.

### 2. Интрузивный односвязный список как общий примитив

```cpp
template <typename ValueT>
class Link;

template <typename ValueT>
class List
{
public:
    bool empty() const noexcept;
    std::size_t size() const noexcept;
    ValueT* front() noexcept;
    const ValueT* front() const noexcept;
    ValueT* back() noexcept;
    const ValueT* back() const noexcept;
    void pushFront(ValueT* value) noexcept;
    void pushBack(ValueT* value) noexcept;
    ValueT* popFront() noexcept;
    ValueT* nextOf(ValueT* value) noexcept;
    const ValueT* nextOf(const ValueT* value) const noexcept;
    void swap(List& other) noexcept;
};
```

`ValueT` наследует `Link<ValueT>`; ссылка хранит только указатель на следующий элемент. Сам список хранит голову, хвост и счётчик, поэтому `empty`, `size`, `front`, `back`, `pushFront`, `pushBack`, `popFront`, `nextOf` и `swap` работают за O(1) и ничего не аллоцируют. `pushFront`/`popFront` дают LIFO-стек, `pushBack`/`popFront` — FIFO-очередь; `popBack` для односвязного списка не нужен. `popFront` очищает ссылку удалённого узла, поэтому его можно снова вставить в список того же типа. `pushFront` в пустой список делает узел одновременно головой и хвостом, а `popFront` последнего узла обнуляет оба конца. `nextOf` нужен для неразрушающего обхода. Копирование списка запрещено, перемещение переносит голову, хвост и счётчик и оставляет источник пустым. Список не владеет элементами и не вызывает их деструкторы.

Ссылка не копируется и не перемещается, чтобы случайное копирование объекта не создало второго владельца той же ссылки. Один узел может входить не более чем в один список одновременно; вызов `pushFront` или `pushBack` с уже привязанным или нулевым узлом, а также `nextOf` не для узла этого списка нарушает предусловие. Проверка принадлежности не хранит дополнительный флаг: это было бы лишним полем в каждом блоке. Поверх списка определены два типа-адаптера с тем же встроенным узлом: `Stack<ValueT>` с `push`, `pop`, `top`, `empty`, `size` (LIFO) и `Queue<ValueT>` с `push`, `pop`, `front`, `back`, `empty`, `size` (FIFO). Они хранят только сам список, не владеют узлами, не аллоцируют память и не копируются; перемещение переносит список и оставляет источник пустым. `pop` пустого адаптера и `top`/`front`/`back` пустого адаптера возвращают `nullptr`. Список используется в трёх внутренних местах: `BlockAllocator` держит в нём фрагменты и свободные блоки, `Arena` — свои блоки. Для `Arena` предусмотрено перемещение списка: при последнем освобождении он переносится в локальную переменную, объект arena уничтожается, и только затем блоки возвращаются источнику.

### 3. Шаблонный `BlockAllocator` с фрагментами и LIFO-стеком

```cpp
template <std::size_t blockBytes, std::size_t alignment, std::size_t blocksPerChunk>
class BlockAllocator final
{
public:
    static_assert(blockBytes >= sizeof(void*));
    static_assert(std::has_single_bit(alignment));
    static_assert(alignment >= alignof(void*));
    static_assert(blocksPerChunk > 0);
    // Также compile-time отвергается переполнение округлённого шага и chunkBytes.

    static constexpr std::size_t blockSize() noexcept;      // blockBytes
    static constexpr std::size_t blockAlignment() noexcept; // alignment
    static constexpr std::size_t blocksPerChunk = blocksPerChunk;

    BlockAllocator() noexcept = default;
    ~BlockAllocator() noexcept;
    BlockAllocator(const BlockAllocator&) = delete;
    BlockAllocator& operator=(const BlockAllocator&) = delete;
    BlockAllocator(BlockAllocator&&) = delete;
    BlockAllocator& operator=(BlockAllocator&&) = delete;

    void* allocateBlock() noexcept;
    void releaseBlock(void* block) noexcept;
};
```

`blockBytes` — фактический размер полезной части блока; он может быть любым не меньше `sizeof(void*)`, чтобы вместить встроенную ссылку. `alignment` — отдельный параметр шаблона: степень двойки не меньше `alignof(void*)`, а не функция размера. `blocksPerChunk` задаёт число блоков в одном фрагменте (chunk). `static_assert` отвергает слишком маленький блок, недопустимое выравнивание, нулевой `blocksPerChunk` и переполнение геометрии. В `BlockAllocator` нет пользовательского источника памяти: фрагменты берутся только через new-выделение.

Фрагмент — одна new-аллокация. Чтобы следующий блок тоже начинался на разрешённом адресе, шаг слота равен `slotStride = alignUp(blockBytes, alignment)`; он не меньше `blockBytes`, кратен `alignment` и не округляет размер полезной части. Если `alignment >= blockBytes`, `slotStride == alignment` и `blockSpan` совпадает с `(blocksPerChunk - 1) * alignment + blockBytes`. Метаданные лежат после блока:

```text
chunkAlignment = max(alignment, alignof(ChunkHeader))
base = начало new-выделения, выровнено на chunkAlignment
[ block 0 ... block blocksPerChunk-1 | padding | ChunkHeader {link} ]
block i = base + i * slotStride
slotStride = alignUp(blockBytes, alignment)
blockSpan = (blocksPerChunk - 1) * slotStride + blockBytes
headerOffset = alignUp(blockSpan, alignof(ChunkHeader))
chunkBytes = headerOffset + sizeof(ChunkHeader)
header = base + headerOffset
```

`ChunkHeader` наследует `Link<ChunkHeader>` и не хранит дополнительных полей: его адрес всегда отстоит от `base` на compile-time константу `headerOffset`. Выделение делается через `::operator new(chunkBytes, std::align_val_t{chunkAlignment}, std::nothrow)`, заголовок размещается через placement new по адресу `base + headerOffset`. Благодаря выравниванию `base` на `chunkAlignment` (кратное `alignof(ChunkHeader)`) вычисление `headerOffset` не зависит от конкретного адреса. Каждый блок начинается на адресе, кратном `alignment`, и имеет ровно `blockBytes` полезных байт; блоки не перекрываются. Хвостовой padding нужен только для выравнивания малого `ChunkHeader`.

`BlockAllocator` хранит `List<ChunkHeader> chunks_` и `List<FreeBlock> freeBlocks_`, где `FreeBlock` — тривиальный наследник `Link<FreeBlock>`. При `allocateBlock()` сначала проверяется `freeBlocks_`: непустой стек отдаёт узел через `popFront`. Если стек пуст, создаётся ровно один фрагмент, его хвостовой заголовок размещается через placement new и вставляется в `chunks_`, затем все `blocksPerChunk` слотов инициализируются как `FreeBlock` и добавляются в `freeBlocks_`; после этого один блок возвращается. `releaseBlock(block)` после завершения времени жизни объекта пользователя размещает в первых байтах блока `FreeBlock` через placement new и делает `pushFront`; именно поэтому последний освобождённый блок будет следующим выдан — горячие блоки переиспользуются. `releaseBlock(nullptr)` — no-op. Повторное или чужое освобождение нарушает контракт.

Поток `allocateBlock()` не сканирует фрагменты и не выделяет память, пока есть свободный блок. При исчерпании стека вызывается одна new-аллокация; если она вернула `nullptr`, функция возвращает `nullptr`, не меняя `chunks_`, `freeBlocks_` и уже выданные блоки; повторная попытка возможна. Все фрагменты остаются в `chunks_` до разрушения аллокатора. Деструктор в цикле берёт `ChunkHeader* header = chunks_.popFront()`: `popFront` снимает голову и оставляет следующую голову в самом списке, после чего вычисляется `base = reinterpret_cast<std::byte*>(header) - headerOffset` и выполняется aligned delete по этому адресу с `std::align_val_t{chunkAlignment}`. После delete к `header` или его ссылке не обращаются. Каждый фрагмент освобождается ровно один раз; предварительно возвращать все блоки не нужно, но после разрушения аллокатора все выданные блоки недействительны. `BlockAllocator` не копируется и не перемещается, потому что адрес объекта хранится в `Arena`.

### 4. `Ptr`: счётчик в объекте, ноль — начальное значение

```cpp
template <typename ValueT>
class Ptr
{
public:
    Ptr() noexcept = default;
    explicit Ptr(ValueT* value) noexcept; // +1 ссылка, если value != nullptr
    Ptr(const Ptr& other) noexcept;
    Ptr(Ptr&& other) noexcept;
    ~Ptr() noexcept;
    Ptr& operator=(const Ptr& other) noexcept;
    Ptr& operator=(Ptr&& other) noexcept;

    void reset() noexcept;
    ValueT* get() const noexcept;
    ValueT& operator*() const noexcept;
    ValueT* operator->() const noexcept;
    explicit operator bool() const noexcept;
    void swap(Ptr& other) noexcept;
};

template <typename DerivedT, typename DeleterT = std::default_delete<DerivedT>>
class RefCounted
{
public:
    void addRef() const noexcept;
    void release() const noexcept;
};

template <typename ValueT, typename... ArgumentsT>
[[nodiscard]] Ptr<ValueT> make(ArgumentsT&&... arguments) noexcept;
```

`Ptr` требует от `ValueT` публичные `addRef()` и `release()`, вызываемые через `ValueT*` и оба `noexcept`. До первой владеющей ссылки счётчик объекта обязан быть нулём: `addRef()` увеличивает его, `release()` уменьшает и на последней ссылке завершает время жизни совместимым с `delete` удалением; деструктор должен быть доступен и не бросать. Ненулевой стартовый счётчик или вызов после нуля нарушают предусловие: concept проверяет вызываемость, `noexcept` и `std::is_nothrow_destructible_v<ValueT>`, а начальное значение остаётся документированным контрактом типа. Конструктор `Ptr` из сырого указателя добавляет одну ссылку. `RefCounted<DerivedT>` стартует с нуля; поэтому `new Derived` и `Ptr<Derived>(new Derived)` не требуют adopt-тега.

`RefCounted<DerivedT>` — CRTP-база без собственной виртуальной таблицы. Она хранит `std::atomic<std::size_t>`, `addRef()` использует relaxed-инкремент, `release()` — `fetch_sub` с `memory_order_acq_rel` и удаляет объект только при предыдущем значении 1. Копирование и перемещение счётчика удалены. Необязательный `DeleterT` (по умолчанию `std::default_delete<DerivedT>`) хранится в базе; на последнем `release()` вызывается deleter с `DerivedT*` вместо прямого `delete`. Deleter должен быть `noexcept`-вызываемым и `noexcept`-move-constructible; перед вызовом он переносится в локальную переменную, поэтому переживает удаление объекта; stateful-делитель передаётся через конструктор `RefCounted(DeleterT)`. Для `std::default_delete<DerivedT>` используется обычный `delete`, чтобы не требовать от стандартного deleter лишнего условия `noexcept`. `DerivedT` MAY быть не-final только при виртуальном деструкторе: при инстанцировании `release()` база проверяет `std::is_final_v<DerivedT> or std::has_virtual_destructor_v<DerivedT>` и отвергает дальнейшее наследование без виртуального деструктора. Иначе `delete` через `DerivedT*` уничтожил бы только подобъект. Для пользовательского типа допустим собственный протокол `addRef`/`release` без CRTP.

Копирование и присваивание реализуются через retain и copy-and-swap; self-assignment проверяется и не меняет счётчик. Перемещение между разными объектами забирает указатель и обнуляет источник без изменения счётчика. `reset()` и деструктор освобождают одну ссылку. Пустые `operator*` и `operator->` завершают программу; `get()` и `operator bool` безопасны для пустого состояния. Размер самого указателя — один машинный указатель, отдельного control block нет.

`Ptr<OtherT>` неявно конвертируется в `Ptr<ValueT>`, если `OtherT*` приводится к `ValueT*`. Копирующая конвертация делает `addRef()`, перемещающая забирает указатель и оставляет источник пустым без изменения счётчика; конвертирующее присваивание освобождает прежнюю цель. Обратное сужение не разрешается constraint'ом `std::convertible_to<OtherT*, ValueT*>`.

`make` использует `new (std::nothrow) ValueT(std::forward<ArgumentsT>(arguments)...)`, ограничен noexcept-конструируемостью и возвращает пустой указатель при нехватке памяти. Объект с `RefCounted` получает начальный счётчик ноль, а возвращённый `Ptr` увеличивает его до одного. Счётчик атомарен: копирование и разрушение разных владельцев одного объекта в разных потоках не теряют ссылки; доступ к самому объекту и `Arena::allocate` требуют внешней синхронизации. Циклы и `weak_ptr` не поддерживаются.

### 5. Нетемплейная `Arena` и стирание типа источника

`BlockAllocator` остаётся шаблонным, но `Arena` не может хранить его конкретный тип. Шаблонный источник не делает шаблонной саму arena: `makeArena(source)` один раз строит небольшой набор callback-указателей и сохраняет адрес объекта-источника. Каждый вызов распределения блока идёт через эту таблицу; на горячем пути `Arena::allocate` её вообще не читает. Виртуальный базовый класс не нужен, поэтому `BlockAllocator` не получает vptr, а `Arena` по-прежнему одна для всех типов блоков и аллокаторов.

```cpp
template <typename SourceT>
concept BlockSource = requires(SourceT& source, void* block) {
    { source.blockSize() } noexcept -> std::convertible_to<std::size_t>;
    { source.blockAlignment() } noexcept -> std::convertible_to<std::size_t>;
    { source.allocateBlock() } noexcept -> std::convertible_to<void*>;
    { source.releaseBlock(block) } noexcept;
};

template <BlockSource SourceT>
[[nodiscard]] Ptr<Arena> makeArena(SourceT& source) noexcept;
[[nodiscard]] Ptr<Arena> makeArena() noexcept;

inline constexpr std::size_t defaultArenaBlockSize = 4096;
```

`BlockAllocator<blockBytes, alignment, blocksPerChunk>` удовлетворяет `BlockSource`. Контракт источника: положительный `blockSize()` и степень двойки `blockAlignment()` не меньше `alignof(void*)`, не меняющиеся за время жизни arena; каждый `allocateBlock()` возвращает либо `nullptr`, либо блок не меньше `blockSize()` байт, начинающийся на адресе, кратном `blockAlignment()`; `releaseBlock` возвращает именно такой блок. Источник передаётся по lvalue-ссылке, не копируется и должен пережить все `Ptr<Arena>`. `Arena` хранит его адрес как непрозрачный `void*` и не удаляет. Внутренняя таблица операций содержит указатель на контекст, `allocateBlock` и `releaseBlock`; вызовы `blockSize()` происходят только при создании и сбрасываются в `blockSize_` — геометрия фиксирована.

`makeArena()` без аргумента создаёт внутри arena встроенный new-источник: блоки по `defaultArenaBlockSize = 4096` байт, выравнивание 4096, каждый блок получается через `::operator new(4096, std::align_val_t{4096}, std::nothrow)` и возвращается парным aligned delete. Это не экземпляр `BlockAllocator` и не отдельный control block: для фолбэка в таблице просто стоят статические функции без контекста. Тот же статический путь используется при каждом росте, поэтому первый и последующие блоки происходят из одного источника. Если new вернул `nullptr`, `makeArena()` возвращает пустой указатель. Пользователь, которому нужен chunk-аллокатор или другой размер блока, передаёт `BlockAllocator<...>` или собственный тип, удовлетворяющий `BlockSource`.

### 6. Представление `Arena`, создание и выделение

```cpp
class Arena final : public intrusive::RefCounted<Arena, details::ArenaDeleter>
{
public:
    Arena(const Arena&) = delete;
    Arena& operator=(const Arena&) = delete;
    Arena(Arena&&) = delete;
    Arena& operator=(Arena&&) = delete;

    [[nodiscard]] std::byte* allocate(
        std::size_t size, std::size_t alignment = alignof(std::max_align_t)) noexcept;

    void reset() noexcept;

    template <typename ValueT, typename... ArgumentsT>
    requires std::is_object_v<ValueT> and (not std::is_array_v<ValueT>) and std::is_nothrow_constructible_v<ValueT, ArgumentsT...>
    [[nodiscard]] ValueT* create(ArgumentsT&&... arguments) noexcept;

    template <typename ValueT>
    requires std::is_object_v<ValueT> and (not std::is_array_v<ValueT>) and std::is_nothrow_default_constructible_v<ValueT>
    [[nodiscard]] ValueT* createArray(std::size_t count) noexcept;
};
```

`Arena` — нешаблонный final-класс, публично наследующий `intrusive::RefCounted<Arena, details::ArenaDeleter>`; его конструктор доступен только фабрикам, деструктор публичный `noexcept`, копирование и перемещение запрещены. Собственных `addRef()`/`release()` и поля счётчика у `Arena` нет: публичный протокол, атомарный счётчик и deleter живут в базе. Кастомный stateless deleter нужен потому, что объект создан placement new в блоке: вызывать `delete` по этой памяти нельзя. Deleter отвязывает таблицу источника и список блоков, вызывает деструктор `Arena`, а затем возвращает блоки источнику. `Arena` хранит `List<BlockHeader> blocks`, `cursor`, `end`, `blockSizeValue`, `blockAlignmentValue` и стёртый источник (контекст и две функции). `BlockHeader` — наследник `Link<BlockHeader>`; он лежит с нулевого смещения каждого блока. `cursor`/`end` — горячие поля; счётчик, источник и список на быстром пути не читаются.

Раскладка блока:

```text
первый блок:  | BlockHeader (link) | padding | Arena | выравнивание | bump-данные ... |
новый блок:   | BlockHeader (link) | выравнивание | bump-данные ... |
```

`BlockHeader` и `Arena` создаются в памяти блока через placement new: память пришла от произвольного `BlockSource`, а не обязательно из операции неявного создания объектов. Список односвязный; новый блок вставляется в голову через `pushFront`, поэтому `blocks_.front()` — текущий блок, а ссылки ведут ко всем прежним. При росте заголовок нового блока получает ссылку из общего `List`, затем обновляются `blocks_`, `cursor_`, `end_`. Перед размещением нового заголовка вычисляется выровненный адрес данных; если запрос в только что полученный блок не помещается, блок сразу возвращается источнику через `releaseBlock`, не попадая в список, а `cursor_`/`end_` не меняются.

Первый блок получается из `source.allocateBlock()` (или new-фолбэка) после проверки, что `blockSize()` достаточен для `BlockHeader`, `Arena` и их выравнивания. Если геометрия мала, `makeArena` возвращает пустой указатель и не запрашивает блок. Базовый адрес блока уже выровнен на `blockAlignment()` источника, но вычисление позиций всё равно использует выравнивание вверх с проверкой переполнения: `Arena` может иметь расширенное выравнивание из-за `std::atomic` и не обязана помещаться в `std::max_align_t`. Минимальная проверка учитывает худший отступ. После успешного размещения возвращается `Ptr<Arena>(arena)`, увеличивающий счётчик с нуля до единицы.

Горячий путь `Arena::allocate(size, alignment)` не трогает источник и список:

```text
сначала проверить alignment: ноль или не степень двойки -> std::terminate
если size == 0 -> nullptr без изменения состояния
padding = выравнивание(cursor_, alignment) - cursor_   // маской степени двойки
available = end_ - cursor_
if padding <= available и size <= available - padding:
    result = cursor_ + padding
    cursor_ = result + size
    return result
return growAndAllocate(size, alignment)
```

Проверка остатка выполняется через вычитание, без переполнения `size + padding`; `std::align` и деление не нужны. Выравнивание — маска по степени двойки. `alignment` по умолчанию равен `alignof(std::max_align_t)`; поддерживается любое положительное выравнивание-степень двойки, если выровненный запрос помещается в блок. В hot path нет вызовов источника, обхода списка, обращения к атомарному счётчику и записи в блоки, кроме продвижения `cursor_`. После роста хвост старого блока намеренно недоступен до следующего `reset()`: возврат к нему в hot path потребовал бы стека частично заполненных блоков и лишнего ветвления; `reset()` освобождает не-home блоки и перематывает bump в home.

`growAndAllocate` сначала проверяет, что `size` не превышает ёмкость данных нового блока; при заведомо невозможном размере возвращает `nullptr` без обращения к источнику. Затем он ровно один раз получает блок от того же стёртого источника, что и первый. После получения проверяется, помещается ли выровненный запрос; если нет, блок возвращается источнику, а список и `cursor_`/`end_` не меняются. Если помещается, создаётся `BlockHeader`, он добавляется в `blocks_`, затем переключаются `cursor_`/`end_` и возвращается указатель. Неудачный `allocateBlock()` также возвращает `nullptr`, оставляя состояние нетронутым, поэтому после восстановления источника запрос можно повторить. Ошибок, частично изменивших arena, нет. Выделения не пересекают границу блока и не пересекаются между собой; заголовков на объект нет.

`Arena` адресуется только через `Ptr`. На последнем `release()` база `RefCounted` переносит deleter в локальную переменную и вызывает его с неконстантным `Arena*`. `ArenaDeleter` копирует `sourceOperations`, переносит `blocks` в локальный `List`, вызывает `Arena::~Arena()` без `delete` и только после завершения деструктора вынимает каждый `BlockHeader` через `popFront` и передаёт блок источнику; для new-фолбэка это парный aligned delete. После переноса списка и взятия локальных копий обращений к разрушаемому объекту нет. Заголовок читается до освобождения блока; после освобождения к нему не обращаются. Если блок был получен из `BlockAllocator`, его возврат кладёт блок в LIFO-стек свободных блоков, и следующий пользователь того же аллокатора может сразу переиспользовать горячую память. Память всех блоков освобождается только последним владельцем. `blocks` — обычное не-`mutable` поле: deleter получает неконстантный `Arena*`, поэтому может перенести список без `mutable`; освобождать home-блок до завершения деструктора нельзя.

`Arena::allocate` не знает типов объектов и не вызывает ни конструкторы, ни деструкторы. Явные шаблонные `create` и `createArray` вызывают конструкторы через placement new, но деструкторы не регистрируют и не вызывают. Ответственность за завершение жизней объектов до `reset()` или последнего `release()` лежит на пользователе, если им нужны деструкторы. `Arena` и `BlockAllocator` не потокобезопасны; атомарны только счётчики `Ptr`/`Arena`.

### 7. Что считается оптимизацией и как её проверить

Конструкция устраняет основные источники стоимости: не шаблонизирует `Arena` по типу, не аллоцирует узел списка или control block, не вызывает виртуальный метод и не обходит блоки на попадании в текущий остаток, не хранит размер каждого объекта. `BlockAllocator` получает целый фрагмент одним new-вызовом и повторно использует освобождённые блоки через LIFO-стек; `List` работает только со ссылками внутри уже существующих объектов. Это структурные свойства, а не обещание конкретных наносекунд. Тесты со сценарным источником подтверждают: серия запросов в текущем блоке не вызывает `allocateBlock`/`releaseBlock`, каждый рост — ровно один вызов, после исчерпания `blocksPerChunk` блоков запрашивается новый фрагмент, а последний освобождённый блок выдаётся первым. Release-замер выполняется на `BlockAllocator` с блоком 128 МиБ (например, `BlockAllocator<128 * 1024 * 1024, 128 * 1024 * 1024, 1>`), чтобы миллион выделений помещался в один блок при выравнивании 64; численный результат не становится жёстким порогом.

### 8. Проверки и документация

Тесты `intrusiveContainers` покрывают LIFO-порядок, `pushBack`/`front`/`back` без мутации, размер, повторную вставку после `popFront`, обход через `nextOf` с const- и изменяемыми указателями, отсутствие владения, запрет копирования и перенос списка, а также адаптеры `Stack` и `Queue` с их LIFO/FIFO-порядком и пустыми операциями. Тесты `BlockAllocator` — явный шаблонный `alignment`, независимый от `blockBytes`, выравнивание адресов по нему, `slotStride = alignUp(blockBytes, alignment)` (включая `alignment < blockBytes`), границы `sizeof(void*)` и `alignof(void*)`, ровно `blocksPerChunk` блоков на фрагмент, рост только после исчерпания, LIFO-повтор горячего блока, неудачный new и повтор, освобождение всех фрагментов деструктором и недействительность выданных блоков. Тесты arena используют контролируемый `BlockSource` и проверяют первый блок, отсутствие вспомогательных аллокаций, горячий путь, рост через тот же источник, невозможные запросы, возврат непригодного свежего блока, точный возврат блоков, владение через `Ptr`, отсутствие деструкторов пользовательских объектов, `reset()` и типизированные `create`/`createArray` с границами count и overflow. Тесты `Ptr` — счётчики, copy/move/self-assignment, `make`, отказ new, многопоточный retain/release и запрет не-final `DerivedT`. Дополнительно проверяются `noexcept`, сборка без исключений и RTTI, форматирование, clang-tidy/cppcheck, установленный consumer и `openspec validate`.

### 9. `reset` и типизированное создание

`void Arena::reset() noexcept` возвращает все блоки, кроме первого (home), тому же источнику через `releaseBlock` и перематывает bump-позицию к состоянию сразу после встроенного объекта `Arena`; `cursor_` и `end_` восстанавливаются по home-блоку, список блоков сводится к нему. Счётчик ссылок, источник и геометрия не меняются; `reset()` не вызывает `allocateBlock` и не вызывает деструкторы. Возвращённые ранее raw-указатели считаются недействительными по контракту: `Arena` не отслеживает их и не может отозвать, как после `vector::clear`; после reset память может быть переиспользована. Для cleanup пользователь должен сам вызвать деструкторы до `reset()`/`release()`.

Типизированные фабрики остаются методами нетемплейной `Arena`:

```cpp
template <typename ValueT, typename... ArgumentsT>
requires std::is_object_v<ValueT> and (not std::is_array_v<ValueT>) and std::is_nothrow_constructible_v<ValueT, ArgumentsT...>
[[nodiscard]] ValueT* create(ArgumentsT&&... arguments) noexcept;

template <typename ValueT>
requires std::is_object_v<ValueT> and (not std::is_array_v<ValueT>) and std::is_nothrow_default_constructible_v<ValueT>
[[nodiscard]] ValueT* createArray(std::size_t count) noexcept;
```

`create` вызывает `allocate(sizeof(ValueT), alignof(ValueT))`, при `nullptr` возвращает `nullptr` без вызова конструктора, затем выполняет placement new с перенаправлением аргументов. `createArray` при нулевом count или переполнении `count * sizeof(ValueT)` возвращает `nullptr` без обращения к источнику; при успешной сырой аллокации создаёт один объект массива `ValueT[count]` через non-allocating placement array new `::new (storage) ValueT[count]()` (после CWG 2382 этот overload не добавляет array cookie) и возвращает указатель на первый элемент. Именно array new-expression начинает жизнь массива и всех его элементов, поэтому индексация и явные вызовы деструкторов по этому указателю корректны. Обе фабрики требуют не-массивный объектный тип и ограничены nothrow-конструируемостью (исключения запрещены), не выделяют control block и не хранят деструкторы или type-erased записи. `Arena::addRef()`/`Arena::release()` наследуются от `RefCounted<Arena, details::ArenaDeleter>` и остаются публичной частью протокола `Ptr`, а не пользовательским API освобождения: последний `release()` переводит счётчик 1→0 и вызывает deleter, который переносит таблицу источника и список блоков, вызывает деструктор `Arena` и затем возвращает источнику все блоки; `Ptr::reset()` является обычной операцией владения и не переименовывается.

## Risks / Trade-offs

- **Выравнивание задаётся отдельно от размера** → `blockBytes` может быть любым допустимым, а `alignment` — явная степень двойки. При `alignment < blockBytes` шаг слота округляет размер вверх до кратного выравниванию (`alignUp`), поэтому адреса блоков остаются выровненными без `bit_ceil` и без изменения полезного размера. При неверном выравнивании компиляция завершается ошибкой.
- **Неверное время жизни источника arena** → `makeArena(source)` хранит только адрес и не владеет им; источник обязан пережить все `Ptr<Arena>`, иначе обращение к нему — ошибка вызывающего. Это отражено в контракте и тестах.
- **Плохие предусловия интрузивного списка** → один узел в двух списках или `nextOf` не для этого списка портит связи; принадлежность не проверяется отдельным флагом ради компактности. Документируется и проверяется на корректных сценариях; нарушение — ошибка вызывающего.
- **Освобождение аллокатора с выданными блоками** → деструктор освобождает все фрагменты, поэтому выданные указатели становятся недействительными. Вызывающий обязан прекратить их использовать до разрушения источника.
- **Гонки вокруг `Arena::allocate` и `BlockAllocator`** → внутренних блокировок нет; атомарен только счётчик ссылок. Пользователь синхронизирует изменения этих объектов; это указано в README.
- **Старые raw-указатели после `reset()` не отслеживаются** → отозвать их невозможно; это документированный контракт как у `vector::clear`, нарушение ведёт к UB. Дополнительных поколений или заголовков на объект нет.
- **Неиспользованный хвост старого блока не возвращается до `reset()`** → принятая цена O(1) bump-аллокации; возврат к старым остаткам потребовал бы списка курсоров. Размер 4096 по умолчанию снижает частоту такого простоя, а пользователь может передать свой `BlockSource`; `reset()` возвращает не-home блоки и восстанавливает только bump home-блока.
- **Нулевой начальный счётчик `Ptr`** → допустим только один владелец, получивший объект после `new`; обычный путь — `make`. Сырой указатель на объект с уже существующими владельцами нельзя передавать как новый без понимания контракта; это документируется.
- **Неверное CRTP-наследование** → `RefCounted<DerivedT>` проверяет `std::is_final_v<DerivedT> or std::has_virtual_destructor_v<DerivedT>` при инстанцировании `release()`; дальнейшее наследование без виртуального деструктора запрещено, иначе удаление через `DerivedT*` было бы неполным. Полиморфная иерархия использует `RefCounted<Base>` с виртуальным деструктором и конвертацию `Ptr<Derived>` в `Ptr<Base>`.
- **Пользовательский `ValueT` не соблюдает протокол счётчика** → concept проверяет вызываемость и `noexcept`, но не начальное значение; нулевой старт и delete-совместимый деструктор являются документированным предусловием.
