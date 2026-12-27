# Design

## Context

См. `proposal.md`. `Message` сейчас создаётся через `arena->create<TypedMessageT>(header, arena)` в `makeMessage` и `decodeTypedMessageAfterHeader`. Оба места затем проверяют `requiredGroupedFieldsMaterialized`. Публичный конструктор Message допускает обход всех инвариантов.

## Decisions

### D1. `Message::create`

Сделать конструктор `Message` приватным. Публичный статический метод:

```cpp
[[nodiscard]] static MessagePtr<Message> create(const DiamHeader& headerValue, const ArenaPtr& arenaValue) noexcept;
```

Он проверяет `MessageInfo<Message>::matches(headerValue)` и `arenaValue`, затем `arena->allocate(sizeof(Message), alignof(Message))`, placement-new (`<new>`) в этот буфер, оборачивает указатель в `MessagePtr<Message>` и проверяет `requiredGroupedFieldsMaterialized`. При любом отказе возвращает `{}`. Так как это статический member, он имеет доступ к приватному конструктору.

### D2. Фабрики используют один вход

`makeMessage<T>` после создания арены возвращает `T::create(header, arena)`; `decodeTypedMessageAfterHeader` после проверки `matches(header)` вызывает `TypedMessageT::create(header, arena)` и при null возвращает `OutOfMemoryError`. Проверки готовности required-групп из обоих мест удаляются — они внутри `create`. Ошибки decode сохраняют порядок: UnknownMessageType до создания, затем OOM.

### D3. `BaseMessage`

Его единственный конструктор `BaseMessage(const DiamHeader&, ArenaPtr)` УЖЕ находится в `protected` ([message.hpp]); менять не нужно. Публичные copy/move удалены. `Message::create` — единственный доступ к приватному конструктору Message.

### D4. Тесты

В `messageTests.cpp`: `static_assert(not std::is_constructible_v<TestMessageA, const DiamHeader&, const ArenaPtr&>)`; `Message::create` с валидным header возвращает непустой MessagePtr и правильно читает поля; с другим key и с пустым ArenaPtr — пустой. Существующие makeMessage/decode/OOM-тесты должны пройти без правок.

## Risks / Trade-offs

- Вместо `arena->create<Message>` используется ручная пара allocate + placement new; ошибка после placement-new должна освобождать объект через временный `MessagePtr` до возврата. [Покрыть тестами OOM из прошлых изменений.]
- Прямые пользователи `Message(...)`/`arena->create<Message>` ломаются — это цель изменения; в тестах таких вызовов нет (проверено).
- Constraint decode-шаблона сейчас допускает произвольный `derived_from<BaseMessage>`; теперь он фактически требует `TypedMessageT::create`. [Можно сузить до Message; иначе добавить requires на create.]
- `as<T>()` по-прежнему опирается на ключ header (RTTI нет) — вне scope.