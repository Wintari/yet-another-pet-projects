# intrusive-containers Specification

## Purpose

Дать универсальный односвязный интрузивный список со встроенными ссылками, а на его основе — готовые LIFO-стек и FIFO-очередь, которые не выделяют память под элементы. Публичные имена находятся в namespace `yautils::intrusive`.

## Requirements

### Requirement: Links live in elements

`List<ValueT>` SHALL store elements only through a link inherited from `Link<ValueT>` inside each `ValueT`. The link SHALL hold only the next-element pointer; the list SHALL hold head and tail pointers and an O(1) element count. Creating a list or adding and removing elements SHALL NOT allocate memory.

#### Scenario: A node occupies no separate allocation
- **WHEN** a value derived from `Link<ValueT>` is added to a list
- **THEN** its list membership is stored inside that value and no allocation occurs.

#### Scenario: List basics use embedded links only
- **WHEN** list operations run on a non-empty list
- **THEN** they change or read only the list state and links already inside its elements.

### Requirement: LIFO front push and pop

`pushFront(value)`, `popFront()`, `front()`, `back()`, `empty()` and `size()` SHALL be `noexcept`. `pushFront(value)` SHALL prepend a non-null node and increment the count; into an empty list it SHALL make the node both front and back. `popFront()` SHALL return the front node, detach it and decrement the count, or return `nullptr` when empty. Removing the sole node SHALL clear both ends. `front()` SHALL return the front node without modifying the list.

#### Scenario: Last pushed node is popped first
- **WHEN** several nodes are pushed with `pushFront` and then removed with `popFront`
- **THEN** they are returned in reverse insertion order and `size()` falls by one after each pop.

#### Scenario: Removing from an empty list
- **WHEN** `popFront()` is called on an empty list
- **THEN** it returns `nullptr`, `empty()` stays true and `size()` stays zero.

#### Scenario: Singleton ends stay consistent
- **WHEN** `pushFront` inserts the only node and later `popFront` removes it
- **THEN** after insertion `front()` and `back()` are that node and after removal both are `nullptr` with size zero.

### Requirement: Back insertion for queues

`pushBack(value)` SHALL append a non-null node at the tail in O(1), set it as `back()` and increment the count. `back()` SHALL return the most recently appended node without modifying the list or `nullptr` when empty. Pushing into an empty list SHALL make the node both `front()` and `back()`.

#### Scenario: FIFO order through the list
- **WHEN** nodes A and B are appended with `pushBack` and a node is removed with `popFront`
- **THEN** `front()` is A, `back()` is B and `popFront()` returns A.

#### Scenario: Appending to an empty list
- **WHEN** `pushBack` inserts the first node
- **THEN** `front()` and `back()` both point to that node and `size()` is one.

### Requirement: Popped nodes can be linked again

`popFront()` SHALL clear the removed node's next link before returning it. The caller SHALL push only a node that is not currently linked in any list of the same list type. A popped node SHALL be valid input for `pushFront` or `pushBack` of any list of that type.

#### Scenario: Reinsert a removed node
- **WHEN** a node is popped from one list and pushed into another list of the same `ValueT`
- **THEN** the new list contains it at the requested end with no duplicate node allocation.

#### Scenario: Reinsert into the same list
- **WHEN** a node is popped and immediately pushed back
- **THEN** it becomes the front or back node and the list count returns to its previous value.

### Requirement: Non-mutating traversal

`front() const`, `back() const` and `nextOf(const ValueT*) const` SHALL return const pointers without altering the list; non-const overloads SHALL return `ValueT*`. Starting at `front()` and repeatedly calling `nextOf(node)` SHALL visit each of the list's `size()` nodes exactly once in front-to-back order and SHALL return `nullptr` after the tail. Calling `nextOf` for a node not in this list violates its precondition.

#### Scenario: Walk from front to tail
- **WHEN** a caller follows `nextOf` from `front()` until `nullptr`
- **THEN** it visits the elements in list order without changing `front()` or `size()`.

#### Scenario: Const traversal preserves constness
- **WHEN** a caller reads `front()`, `back()` and `nextOf` on a const list
- **THEN** every returned pointer is const and the list is not modified.

### Requirement: Non-owning list and movable handle

`List` SHALL NOT destroy or copy any element when it is destroyed or popped. Its copy operations SHALL be ill-formed. Move operations and `swap` SHALL transfer or exchange head, tail and count without changing nodes, leaving a moved-from list empty. The link SHALL be non-copyable and non-movable.

#### Scenario: Destroying a list leaves nodes alive
- **WHEN** a list containing nodes with non-trivial destructors is destroyed
- **THEN** it drops only its own head, tail and count and calls no node destructor.

#### Scenario: Moving transfers the sequence
- **WHEN** a non-empty list is moved to another list
- **THEN** the destination traverses the same nodes in the same order and the source is empty.

#### Scenario: Copying a list handle is rejected
- **WHEN** code tries to copy-construct or copy-assign a `List`
- **THEN** the program is ill-formed.

### Requirement: Intrusive stack adapter

`Stack<ValueT>` SHALL be a non-owning adapter over `List<ValueT>` with `noexcept` operations `push`, `pop`, `top`, `empty` and `size`. `push` SHALL add a node at the stack top, `pop` SHALL remove and return the most recently pushed node or `nullptr` when empty, and `top` SHALL observe it without mutation. It SHALL allocate no memory and use the same embedded link.

#### Scenario: Stack returns most recently pushed node
- **WHEN** nodes are pushed and then popped from a `Stack`
- **THEN** `top` and `pop` observe and return them in reverse push order.

#### Scenario: Stack empty operations
- **WHEN** `top` or `pop` is called on an empty `Stack`
- **THEN** it returns `nullptr` and `empty()` remains true.

### Requirement: Intrusive queue adapter

`Queue<ValueT>` SHALL be a non-owning adapter over `List<ValueT>` with `noexcept` operations `push`, `pop`, `front`, `back`, `empty` and `size`. `push` SHALL append at the tail, `pop` SHALL remove and return the oldest node or `nullptr` when empty, and `front`/`back` SHALL return the oldest/newest node or `nullptr` when empty without mutation. Every queue operation SHALL take O(1) time.

#### Scenario: Queue returns oldest pushed node
- **WHEN** nodes are pushed and then popped from a `Queue`
- **THEN** `front` and `pop` observe and return them in the original push order.

#### Scenario: Queue keeps both ends consistent
- **WHEN** the queue is non-empty
- **THEN** `front` is the next node to pop, `back` is the most recently pushed node and `empty` is true exactly when `size` is zero.

#### Scenario: Empty queue observers
- **WHEN** `front()` or `back()` is called on an empty queue
- **THEN** it returns `nullptr` and `size()` stays zero.

#### Scenario: Queue can empty and be reused
- **WHEN** the last node is popped and another node is then pushed
- **THEN** the queue has one node and `front()` equals `back()`.

### Requirement: Adapter ownership and exception-free contract

`Stack` and `Queue` SHALL be non-copyable, movable, and SHALL NOT destroy or own nodes. Moving either adapter SHALL transfer its sequence and leave the source empty. All list, stack and queue operations and the link constructors/destructors SHALL be `noexcept` and compile with exceptions and RTTI disabled.

#### Scenario: Moving a stack or queue transfers nodes
- **WHEN** a non-empty stack or queue is moved to another adapter
- **THEN** the destination has the same nodes and size and the source is empty.

#### Scenario: Adapter destruction does not own nodes
- **WHEN** a stack or queue holding nodes with non-trivial destructors is destroyed
- **THEN** no node destructor is called.

#### Scenario: Exception-free compilation
- **WHEN** the intrusive-containers tests and public header are compiled with `-fno-exceptions -fno-rtti`
- **THEN** the translation succeeds and every list, stack and queue operation can be called from a `noexcept` context.
