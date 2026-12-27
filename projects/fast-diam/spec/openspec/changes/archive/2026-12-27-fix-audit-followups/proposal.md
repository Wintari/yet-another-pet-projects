# Proposal

## Why

Аудит ядра выявил подтверждённые дефекты: `Optional::operator*() const` не компилируется для не-Grouped значений, `Required`-grouped поля остаются `nullptr` до ручного `operator->`, enum-API отдаёт primitive `UnderlyingType` вместо enum, диагностика `InvalidAvpLengthError` теряет Vendor-ID, а 24-битный `commandCode` не проверяется на уровне типа сообщения. Нужно закрыть эти пункты, не меняя осознанно принятые решения (двухпроходный encode, отсутствие MSVC, `as<T>()`).

## What Changes

- `Optional` получает рабочую const-перегрузку `operator*`; не-Grouped dereference возвращает `ValueType`, а не `UnderlyingType`.
- `Avp<EnumT>` хранит и возвращает само значение `EnumT` (вместо underlying-числа); неизвестные числовые значения по-прежнему сохраняются.
- При привязке арены к `Message` или новому Grouped `Data` все `Required`-grouped поля материализуются, включая вложенные; ленивое создание Grouped через `operator->` подчиняется тому же правилу.
- `decodeAvpFrameMeta` читает Vendor-ID из заголовка до проверки длины, поэтому `InvalidAvpLengthError::avp().key().vendor()` содержит фактический vendor, когда 12-байтный заголовок доступен.
- В `Message` добавляется `static_assert` на `commandCodeValue <= 0xFFFFFFU`.
- Тесты на перечисленные сценарии; docs/spec-дельта для `typed-messages` и `diameter-wire`.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: const-доступ к `Optional`, хранение enum-типа, материализация Required-grouped, диапазон `commandCode`.
- `diameter-wire`: контекст AVP-ошибки сохраняет vendor из доступного заголовка.

## Impact

- Код: `core/include/fastdiam/core/avp.hpp`, `message.hpp`, `decoder/avpFrameMeta.hpp`; тесты `avpTests.cpp`, `encodeTests.cpp`, `avpFrameMetaTests.cpp`.
- Публичный API `Avp<Enum>::get()` теперь возвращает ссылку на `EnumT`; это соответствует требованию «именно enum-типы».
- Зависимости не меняются. Вне scope: двухпроходный encode, портируемость на MSVC, `as<T>()`.
