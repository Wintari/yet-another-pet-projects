# Proposal: перенести generated-заголовки и заполнить enum-значения

Перенести AVP- и message-заголовки из `generated/include/fastdiam` в корень `include/fastdiam/messages`: один AVP-словарь `avps.hpp` на источник (RFC 6733 и TS 29.272) и message-заголовки в папке TS. Заполнить все сгенерированные `enum class` значениями из ревьюируемого каталога и исправить `Day-Of-Week-Mask` на `Unsigned32`.

## Why

Текущие пути разнесены по двум корням и двум осям (`avps/ietf/base.hpp`, `messages/3gpp/ts29272`), а сгенерированные enum пусты: в C++ есть только `enum class FooEnum {}`. Пользователь предложил структуру `messages/<source>/avps.hpp` и `messages/<source>/<message>.hpp` и указал, что имя RFC-словаря должно быть `rfc6733`, а не `base`.

## What Changes

- AVP и message-заголовки физически переносятся в `include/fastdiam/messages/<source>/`.
- RFC 6733: `messages/rfc6733/avps.hpp`; TS 29.272: `messages/ts29272/avps.hpp`, `ulr.hpp`, `ula.hpp`.
- Namespace остаётся плоским `fastdiam`; генерируемые типы не получают интерфейсных namespace.
- Добавляется reviewed `generator/sources/s6a-enumerations.json` (46 enum-типов, 251 значение) с источниками и label. Генератор выпускает именованные члены enum, проверяет полноту и уникальность каталога.
- `Day-Of-Week-Mask` исправляется с ошибочного `Enumerated` на `Unsigned32` (RFC 5777 §4.2.4 — битовая маска).

Вне scope: новые команды/AVP, проверка семантики enum-значений в decode/encode, покрытие других TS.
