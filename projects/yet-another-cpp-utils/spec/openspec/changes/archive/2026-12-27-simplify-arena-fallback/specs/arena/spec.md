# Spec Delta: arena

## MODIFIED Requirements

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
