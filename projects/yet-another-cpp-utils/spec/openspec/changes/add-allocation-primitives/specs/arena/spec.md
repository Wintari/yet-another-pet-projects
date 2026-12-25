# arena

## Purpose

Быстро выдавать выровненные участки памяти под множество короткоживущих объектов: нетемплейная arena живёт в первом блоке, растёт блоками одного аллокатора и не платит за аллокацию на каждом запросе. Публичные имена находятся в namespace `yautils::allocators`.

## ADDED Requirements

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
- **THEN** the address is a multiple of `alignment` and the next `size` bytes belong to the caller until arena destruction.

#### Scenario: Zero-size request
- **WHEN** `allocate(0)` is called
- **THEN** it returns `nullptr` and consumes no block capacity.

### Requirement: Non-overlapping no-header allocations

Successful allocations SHALL NOT overlap while their arena lives and SHALL stay within acquired blocks. Within a block, a successful request SHALL add no overhead beyond its size and alignment padding: it SHALL NOT store a per-object header or link and SHALL NOT initialize the returned bytes.

#### Scenario: Consecutive allocations remain distinct
- **WHEN** two allocations from the same arena succeed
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

Except for a request whose size alone exceeds a fresh block's usable data capacity, when the current block cannot fit an aligned request, `Arena` SHALL request exactly one fresh block from the same source that supplied its first block. If that block can hold the aligned request, it SHALL link the block and satisfy the request from it. It SHALL NOT switch sources or use `new` for a custom source.

#### Scenario: A request beyond the current block grows once
- **WHEN** an allocation does not fit the current block and fits an empty block from the source
- **THEN** exactly one `allocateBlock()` call occurs on that same source and the allocation is served from the new block.

#### Scenario: Repeated growth stays with the same source
- **WHEN** allocations force multiple block growths
- **THEN** every acquired block comes from the source used to create the arena.

### Requirement: Abandoned remainder stays unused

After growing, the arena SHALL never use the abandoned remainder of the previous block again. Only the current block SHALL accept subsequent allocations, even when an older block could fit a smaller request.

#### Scenario: Abandoned remainder stays unused
- **WHEN** a request triggers growth while the previous block still has a small remainder
- **THEN** subsequent smaller allocations use the current block and never that remainder.

### Requirement: Impossible requests leave state unchanged

If `size` alone exceeds the usable data capacity of a fresh block, `allocate` SHALL return `nullptr` before requesting a block. If a freshly acquired block cannot hold the aligned request, `Arena` SHALL release that block immediately and return `nullptr`; the candidate SHALL NOT be linked and the previous bump position and block list SHALL stay unchanged.

#### Scenario: Oversized request changes nothing
- **WHEN** the requested size exceeds what a fresh block can hold after its metadata
- **THEN** `allocate` returns `nullptr` and the block source receives no call.

#### Scenario: Unusable fresh block is returned
- **WHEN** a fresh block is acquired but cannot hold the aligned request
- **THEN** the arena releases that block and returns `nullptr` without changing its current block or bump position.

### Requirement: Failed growth preserves the arena

If the block source returns `nullptr` during growth, `allocate` SHALL return `nullptr`, SHALL leave the current bump position and all successful allocations intact, and SHALL leave the arena usable for later requests.

#### Scenario: Allocation can retry after the source recovers
- **WHEN** growth fails once and the same source then supplies a block
- **THEN** the next fitting allocation succeeds using that block.

### Requirement: Intrusive block list

`Arena` SHALL maintain the blocks it retains as a `List` whose links live only in those blocks. Each retained block SHALL be reachable only through that list.

#### Scenario: Retained block links live in their blocks
- **WHEN** the arena acquires additional blocks through growth
- **THEN** every retained block is reachable through the list and its link resides inside that block without a separate allocation.

### Requirement: Home-block retention

When the arena's final owner releases it, `Arena` SHALL pass every retained block except the home block to the same source exactly once through `releaseBlock`. The home block is the first block returned by that source and contains the embedded `Arena` object. `Arena` SHALL NOT pass the home block to `releaseBlock`; its storage remains allocated after the arena is destroyed.

#### Scenario: Destruction returns every non-home block once
- **WHEN** the last `Ptr<Arena>` is released after several growths
- **THEN** the source receives every retained block except the home block exactly once, receives no home block, and no block is received twice.

### Requirement: Ownership through intrusive pointer

`makeArena` SHALL return an owning `Ptr<Arena>`; copies share ownership and the last release SHALL destroy the arena and return every retained block except its home block. The source passed to `makeArena(source)` SHALL remain caller-owned and SHALL outlive every arena pointer; arena SHALL NOT destroy it.

#### Scenario: Copies extend arena lifetime
- **WHEN** one arena pointer is copied and the original is reset
- **THEN** the arena and its blocks stay alive until the copy is also released.

#### Scenario: Last owner releases the arena
- **WHEN** the final owning pointer is destroyed or reset
- **THEN** every block except the first (home) block is returned to the source and the embedded arena object is destroyed once.

### Requirement: Default new-backed source

`makeArena()` SHALL use an internal new-backed source with `yautils::allocators::defaultArenaBlockSize` equal to 4096 bytes for the first block and every growth. Every such block SHALL be 4096 bytes and aligned to 4096. The same source SHALL remain in effect for the whole arena lifetime. If acquiring the first block fails, the returned pointer SHALL be empty. The first block is the home block and SHALL NOT be returned to the source or freed by the arena on release.

#### Scenario: Default home block is retained
- **WHEN** the last owning pointer of a default arena is released after growth
- **THEN** the source receives every block except the first one and the first block storage stays allocated.

#### Scenario: Default arena grows from the same fallback
- **WHEN** a default arena exhausts its first 4096-byte block and keeps allocating
- **THEN** later blocks are obtained from its internal new-based source rather than another source.

### Requirement: Byte storage has no automatic object lifetime

`Arena` SHALL manage raw storage only. It SHALL NOT call constructors or destructors of objects that the caller constructs in its allocations; the caller SHALL end those lifetimes before releasing the last arena pointer when cleanup is required.

#### Scenario: Arena release does not destroy placed objects
- **WHEN** a caller placement-constructs an object with a non-trivial destructor in arena storage and releases the last pointer without destroying it
- **THEN** the arena returns every block except the home block without invoking that object's destructor.

### Requirement: Exception-free arena API

All `makeArena` and `Arena` operations, including `addRef` and `release` used by `Ptr`, SHALL be `noexcept` and SHALL compile with exceptions and RTTI disabled. Failure SHALL be reported by an empty pointer or `nullptr`, and a violated precondition SHALL terminate.

#### Scenario: Exception-free compilation
- **WHEN** the arena tests and public header are compiled with `-fno-exceptions -fno-rtti`
- **THEN** the translation succeeds and all public arena operations can be called from a `noexcept` context.
