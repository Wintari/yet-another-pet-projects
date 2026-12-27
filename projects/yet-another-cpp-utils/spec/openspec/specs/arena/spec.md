# arena Specification

## Purpose

Быстро выдавать выровненные участки памяти под множество короткоживущих объектов: нетемплейная arena живёт в первом блоке, растёт блоками одного аллокатора и не платит за аллокацию на каждом запросе. Публичные имена находятся в namespace `yautils::allocators`.

## Requirements

### Requirement: Non-template arena creation

`yautils::allocators::Arena` SHALL be a non-template class constructible only through `makeArena`. `makeArena(source)` SHALL consume blocks and block size from the supplied lvalue source; `makeArena()` SHALL use the internal new-backed source of 4096-byte blocks. Both overloads SHALL be `noexcept` and SHALL return `Ptr<Arena>`, empty when creation fails or the source block is too small for the metadata and embedded arena.

#### Scenario: Creation from a supplied source
- **WHEN** `makeArena(source)` is called with a usable block source
- **THEN** it returns a non-empty `Ptr<Arena>` and the first block comes from that source.

#### Scenario: Creation without an argument
- **WHEN** `makeArena()` is called
- **THEN** it returns a non-empty `Ptr<Arena>` backed by the internal new-based source.

#### Scenario: Block geometry is too small
- **WHEN** the supplied source reports a `blockSize()` too small for the block metadata and embedded `Arena`
- **THEN** `makeArena` returns an empty pointer without requesting a block.

### Requirement: Block source interface

A source passed to `makeArena(source)` SHALL expose public `noexcept` methods `blockSize()`, `blockAlignment()`, `allocateBlock()` and `releaseBlock(void*)` callable through an lvalue reference. `BlockAllocator<blockBytes, alignment, blocksPerChunk>` SHALL satisfy this interface.

#### Scenario: Template block allocator is a valid source
- **WHEN** `makeArena` is called with a live `BlockAllocator<4096, 4096, 16>`
- **THEN** the call is well-formed and the arena obtains its blocks from that allocator object.

### Requirement: Block source geometry

Source `blockSize()` SHALL be positive and stable. `blockAlignment()` SHALL be a stable power of two at least `alignof(void*)`. Every returned block SHALL provide at least `blockSize()` writable bytes and start at an address divisible by `blockAlignment()`.

#### Scenario: Source alignment and size are respected
- **WHEN** a source with `blockSize() == 4096` and `blockAlignment() == 4096` returns a block
- **THEN** the block starts at a multiple of 4096 and its size follows `blockSize()`.

### Requirement: Arena object resides in the first block

`Arena` SHALL place its complete object in the first block returned by its block source. After reserving space for that object, the remaining bytes of the first block SHALL be available to `allocate`. Ownership state and every block-list link SHALL also live in acquired blocks without an auxiliary allocation.

#### Scenario: The arena address belongs to the first block
- **WHEN** a source records the first block it returns to `makeArena`
- **THEN** the `Arena*` held by the returned pointer lies within that block's `blockSize()` bytes.

#### Scenario: First-block storage remains usable
- **WHEN** the caller requests an allocation that fits after the embedded arena metadata in the first block
- **THEN** the allocation succeeds inside that first block.

### Requirement: Aligned contiguous allocation

`Arena::allocate(std::size_t size, std::size_t alignment = alignof(std::max_align_t))` SHALL be `noexcept` and SHALL return either an address of `size` contiguous writable bytes aligned to `alignment`, or `nullptr`. `alignment` MUST be a nonzero power of two and is validated first. With a valid alignment, a request with `size == 0` SHALL return `nullptr` without changing arena state.

#### Scenario: Every successful allocation satisfies its alignment
- **WHEN** `allocate(size, alignment)` returns a non-null address
- **THEN** the address is a multiple of `alignment` and the next `size` bytes belong to the caller until the next `reset()` or arena destruction.

#### Scenario: Zero-size request
- **WHEN** `allocate(0)` is called
- **THEN** it returns `nullptr` and consumes no block capacity.

### Requirement: Non-overlapping no-header allocations

Within one allocation generation — from creation or the most recent reset until the next reset or destruction — successful allocations SHALL NOT overlap and SHALL stay within acquired blocks. Within a block, a successful request SHALL add no overhead beyond its size and alignment padding: it SHALL NOT store a per-object header or link and SHALL NOT initialize the returned bytes.

#### Scenario: Consecutive allocations remain distinct
- **WHEN** two allocations from the same arena generation succeed
- **THEN** their reserved byte ranges are disjoint and each lies inside one acquired block.

#### Scenario: Caller receives raw uninitialized storage
- **WHEN** an allocation succeeds
- **THEN** its bytes are returned without constructor calls and without initializing their contents.

### Requirement: Constant-time bump fast path

When the current block holds enough bytes for an aligned request, `allocate` SHALL satisfy it from the stored bump position and limit without calling any source operation and without walking the block list. Aligning and advancing the bump position SHALL be the only mutation on that path.

#### Scenario: In-capacity allocations do not touch the allocator
- **WHEN** several requests fit in the current block's remaining capacity
- **THEN** all succeed while the block allocator's acquisition and release counters stay unchanged.

### Requirement: Growth uses the original allocator

Когда текущий блок не вмещает запрос, помещающийся в свежий обычный блок, `Arena` SHALL запросить ровно один свежий блок у того же источника. Если источник вернул `nullptr`, запрос SHALL обслуживаться одним heap-блоком обычного размера; при отказе этого выделения `Arena` SHALL вернуть `nullptr` и SHALL NOT пробовать dedicated-блок. Запрос больше свежего обычного блока SHALL обслуживаться dedicated-блоком. Fallback SHALL NOT повторять запрос к источнику.

#### Scenario: A request beyond the current block grows once
- **WHEN** an allocation does not fit the current block and fits an empty block from the source
- **THEN** exactly one `allocateBlock()` call occurs on that same source and the allocation is served from the new block.

#### Scenario: Source exhaustion falls back to a heap-backed block
- **WHEN** the request fits a fresh regular block but the source returns `nullptr`
- **THEN** the allocation succeeds from a heap-backed block of the regular size and the source is not called again for that request.

#### Scenario: A fallback regular block becomes current
- **WHEN** growth uses the heap-backed fallback for a request that fits a fresh regular block
- **THEN** subsequent small allocations continue in that block without touching the source.

#### Scenario: Repeated growth stays with the same source
- **WHEN** allocations fit fresh blocks and the source keeps returning blocks
- **THEN** every acquired source block comes from the source used to create the arena.

### Requirement: Abandoned remainder stays unused

After growing and until the next `reset()`, the arena SHALL never use the abandoned remainder of the previous block again. Only the current block SHALL accept subsequent allocations, even when an older block could fit a smaller request.

#### Scenario: Abandoned remainder stays unused
- **WHEN** a request triggers growth, no reset follows, and the previous block still has a small remainder
- **THEN** subsequent smaller allocations use the current block and never that remainder.

### Requirement: Intrusive block list and exact return

`Arena` SHALL хранить удерживаемые блоки в `List`, ссылки которой живут только в этих блоках. Каждый удерживаемый блок SHALL быть достижим только через этот список. При финальном освобождении каждый source-блок SHALL быть передан ровно один раз тому же источнику, а каждый heap-блок SHALL быть освобождён ровно один раз парным aligned deallocation.

#### Scenario: Destruction returns all blocks once
- **WHEN** the last `Ptr<Arena>` is released after several growths
- **THEN** the source receives every source-owned block exactly once and no heap-owned block.

#### Scenario: Heap blocks are not returned to the source
- **WHEN** the last `Ptr<Arena>` is released after a heap-backed fallback
- **THEN** its aligned deallocation happens exactly once and the source does not receive that block.

### Requirement: Ownership through intrusive pointer

`makeArena` SHALL return an owning `Ptr<Arena>`; copies share ownership and the last release SHALL destroy the arena and release its blocks. The source passed to `makeArena(source)` SHALL remain caller-owned and SHALL outlive every arena pointer; arena SHALL NOT destroy it.

#### Scenario: Copies extend arena lifetime
- **WHEN** one arena pointer is copied and the original is reset
- **THEN** the arena and its blocks stay alive until the copy is also released.

#### Scenario: Last owner releases the arena
- **WHEN** the final owning pointer is destroyed or reset
- **THEN** all source-owned blocks are returned to the source, all heap-owned blocks are deallocated, and the embedded arena object is destroyed once.

### Requirement: Default new-backed source

`makeArena()` SHALL use an internal new-backed source with `yautils::allocators::defaultArenaBlockSize` equal to 4096 bytes for the first block and every growth. Every such block SHALL be 4096 bytes and aligned to 4096. The same source SHALL remain in effect for the whole arena lifetime. If acquiring the first block fails, the returned pointer SHALL be empty.

#### Scenario: Default arena grows from the same fallback
- **WHEN** a default arena exhausts its first 4096-byte block and keeps allocating
- **THEN** later blocks are obtained from its internal new-based source rather than another source.

### Requirement: Byte storage and manual destruction

`Arena::allocate` SHALL return raw storage only and SHALL NOT call constructors or destructors. `create` and `createArray` SHALL call constructors explicitly. `Arena` SHALL NOT invoke destructors for objects in its storage, whether or not the caller performed cleanup. The caller is responsible for ending nontrivial lifetimes before `reset()` or the last arena pointer release.

#### Scenario: Arena release does not destroy placed objects
- **WHEN** a caller placement-constructs an object with a non-trivial destructor, explicitly ends its lifetime, and then releases the last pointer
- **THEN** the arena returns its blocks without invoking the destructor again.

### Requirement: Resettable arena

`Arena` SHALL provide `void reset() noexcept`. Reset SHALL release every retained block except the home block: source-owned blocks SHALL be returned to the same source exactly once and heap-owned blocks SHALL be deallocated exactly once. It SHALL keep the home block current and restore the bump position to immediately after the embedded `Arena` object. Source, geometry, and reference count SHALL stay unchanged; reset SHALL NOT call `allocateBlock` or destructors. Pointers returned before reset SHALL be invalid; `Arena` does not track them.

#### Scenario: Reset drops grown blocks and rewinds
- **WHEN** an arena has grown to several blocks and `reset()` is called
- **THEN** every non-home source block is returned to the source once, every heap-owned block is deallocated once, the home block stays current, and the next allocation begins after the embedded arena metadata.

#### Scenario: Reset without growth is harmless
- **WHEN** `reset()` is called while only the home block is retained
- **THEN** the source is not called, the bump position is restored, and the arena remains usable.

#### Scenario: Pointers before reset become invalid
- **WHEN** `reset()` runs after earlier allocations
- **THEN** the caller must not use pointers returned before reset; using them is undefined and no runtime check is provided.

### Requirement: Typed object creation

`Arena` SHALL provide template `create<ValueT>(arguments...)` returning `ValueT*`. It SHALL be available only when `ValueT` is a non-array object type nothrow-constructible from the arguments and SHALL be `noexcept`. Allocation failure SHALL return `nullptr` without invoking the constructor. Success SHALL start exactly one `ValueT` lifetime at an address aligned for `ValueT`; no destructor registration SHALL be stored.

#### Scenario: Object is constructed in arena storage
- **WHEN** `arena.create<Widget>(7)` succeeds
- **THEN** exactly one `Widget(7)` is constructed at an aligned address inside the arena.

#### Scenario: Failed object allocation calls no constructor
- **WHEN** the arena cannot supply storage for `create<Widget>()`
- **THEN** it returns `nullptr` and does not invoke the constructor.

### Requirement: Typed array creation

`Arena` SHALL provide template `createArray<ValueT>(std::size_t count) noexcept`. It SHALL be available only when `ValueT` is a non-array object type that is nothrow-default-constructible. For zero count, allocation failure, or unrepresentable `count * sizeof(ValueT)`, it SHALL return `nullptr` without constructing elements. Otherwise it SHALL create one `ValueT[count]` array object with exactly `count` value-initialized elements and return a pointer to its first element.

#### Scenario: Array elements are constructed contiguously
- **WHEN** `arena.createArray<Widget>(3)` succeeds
- **THEN** three `Widget` objects are constructed in order and the returned pointer addresses the first.

#### Scenario: Empty or impossible array is rejected
- **WHEN** count is zero or `count * sizeof(ValueT)` overflows
- **THEN** `createArray` returns `nullptr` without changing arena state or requesting a block.

### Requirement: Exception-free arena API

All `makeArena` and `Arena` operations, including `addRef` and `release` used by `Ptr`, SHALL be `noexcept` and SHALL compile with exceptions and RTTI disabled. Failure SHALL be reported by an empty pointer or `nullptr`, and a violated precondition SHALL terminate.

#### Scenario: Exception-free compilation
- **WHEN** the arena tests and public header are compiled with `-fno-exceptions -fno-rtti`
- **THEN** the translation succeeds and all public arena operations can be called from a `noexcept` context.

### Requirement: Dedicated blocks for requests larger than a regular block

`Arena` SHALL satisfy a request that cannot fit in a fresh regular block from a dedicated block owned by the arena, allocated from aligned heap storage. The returned storage SHALL be contiguous, aligned to the requested alignment and cover the requested size. A successful dedicated allocation SHALL NOT change the current bump position or current block. Dedicated blocks SHALL be released exactly once on `reset()` or final arena release.

#### Scenario: Over-sized request succeeds
- **WHEN** `allocate(size, alignment)` is called with a representable `size` that cannot fit a fresh regular block
- **THEN** it returns a non-null aligned address and the block source is not called.

#### Scenario: Bump position stays unchanged
- **WHEN** an over-sized request is served by a dedicated block
- **THEN** the next small request that fits the current block continues from the previous bump position.

#### Scenario: Requested alignment beyond block alignment
- **WHEN** `alignment` is greater than the source's `blockAlignment`
- **THEN** the dedicated block still satisfies the requested alignment.

#### Scenario: Dedicated block is released once
- **WHEN** an arena with a dedicated block is reset or its last owner is released
- **THEN** the dedicated block is deallocated exactly once and no source `releaseBlock()` is called for it.

### Requirement: Unrepresentable requests are rejected

`Arena` SHALL treat a request as unrepresentable only when its size, together with block metadata and alignment padding, cannot be represented in `std::size_t`. `allocate` SHALL return `nullptr` without requesting a source block or heap storage, leaving the bump position and block list unchanged. A request that merely exceeds a fresh regular block's capacity is representable and SHALL NOT be rejected.

#### Scenario: Overflowing request leaves state unchanged
- **WHEN** the requested size plus block metadata and alignment padding overflows `std::size_t`
- **THEN** `allocate` returns `nullptr`, the block source receives no call, and the bump position is unchanged.

#### Scenario: Representable over-sized request is accepted
- **WHEN** the requested size exceeds a fresh regular block's usable capacity but is representable
- **THEN** `allocate` succeeds from a dedicated block.

### Requirement: Failed fallback preserves the arena

`Arena` SHALL return `nullptr` when a growth request still fails after the single heap fallback is attempted. The bump position, block list, existing allocations and future usability SHALL remain intact. Source failure alone SHALL NOT fail the request: `Arena` SHALL attempt one regular-size heap-backed block and SHALL NOT try a dedicated block after that attempt fails.

#### Scenario: Allocation can retry after a failed fallback
- **WHEN** both the source and the regular heap fallback fail once and the source later supplies a block
- **THEN** the next fitting allocation succeeds using that block.

#### Scenario: Failed fallback changes nothing
- **WHEN** both the source and the regular heap fallback allocation fail
- **THEN** `allocate` returns `nullptr`, existing allocations remain intact, and no dedicated-block allocation is attempted.

#### Scenario: No dedicated retry after a failed regular heap fallback
- **WHEN** the request fits a fresh regular block, the source returns `nullptr`, and the regular-size heap allocation fails
- **THEN** `allocate` returns `nullptr` without attempting a dedicated-block allocation.
