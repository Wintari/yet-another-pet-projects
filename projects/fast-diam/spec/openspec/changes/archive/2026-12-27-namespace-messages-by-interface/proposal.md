# Proposal: namespace messages by interface

Сгруппировать сгенерированные message-заголовки по интерфейсам (парные интерфейсы — вместе) и поместить message-типы в namespace соответствующей группы. AVP-словарь остаётся общим. Вне scope — новые команды/AVP и расширение среза.

## Why

Плоский namespace и папки по номеру TS теряют прикладную единицу: сообщения относятся к интерфейсу/паре интерфейсов, а не к документу TS. Например, TS 29.272 содержит несколько групп (S6a/S6d, S13/S13′, S7a/S7d), а S6a и S6d используют один command set.

## What Changes

- Путь сообщений: `fastdiam/messages/<interfaceGroup>/<message>.hpp`.
- Текущая пара S6a/S6d → папка и namespace `s6aS6d`; без нижних подчёркиваний.
- Типы сообщений — `fastdiam::s6aS6d::Ulr`, `fastdiam::s6aS6d::Ula` (и их Data).
- AVP остаются в `namespace fastdiam` и `fastdiam/avps/...`.
- Registry по-прежнему не генерируется.
