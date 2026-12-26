# intrusive-pointer Specification

## Purpose

Управлять временем жизни объекта через счётчик ссылок внутри самого объекта: без отдельного control block, с атомарным владением и фабрикой для размещения в куче. Публичные имена находятся в namespace `yautils::intrusive`.

## Requirements

### Requirement: Owning intrusive pointer

`Ptr<ValueT>` SHALL hold one owning reference to a `ValueT` whose public `addRef()` and `release()` are callable and `noexcept`, with initial count zero, without allocating a control block. `ValueT` SHALL have an accessible `noexcept` destructor and be deletable; the final release SHALL destroy it. Raw-pointer construction SHALL call `addRef()`; default construction and construction from `nullptr` SHALL be empty.

#### Scenario: Raw pointer becomes an owning reference
- **WHEN** an `Ptr<ValueT>` is constructed from a non-null `ValueT*` whose count is zero
- **THEN** the count becomes one and `get()` returns that same address.

#### Scenario: Empty pointer
- **WHEN** an `Ptr<ValueT>` is default-constructed or constructed from `nullptr`
- **THEN** `get()` returns `nullptr` and `operator bool` is false without calling `addRef()`.

#### Scenario: Destructor must be non-throwing and accessible
- **WHEN** a `ValueT` has an inaccessible or potentially throwing destructor
- **THEN** it does not satisfy the `Ptr` value-type contract.

### Requirement: Copying and moving ownership

Copy construction and copy assignment SHALL add a reference to the source object. Move construction and move assignment between distinct objects SHALL transfer the reference without changing its count and SHALL empty the source. Self-copy assignment SHALL leave the pointer and reference count unchanged.

#### Scenario: Copy keeps the object alive
- **WHEN** a `Ptr` is copied and the original is then reset
- **THEN** the count remains one and the copy still points to the same live object.

#### Scenario: Move transfers rather than duplicates
- **WHEN** a `Ptr` is moved into another pointer
- **THEN** the destination owns the original reference, the source is empty and the count is unchanged.

#### Scenario: Self-copy assignment
- **WHEN** a non-empty `Ptr` is copy-assigned to itself
- **THEN** its pointer and reference count are unchanged.

### Requirement: Releasing references and destroying at zero

Destroying a non-empty `Ptr` and calling `reset()` SHALL each release exactly one reference. The last release SHALL destroy the owned object exactly once. Releasing one pointer SHALL NOT invalidate other pointers to the same object.

#### Scenario: Last owner destroys the object
- **WHEN** the last `Ptr` owning an object is destroyed or reset
- **THEN** the object's `release()` reaches zero and the object is destroyed exactly once.

#### Scenario: Other owners remain valid
- **WHEN** one of two owning pointers is reset
- **THEN** the count decreases by one and the object remains usable through the other pointer.

### Requirement: Pointer-like observation

`Ptr<ValueT>` SHALL expose `get()`, `operator*`, `operator->` and an explicit `operator bool`; the boolean is true exactly when a pointer is held. Dereferencing an empty pointer SHALL violate a precondition and terminate without throwing.

#### Scenario: Access to an owned object
- **WHEN** a non-empty `Ptr<ValueT>` is dereferenced or observed
- **THEN** `operator*` and `operator->` reach the owned object and both `get()` and `operator bool` report that it is present.

#### Scenario: Empty dereference is rejected
- **WHEN** `operator*` or `operator->` is applied to an empty pointer
- **THEN** the program is terminated rather than returning a null reference.

### Requirement: Reusable atomic reference count

`RefCounted<DerivedT>` SHALL provide zero-initialized atomic count and public `noexcept` `addRef()` and `release()` for `DerivedT` derived from it. Its last release SHALL delete the exact `DerivedT` object. A non-final `DerivedT` SHALL require a virtual destructor; release SHALL be ill-formed otherwise. Copying or moving the counter SHALL be ill-formed.

#### Scenario: Derived object is deleted by its final release
- **WHEN** a type derives from `RefCounted<DerivedT>`, is owned through `Ptr`, and its last owner is reset
- **THEN** `delete` runs for the `DerivedT` object exactly once.

#### Scenario: Reference count cannot be copied
- **WHEN** code attempts to copy-construct or copy-assign a `RefCounted` object
- **THEN** the program is ill-formed.

#### Scenario: Further derivation without a virtual destructor is rejected
- **WHEN** a non-final type without a virtual destructor is used as `DerivedT` and `release()` is instantiated
- **THEN** the translation is ill-formed.

#### Scenario: Virtual-destructor base supports a polymorphic hierarchy
- **WHEN** `Base` derives from `RefCounted<Base>`, has a virtual destructor, and `Derived` derives from `Base`
- **THEN** the last `Ptr<Base>` destroys the `Derived` object through the virtual destructor.

### Requirement: Derived-to-base pointer conversion

`Ptr<OtherT>` SHALL implicitly convert to `Ptr<ValueT>` when `OtherT*` is convertible to `ValueT*`. Converting copy construction and assignment SHALL add one reference to the source target; converting move construction and assignment SHALL transfer the reference without changing the count and SHALL empty the source. Converting assignment SHALL release the destination's previous reference. Downcasts SHALL NOT be convertible.

#### Scenario: Copy conversion keeps the derived object alive
- **WHEN** a `Ptr<Derived>` is copied into a `Ptr<Base>` and the source is reset
- **THEN** the count decreases by one, the converted pointer remains valid and the object is destroyed once through the virtual destructor

#### Scenario: Move conversion transfers ownership
- **WHEN** a `Ptr<Derived>` is moved into a `Ptr<Base>`
- **THEN** the destination owns the original reference, the source is empty and the count is unchanged

#### Scenario: Downcast is rejected
- **WHEN** code tries to implicitly convert a `Ptr<Base>` to a `Ptr<Derived>`
- **THEN** the conversion is ill-formed

### Requirement: Custom deleter for RefCounted

`RefCounted<DerivedT, DeleterT = std::default_delete<DerivedT>>` SHALL store an optional deleter and invoke it once on the last release instead of calling `delete`. `DeleterT` SHALL be nothrow-invocable with `DerivedT*` and nothrow-move-constructible. The deleter SHALL remain alive for the duration of its invocation, even if it destroys the owning object. A stateful deleter SHALL be supplied through the `RefCounted` constructor; the default remains `std::default_delete<DerivedT>`.

#### Scenario: Stateful deleter survives invocation
- **WHEN** a stateful deleter calls `delete` on the owning object and then reads its own state
- **THEN** that state is still alive and the deleter is destroyed only after the call returns

#### Scenario: Custom deleter runs once
- **WHEN** the last owning `Ptr` to a `RefCounted<DerivedT, DeleterT>` object is released
- **THEN** the supplied deleter runs exactly once with that object and the default delete path is not taken.

#### Scenario: Default deleter is unchanged
- **WHEN** `RefCounted<DerivedT>` is instantiated without an explicit deleter
- **THEN** the last release destroys the object with `delete` as before.

### Requirement: Thread-safe reference accounting

Concurrent `addRef()` and `release()` calls on one object through different `Ptr` instances SHALL be data-race-free. The object SHALL be destroyed by exactly one thread, after that thread observes the final reference; destruction SHALL be ordered after earlier releases.

#### Scenario: Concurrent copies race with no lost references
- **WHEN** multiple threads copy an existing `Ptr` to the same object and then reset their copies
- **THEN** all references are accounted for and the object reaches zero only after every copy is released.

### Requirement: In-place heap factory

`make<ValueT>(arguments...)` SHALL allocate storage without throwing and construct `ValueT` in place with the forwarded arguments, returning an owning `Ptr<ValueT>`. If allocation fails, it SHALL return an empty pointer. The constructor SHALL run once and SHALL be nothrow-constructible from those arguments.

#### Scenario: Factory creates one owned object
- **WHEN** `make<ValueT>` is called with arguments accepted by `ValueT`
- **THEN** it returns a non-empty pointer to one object constructed with those exact arguments.

#### Scenario: Allocation failure produces an empty pointer
- **WHEN** storage for the object cannot be allocated
- **THEN** `make` returns an empty pointer without throwing or terminating.

### Requirement: Exception-free intrusive pointer API

All `Ptr` and `RefCounted` operations and `make` SHALL be `noexcept` and SHALL compile with exceptions and RTTI disabled. No ownership operation SHALL throw; a violated precondition SHALL terminate.

#### Scenario: Exception-free compilation
- **WHEN** the intrusive-pointer tests and public header are compiled with `-fno-exceptions -fno-rtti`
- **THEN** the translation succeeds and the public ownership operations can be called from a `noexcept` context.
