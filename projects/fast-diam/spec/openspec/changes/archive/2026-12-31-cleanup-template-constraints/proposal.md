# Proposal: cleanup-template-constraints

## Why

В core осталось много проверок типов и значений через `static_assert` и избыточный `CommandCodeInfo`/`CommandCodeTraits`. Это не даёт нормальных diagnostics и перегружает шаблоны. `Message` при этом не был ограничен `GroupedValue`, хотя его Data — aggregate из Diameter-полей.

## What Changes

- `Message`/`MessageInfo` ограничены concept-параметрами: `GroupedValue DataT`, `ApplicationIdType ApplicationIdT`, `CommandCodeType CommandCodeT`; any-command разрешён только с any-application через requires.
- Удалить `CommandCodeInfo` и `CommandCodeTraits`; `MessageInfo::hasFixedCommandCode` снова вычисляется от `CommandCodeT::hasFixedCommandCode`, `commandCode` — как у applicationId (0 для wildcard).
- `CommandCode<Id>` ограничен `requires (Id <= 0xFFFFFFU)`.
- `create`/`createWithApplicationId` заменяют static_assert на requires; `MessageRegistry` — на `MessageClass` concept.
- `AvpSchema`/`decodeAvpFields`/`dispatchFieldIndex` — на `GroupedValue`/font fieldCount constraints; `BitMask` — на `BitMaskEnum`; enum AVP — на `Enum32`; `Repeated` и `swapBytes` — на requires.
- Тесты: фиктивные Message Data заменены валидными `Required<Avp<...>>` полями.

## Capabilities

### Modified Capabilities

- `typed-messages`: Message template argument constraints and any-command compatibility expressed as concepts.

## Impact

`fastdiam/core/{message,decode,avp,bitMask}.hpp`, `core/decoder/{avpDecoder,avpSchema,avpFrameMeta}.hpp`, tests и docs.
