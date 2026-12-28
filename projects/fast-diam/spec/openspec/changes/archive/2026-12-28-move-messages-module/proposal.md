# Proposal: перенести generated include в модуль messages

Перенести сгенерированные заголовки из корневого `include/` в `messages/include/` по образцу `core/include/`. Публичный include-путь `<fastdiam/messages/...>` и плоский namespace не меняются.

## Why

Сейчас `messages` существует только как часть публичного include-пути, а физический include-корень лежит в корне репозитория. Для единообразия с `core/include/` у messages должен быть собственный модульный include-корень.

## What Changes

- `include/fastdiam/messages/...` → `messages/include/fastdiam/messages/...`.
- CMake include-корень `fastdiamGenerated` → `${CMAKE_CURRENT_SOURCE_DIR}/messages/include`.
- Generator `--out` по умолчанию → `fast-diam/messages/include`.
- Документация/roadmap обновляются; содержимое и namespace заголовков не меняются.

Вне scope: переименование CMake target/alias и какие-либо изменения API.
