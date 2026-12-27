# Design

## Context

См. `proposal.md`. Текущий `Optional::operator*() const` обращается к приватному `Avp::value`, а enum-ветки `Optional` возвращают `UnderlyingType` (int) вместо `EnumT`. `Required`-grouped поля создаются только через не-const `operator->`; const-цепочка `encodedSize` видит `nullptr`. В `decodeAvpFrameMeta` ключ ошибки длины собирается до чтения Vendor-ID. `Message` не проверяет 24-битный `commandCode` на уровне типа.

## Goals / Non-Goals

**Goals:** исправить P1-2/P1-3, отдавать наружу enum-типы, сохранить vendor в контексте ошибки длины, добавить compile-time проверку commandCode.

**Non-Goals:** двухпроходный encode (осознанное решение), портируемость на MSVC, `as<T>()`.

## Decisions

### D1. Хранить enum как EnumT, а не как underlying integer

`Avp<EnumT>` хранит `EnumT value {}`; `get()` возвращает `const EnumT&` / `EnumT&`, `set(EnumT)` присваивает напрямую. `UnderlyingType` остаётся alias-ом для wire-конверсий (`static_cast` только в encoder/decoder). Enum-`class` с фиксированным underlying-типом представляет все значения underlying-типа, поэтому неизвестные номера сохраняются.

Альтернатива «оставить underlying-хранилище и отдавать прокси/reinterpret_cast» отклонена: это нарушает типизацию/lifetime и не даёт именно `EnumT*`. После D1 enum-ветки в `Optional` удаляются: общий путь через `get()` уже отдаёт `EnumT`.

### D2. Const-доступ к Optional

`Optional::operator*() const` возвращает `this->get()` (const `ValueType&`); `operator->() const` уже возвращает `&get()`. Не-Grouped ветки больше не различают enum и leaf.

### D3. Материализация Required-grouped — после привязки арены

До `bindArenaToData` у Grouped `Avp` `arena == nullptr`, поэтому `operator->` не создаёт данные. Хук ставится **после** привязки полей в `bindArenaToData`: после обхода полей вызывается `materializeRequiredGroupedData(data)`.

Хелпер обходит поля через `yautils::forEachField`; только для поля с `isRequired == true` и `GroupedValue<ValueType>` вызывает не-const `operator->`. Рекурсия получается естественно: созданный Grouped Data проходит прежний `bindArenaToData`, который снова материализует свои Required-grouped поля. Безусловно рекурсировать после `operator->` нельзя — это дало бы бесконечный цикл на уже созданном Data.

Хук в `bindArenaToData` покрывает оба входа: конструктор `Message` и ленивое создание через `Avp<Grouped>::operator->`. `Repeated`-узлы создаются через `bindArenaToField`; после `emplaceBack` не-const `operator->` создаёт Data и проходит тот же `bindArenaToData`.

### D4. Vendor-ID читается до проверки длины

В `decodeAvpFrameMeta` при установленном Vendor-бите и `bytes.size() >= 12` Vendor-ID читается сразу; `AvpKey` для `InvalidAvpLengthError` использует его. Для буфера короче 12 байт vendor неизвестен и остаётся 0. Данные не меняются — только контекст ошибки.

### D5. Command code 24 бита — static_assert в Message

`static_assert(commandCodeValue <= 0xFFFFFFU, ...)` в `Message`; то же ограничение уже было в `messageRouteKeyFor`, но только при построении реестра.

## Risks / Trade-offs

- `Avp<Enum>::get()` меняет возврат с value на reference; исходный код, читающий значение, совместим; ссылка допускает запись в обход `set`. [Митигация: тесты и ревью; при необходимости вернуть только const-ссылку и отдельный set.]
- Материализация добавляет аллокации для Required-grouped при создании объекта; без неё encode был сломан. [Митигация: тесты на отсутствие ручного operator-> и на повторный вызов без дублей.]
- Хук в `bindArenaToData` — внутренняя деталь; для некорректного пользовательского FieldT без `isRequired` проверка должна отключаться через `requires`.
- Диагностика vendor для буфера <12 байт по-прежнему не знает vendor — это неопределимо.

## Migration Plan

1. Сначала тесты в `avpTests.cpp`, `encodeTests.cpp`, `avpFrameMetaTests.cpp` (red до правок).
2. Затем `avp.hpp`, `message.hpp`, `avpFrameMeta.hpp`; прогнать все проверки fast-diam.
3. PR, merge, архивация change; замечания по двухпроходному encode/MSVC/`as<T>` не трогать.
