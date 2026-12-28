# Design: implicit Avp conversions

## Decisions

1. Для generic/enum/string/octet специализаций `Avp` добавить `operator const ValueType&() const noexcept`, `operator ValueType&() noexcept` и `operator=(const ValueType&) noexcept`.
2. Assignment для generic/enum просто копирует в `value`; для string/octet вызывает существующий `set()` и игнорирует bool (set остаётся с прежней семантикой; ошибка не меняет значение). String Avp также получает overload `operator=(std::string_view)`, чтобы работал `avp = "text"` без двух user-defined conversions.
3. `Required` пробрасывает `operator=` через using. `Optional` определяет `operator=(const ValueType&) requires (!GroupedValue<ValueType>)`: при успехе set выставляет present=true; при неудаче present не меняется. Optional сохраняет свой copy/move assignment.
4. `Optional` наследует conversion-операторы Avp; отсутствие presence проверяется отдельно через exists()/bool (как и у value()).
5. Grouped Avp не получает implicit conversion/assignment: владение данными в арене и возможный OOM при создании значения делают это опасным; использует operator->/value.
6. `UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString`, `Time` теряют explicit у constructors из своих базовых view/seconds.
7. `set()` и контракт существующих ошибок не меняются.
