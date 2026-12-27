# Spec Delta: arena

## ADDED Requirements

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

`Arena` SHALL return `nullptr` when a growth request still fails after the heap fallback is attempted. The bump position, block list, existing allocations and future usability SHALL remain intact. Source failure alone SHALL NOT fail the request: a heap fallback SHALL be attempted first.

#### Scenario: Allocation can retry after a failed fallback
- **WHEN** both the source and its heap fallback fail once and the source later supplies a block
- **THEN** the next fitting allocation succeeds using that block.

#### Scenario: Failed fallback changes nothing
- **WHEN** both the source and the heap fallback allocation fail
- **THEN** `allocate` returns `nullptr` and existing allocations remain intact.

## MODIFIED Requirements

### Requirement: Growth uses the original allocator

Когда текущий блок не вмещает выровненный запрос и запрос помещается в свежий обычный блок, `Arena` SHALL запросить ровно один свежий блок у того же источника, что дал первый блок. Если источник вернул `nullptr` или запрос не помещается в свежий обычный блок, запрос SHALL обслуживаться heap-backed блоком: обычным, который становится текущим, или dedicated. Fallback SHALL NOT повторять запрос к источнику.

#### Scenario: A request beyond the current block grows once
- **WHEN** an allocation does not fit the current block and fits an empty block from the source
- **THEN** exactly one `allocateBlock()` call occurs on that same source and the allocation is served from the new block.

#### Scenario: Source exhaustion falls back to a heap-backed block
- **WHEN** the request fits a fresh regular block but the source returns `nullptr`
- **THEN** the allocation succeeds from a heap-backed block and the source is not called again for that request.

#### Scenario: A fallback regular block becomes current
- **WHEN** growth uses the heap-backed fallback for a request that fits a fresh regular block
- **THEN** subsequent small allocations continue in that block without touching the source.

#### Scenario: Repeated growth stays with the same source
- **WHEN** allocations fit fresh blocks and the source keeps returning blocks
- **THEN** every acquired source block comes from the source used to create the arena.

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
## REMOVED Requirements

### Requirement: Impossible requests leave state unchanged

**Reason**: Запрос больше свежего обычного блока теперь не является невозможным: он обслуживается dedicated-блоком; отдельное требование `Unrepresentable requests are rejected` покрывает только переполнение размера.

**Migration**: Проверять представимость размера; слишком большие AVP более не отвергаются. См. `Dedicated blocks for requests larger than a regular block` и `Unrepresentable requests are rejected`.

### Requirement: Failed growth preserves the arena

**Reason**: Отказ источника сам по себе больше не является отказом аллокации — после него выполняется heap fallback; новое поведение описывает требование `Failed fallback preserves the arena`.

**Migration**: Обновить проверки, ожидающие `nullptr` при отказе источника: теперь отказ возможен только вместе с отказом heap fallback.
