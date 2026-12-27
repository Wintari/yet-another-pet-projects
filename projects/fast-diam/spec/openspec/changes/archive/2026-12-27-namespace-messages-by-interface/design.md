# Design: namespace messages by interface

## Interface groups

Сообщение принадлежит интерфейсной группе, определяемой его application ID: текущий `16777251` → `s6aS6d`. Папка и вложенный namespace называются одинаково, lowerCamel и без подчёркиваний: `s6aS6d`, `cxDx`, `shPh`, `s6cSgd`, `s6mS6nS6t`; одиночные — `swx`, `slh`, `zh`, `pc4a`, `v4`. Парные интерфейсы живут в одной папке/группе. Один TS может давать несколько групп: TS 29.272 — S6a/S6d, S13/S13′, S7a/S7d.

## Namespaces and shared AVPs

AVP-типы (включая enum и Grouped Data) остаются в `namespace fastdiam` — это общий словарь. Message-типы и их Data получают namespace группы: `fastdiam::s6aS6d::Ulr`. Путь: `fastdiam/messages/s6aS6d/ulr.hpp`, `.../ula.hpp`. AVP-пути не меняются: `fastdiam/avps/ietf/base.hpp`, `fastdiam/avps/3gpp/ts29272.hpp`.

## Generator

В генераторе вводится explicit mapping application-id → interface group (сейчас `16777251 → s6aS6d`). Для message-файла output path = `fastdiam/messages/<group>/<camel message>.hpp`, а содержимое оборачивается в `namespace fastdiam::<group>`. AVP-файлы остаются в `namespace fastdiam`. `--check` и остальные правила без изменений; registry не генерируется, message-заголовки не включают decode/encode.
