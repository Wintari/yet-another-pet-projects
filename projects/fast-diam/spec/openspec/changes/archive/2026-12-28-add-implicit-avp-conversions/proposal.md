# Proposal: add implicit Avp conversions

Сделать не-grouped `Avp<...>` удобно присваиваемым в обе стороны со своим `ValueType`: неявное чтение и неявное присваивание через `set()`. Также разрешить неявное создание leaf-значений из view/seconds для строк, октетов и Time.

## Why

Сейчас `Avp` доступен только через `get()`/`set()`, поэтому `uint32_t x = avp;` и `avp = 42u;` не компилируются. Для удобства пользовательского кода нужны неявные conversion/assignment операторы. `set()` возвращает bool (нет арены/OOM), но в обычном коде этот результат обычно не проверяется; assignment будет делегировать в set().

## What Changes

- `UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString`, `Time`: убрать explicit у конструкторов из `std::string_view`/`span`/`uint32_t`.
- Для всех не-grouped `Avp`: implicit `operator ValueType&()` / `operator const ValueType&() const` и `operator=(const ValueType&) noexcept`, эквивалентный `set()`.
- String/Octet assignment также принимает `std::string_view`/span через неявное создание ValueType; string assignment дополнительно принимает `std::string_view` напрямую.
- `Required<AvpT>` пробрасывает assignment базового Avp; `Optional<AvpT>::operator=` выставляет `exists()=true` только при успешном set.
- `set()` остаётся bool-возвращающим; grouped Avp не получает implicit assignment (использует operator->/value).
