# Design

## Context

См. `proposal.md`. Текущий `Optional` хранит `bool present`; decode выставляет его через `details::markOptionalPresent`, grouped `operator->` выставляет при успешном создании, а scalar `operator->`/`operator*`/`get()`/`set()` — нет. `Avp<Grouped>::operator->` смешивает чтение и создание; const-перегрузка — единственный путь без создания.

## Goals / Non-Goals

**Goals:** явные `value()`/`valueOrNew()` для grouped и Optional; non-const `operator->`/`operator*` используют `valueOrNew`, const — `value`; запись через `Optional::set()` и non-const `get()` выставляет presence.

**Non-Goals:** менять storage/presence-layout, decoder, `Repeated`, `markPresent` или формат wire; вводить `reset()`/`emplace()`.

## Decisions

### D1. `Avp<Grouped>`: `value()` и `valueOrNew()`

Приватный член-указатель переименовать из `value` в `groupedValue`, чтобы освободить имя метода. `value()` возвращает указатель без создания (обе перегрузки const/non-const); `valueOrNew()` (non-const) содержит прежнюю get-or-create логику с проверкой успеха bind и выставляет ничего (флага у Avp нет).

### D2. Mapping операторов

`operator->()` non-const вызывает `valueOrNew()`; `operator->() const` — `value()`. `operator*()` non-const — `*valueOrNew()`, const — `*value()`. Для Required<Grouped> методы доступны по наследованию.

### D3. Optional presence

`Optional` получает `value()` и non-const `valueOrNew()`:
- `value()` возвращает указатель без создания и без изменения `present`: для Grouped — `AvpType::value()`, для inline — `&AvpType::get()`.
- `valueOrNew()` для Grouped вызывает `AvpType::valueOrNew()` и при ненулевом результате ставит `present = true`; для inline ставит `present = true` и возвращает `&AvpType::get()`.
- `operator->`/`operator*` делегируют в `valueOrNew()`/`value()`.

Дополнительно, по выбранному варианту A: `Optional::set(const ValueType&)` и non-const `get()` (constrained `not GroupedValue`) выставляют `present`; const `get()` не меняет. `get()`/`set()` вызываются через `AvpType::` из helper-методов, чтобы `value()` не задел флаг. Для Grouped `get()`/`set()` отсутствуют как и раньше (constraint).

### D4. OOM-контракт

`valueOrNew()` сохраняет контракт предыдущего change: при неудачной материализации возвращает nullptr и НЕ выставляет present. Разрешён повторный вызов.

### D5. Тесты

В `encodeTests.cpp` добавить типы/проверки: default Optional scalar: `value()` не меняет exists, `valueOrNew()` ставит; `set()` и non-const `get()` ставят, const `get()`/`value()` не ставят. Для grouped: `value()` null без создания, `valueOrNew()` создаёт/ставит, const `operator->` = value path, non-const = valueOrNew. Проверить, что существующие round-trip тесты проходят (set теперь сам ставит presence).

## Risks / Trade-offs

- Non-const `get()` и `operator->` теперь меняют `exists()`: скалярное чтение через non-const объект считается намеренным использованием valueOrNew-пути. Для чтения без побочного действия есть `value()`/const-доступ.
- `value()` для inline Optional возвращает указатель на хранимое (дефолтное) значение даже при `exists() == false`; это сохраняет прежний const-`operator->` контракт. [Проверяется тестом.]
- `set()` теперь скрывает base `set` и тоже ставит presence; decoder вызывает base через `static_cast<AvpType&>`, поэтому не зависит от этого.
- Новые имена `value()`/`valueOrNew()` публичны; меняется только добавление, кроме расширения поведения `set/get`.