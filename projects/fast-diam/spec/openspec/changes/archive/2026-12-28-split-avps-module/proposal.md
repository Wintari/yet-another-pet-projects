# Proposal: вернуть отдельный модуль avps

Вынести AVP-заголовки из модуля `messages` в отдельный верхнеуровневый модуль `avps/include/fastdiam/avps/<source>/avps.hpp`. В корне code-репозитория будут `core/`, `avps/`, `messages/` — каждый со своим `include/`.

## Why

AVP-словарь — самостоятельный слой: он общий для многих TS и не является частью `messages`. Пользователь хочет видеть `avps` отдельной папкой рядом с `messages`, как `core`.

## What Changes

- `messages/include/fastdiam/messages/<source>/avps.hpp` → `avps/include/fastdiam/avps/<source>/avps.hpp`.
- Message-заголовки остаются в `messages/include/fastdiam/messages/...`.
- Public include: `<fastdiam/avps/...>` и `<fastdiam/messages/...>`; namespace не меняется.
- CMake получает include root `avps/include`; generator получает отдельный `--avps-out`.
- Roadmap и grammar-generator spec обновляются.

Вне scope: изменения enum, типов AVP, namespace, CMake alias target.
