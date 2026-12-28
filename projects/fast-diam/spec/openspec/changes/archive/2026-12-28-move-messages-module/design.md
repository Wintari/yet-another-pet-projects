# Design: messages module include root

Физическое дерево:

```text
messages/
  include/fastdiam/messages/
    rfc6733/avps.hpp
    ts29272/avps.hpp
    ts29272/ulr.hpp
    ts29272/ula.hpp
```

`core` уже имеет `core/include/fastdiam/core`; новый модуль зеркалит это. Публичный include-путь остаётся `fastdiam/messages/...`, поэтому include-директивы и код не меняются. CMake `fastdiamGenerated` указывает на `messages/include`. Generator default `--out` = `fast-diam/messages/include`, `--check` проверяет этот же корень.
