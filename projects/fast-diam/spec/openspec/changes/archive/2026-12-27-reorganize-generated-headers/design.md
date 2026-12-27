# Design: reorganize generated headers

## Целевая раскладка

```text
include/fastdiam/
  avps/
    ietf/base.hpp
    3gpp/ts29272.hpp
  messages/
    3gpp/ts29272/ulr.hpp
    3gpp/ts29272/ula.hpp
```

`avps/ietf/base.hpp` содержит RFC-6733-словарь (enum, leaf-AVP, Grouped Data). `avps/3gpp/ts29272.hpp` содержит AVP с источником TS 29.272 (включая enum и Grouped Data). `messages/3gpp/ts29272/ulr.hpp` и `ula.hpp` содержат только `UlrData`/`UlaData` и `Message`-алиасы. S6a и S6d — одно приложение (App-ID 16777251), поэтому имя папки — номер TS, а не имя интерфейса.

## Namespace

Все типы остаются в `namespace fastdiam`:

```cpp
fastdiam::SessionId        // AVP
fastdiam::Ulr              // Message-алиас
```

Подпапки `avps`, `ietf`, `3gpp`, `messages`, `ts29272` не превращаются в namespace: иначе публичное имя `fastdiam::messages::ts29272::Ulr` слишком длинное. AVP-словарь и сообщения уже разделены файлами и include-зависимостями.

## Registry и include-путь

`S6aRegistry` не генерируется. Пользователь пишет:

```cpp
#include <fastdiam/messages/3gpp/ts29272/ulr.hpp>
#include <fastdiam/messages/3gpp/ts29272/ula.hpp>
#include <fastdiam/core/decode.hpp>

using S6aRegistry = fastdiam::MessageRegistry<fastdiam::Ula, fastdiam::Ulr>;
```

Message-заголовки не включают `decode.hpp`/`encode.hpp`; registry-тесты объявляют alias локально.

## Генератор

`--out` задаёт include-корень (по умолчанию `generated/include`), а генератор пишет относительные файлы под `fastdiam/`. Mapping строится по source-метаданным AVP: RFC 6733 → `avps/ietf/base.hpp`, TS 29.272 → `avps/3gpp/ts29272.hpp`; message source TS 29.272 → `messages/3gpp/ts29272/<camel message>.hpp`. `--check` сравнивает все ожидаемые файлы и сообщает missing/changed/stale.

Альтернативы: одна старая головка с реестром (отвергнута — смешение словаря и интерфейса), AVP внутри interface-папки (отвергнута — дублирование общих AVP), namespace-зеркало путей (отвергнута — длинные имена).
