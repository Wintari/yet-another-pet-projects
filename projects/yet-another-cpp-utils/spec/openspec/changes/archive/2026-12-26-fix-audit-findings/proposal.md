# Proposal

## Why

Аудит выявил в `Expected` необоснованную переупаковку сохранённого успеха через converting-конструктор (тихий перевод success в error либо ошибка компиляции для допустимого `ValueT`), несоответствие деструкторов заявленному `noexcept`-контракту и вводящую в заблуждение диагностику `reflect` для ссылочного поля. Цель — исправить эти дефекты; вопрос constexpr-бюджета `staticHash` в change не входит.

## What Changes

- `expected`: внутренние ветки сохранения value (`mapError`, `orElse` и аналогичные) конструируют результат через `std::in_place`, не полагаясь на converting-конструктор; успех сохраняется для `ValueT = Unexpected<...>`, `UnexpectTag` и вложенного `Expected`.
- `expected`: деструкторы `Expected` и `Unexpected` явно объявляются `noexcept`.
- `reflect`: диагностика различает непробуемую форму (например, ссылочное поле) и превышение `maxFields`; ссылочное поле получает сообщение о неподдерживаемой форме.
- Регрессионные тесты для обеих библиотек; публичный API и CMake-конфигурация не меняются.

## Capabilities

### New Capabilities

(нет)

### Modified Capabilities

- `expected`: сохранение успеха при монодических операциях для wrapper-подобных `ValueT`; `noexcept`-деструкторы.
- `reflect`: диагностика непробуемой формы агрегата отличается от диагностики превышения лимита полей.

## Impact

`libs/expected/include/yautils/expected.hpp`, `libs/expected/tests/expectedTests.cpp`, `libs/reflect/include/yautils/reflect.hpp`, `libs/reflect/CMakeLists.txt` (ожидаемая диагностика compile-fail), при необходимости README. Новых зависимостей и breaking changes нет.
