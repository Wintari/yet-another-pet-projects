# block-allocator Specification

## Purpose

Выдавать блоки любого допустимого размера с явно заданным выравниванием из общих new-фрагментов, автоматически расширяться и повторно использовать освобождённые блоки через LIFO-стек. Публичные имена находятся в namespace `yautils::allocators`.

## Requirements

### Requirement: Explicit block alignment

`BlockAllocator<blockBytes, alignment, blocksPerChunk>` SHALL accept `blocksPerChunk > 0`, `blockBytes >= sizeof(void*)`, and a power-of-two `alignment >= alignof(void*)`. `blockSize()` SHALL return `blockBytes`, `blockAlignment()` SHALL return `alignment`, and every block SHALL provide exactly `blockBytes` writable bytes at an address divisible by `alignment`. `blockBytes` SHALL NOT be rounded or required to be a power of two. Invalid geometry SHALL make the instantiation ill-formed.

#### Scenario: Alignment is independent of block size
- **WHEN** `BlockAllocator<17, 32, 8>` returns a block
- **THEN** `blockSize()` is 17, `blockAlignment()` is 32, the address is a multiple of 32 and all 17 bytes are writable.

#### Scenario: Non-power-of-two block size with another alignment
- **WHEN** `BlockAllocator<24, 8, 4>` returns a block
- **THEN** its size is 24 bytes, its address is a multiple of 8 and the size is not rounded.

#### Scenario: Invalid geometry is rejected
- **WHEN** `alignment` is not a power of two or is below `alignof(void*)`, `blockBytes < sizeof(void*)`, `blocksPerChunk == 0`, or the chunk size is not representable
- **THEN** the program is ill-formed.

### Requirement: New-backed chunks of blocksPerChunk blocks

`BlockAllocator` SHALL obtain storage only by allocating a chunk through `new`. It SHALL request a new chunk only when its free-block stack is empty. Every chunk SHALL contain exactly `blocksPerChunk` block slots, one embedded chunk link and its alignment padding; no `new` call SHALL be made per block.

#### Scenario: A chunk serves blocksPerChunk allocations
- **WHEN** `BlockAllocator<4096, 4096, 8>` allocates its first eight blocks
- **THEN** all eight come from one chunk and only the ninth allocation requests another chunk.

#### Scenario: No per-block allocation
- **WHEN** many blocks are obtained from one chunk
- **THEN** the underlying new allocation count does not grow per block.

### Requirement: Slot stride and non-overlap

A chunk SHALL start with a block region whose slot `i` begins at `chunkStart + i * slotStride`, where `slotStride = alignUp(blockBytes, alignment)`. Every slot SHALL expose exactly `blockBytes` usable bytes, slots SHALL NOT overlap, and the region SHALL end after the last usable block byte. Chunk metadata and padding SHALL stay after that region in the same allocation without overlapping block bytes.

#### Scenario: Wide alignment sets the stride
- **WHEN** `BlockAllocator<17, 32, 3>` returns consecutive blocks of one chunk
- **THEN** their start addresses differ by 32 bytes and each exposes only 17 writable bytes without overlap.

#### Scenario: Narrow alignment rounds only the stride
- **WHEN** `BlockAllocator<17, 8, 3>` returns consecutive blocks of one chunk
- **THEN** their start addresses differ by 24 bytes, each is a multiple of 8 and each exposes 17 writable bytes without overlap.

#### Scenario: Metadata stays outside block storage
- **WHEN** a caller writes exactly `blockSize()` bytes to every block of a chunk
- **THEN** no written byte reaches another block or the chunk metadata.

### Requirement: LIFO stack of free blocks

`releaseBlock(block)` SHALL push a block onto one LIFO stack whose links are embedded in the freed blocks, with no auxiliary node. `allocateBlock()` SHALL pop that stack before requesting a new chunk. After a successful `releaseBlock(block)`, the next successfully allocated block SHALL be the same address.

#### Scenario: The most recently released block is reused
- **WHEN** blocks A and B are released in that order and then two allocations succeed
- **THEN** the first returns B and the second returns A.

#### Scenario: Free-list links need no extra allocation
- **WHEN** a block is released and reallocated
- **THEN** its free-stack link is stored in the block's own bytes and no separate node allocation occurs.

### Requirement: Chunk list and destruction

`BlockAllocator` SHALL keep every allocated chunk in a `List` through a chunk link embedded in that chunk. Destroying the allocator SHALL free every chunk exactly once through the matching new deallocation, SHALL require no prior release of live blocks, and SHALL invalidate all blocks it supplied.

#### Scenario: Destruction frees all chunks
- **WHEN** an allocator that acquired several chunks is destroyed without returning every block
- **THEN** all chunks are deallocated without a separate node allocation or a leak.

#### Scenario: Blocks do not outlive their allocator
- **WHEN** an allocation is still checked out and the allocator is destroyed
- **THEN** the block becomes invalid and the caller must not access it again.

### Requirement: Release preconditions and harmless null

`releaseBlock(nullptr)` SHALL be a no-op. Otherwise `releaseBlock(block)` SHALL accept only a block returned by the same allocator and not yet released. Using a block after `releaseBlock`, passing a foreign block, or releasing one block twice SHALL violate the contract.

#### Scenario: Null release leaves state unchanged
- **WHEN** `releaseBlock(nullptr)` is called
- **THEN** the free stack, its count and all chunks stay unchanged.

#### Scenario: Rejected double release
- **WHEN** the same block is passed to `releaseBlock` after it was already released
- **THEN** the caller has violated the allocator contract.

### Requirement: Growth failure preserves usable blocks

When a free stack is empty and the new-backed chunk allocation returns `nullptr`, `allocateBlock()` SHALL return `nullptr` without throwing or terminating, SHALL leave existing chunks and checked-out blocks valid, and SHALL allow a later request to retry growth.

#### Scenario: Retry after a failed chunk allocation
- **WHEN** growth fails once and the next new-backed allocation succeeds
- **THEN** the next `allocateBlock()` returns a block from the new chunk.

### Requirement: Exception-free block allocator API

All `BlockAllocator` operations and its destructor SHALL be `noexcept` and SHALL compile with exceptions and RTTI disabled. Allocation failure SHALL be reported only by `nullptr`; a violated precondition SHALL terminate or be invalid as stated above.

#### Scenario: Exception-free compilation
- **WHEN** the block-allocator tests and public header are compiled with `-fno-exceptions -fno-rtti`
- **THEN** the translation succeeds and allocator operations can be called from a `noexcept` context.
