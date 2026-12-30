# Design: cleanup-template-constraints

## Concepts

В `message.hpp`: `ApplicationIdType`, `CommandCodeType`; Message и MessageInfo принимают `GroupedValue DataT` и concept-constrained типы. Совместимость: `(CommandCodeT::hasFixedCommandCode or not ApplicationIdT::hasFixedApplicationId)`. `CommandCode<Id>` имеет `requires (Id <= 0xFFFFFFU)`.

`CommandCodeInfo`/`CommandCodeTraits` удалены. `MessageInfo::hasFixedCommandCode = CommandCodeT::hasFixedCommandCode`, `commandCode` вычисляется consteval-lambda как applicationId (для Any — 0).

## Other constraints

`MessageRegistry` ограничен `MessageClass` concept. `AvpSchema` и `decodeAvpFields` — `GroupedValue DataT`; fieldCount<=64 и adjacency requirements выражены requires. `BitMaskEnum` заменяет три static_assert в BitMask. `Enum32` заменяет enum/AvpValueDecoder проверки. `Repeated` requires min<=max, `swapBytes` requires width 2/4/8.

## Tests

В messageTests фиктивные `uint32_t value`-структуры заменены на `Required<Avp<..., Unsigned32, ...>>`, чтобы они действительно удовлетворяли GroupedValue; проверка значения использует set/get.
