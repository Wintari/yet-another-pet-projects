# Proposal

## Why

После обязательной материализации Required-grouped полей нехватка памяти больше не замечается: `operator->` возвращает `nullptr`, результат нигде не проверяется, а release-encode принимает это за пустую группу. В wire уходит структурно неверный AVP вместо ошибки OOM.

## What Changes

- Материализация Required-grouped сообщает успех/неуспех; частично материализованная группа не публикуется через `operator->`.
- `makeMessage` при такой нехватке памяти возвращает пустой `MessagePtr`; `decode` не может вернуть частично материализованное сообщение и выдаёт `OutOfMemoryError` штатным путём.
- Тесты на failure-путь и дельта `typed-messages` с правилом обработки отказа материализации.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: поведение Required-grouped материализации при нехватке памяти арены.

## Impact

`core/include/fastdiam/core/avp.hpp`, `core/include/fastdiam/core/message.hpp`, тесты `core/tests`; публичные сигнатуры не меняются. Спека — `typed-messages`.