# Design: модуль avps

```text
avps/
  include/fastdiam/avps/
    rfc6733/avps.hpp
    ts29272/avps.hpp
messages/
  include/fastdiam/messages/
    ts29272/ulr.hpp
    ts29272/ula.hpp
```

`_avp_output_path` возвращает `fastdiam/avps/rfc6733/avps.hpp` и `fastdiam/avps/ts29272/avps.hpp`; message-пути не меняются. `fastdiamGenerated` получает оба include-корня: `messages/include` и `avps/include`. Generator CLI сохраняет `--out` для messages include root и добавляет `--avps-out` для AVP include root (defaults: `fast-diam/messages/include`, `fast-diam/avps/include`). `--check` проверяет оба корня.

AVP-заголовок TS будет включать `<fastdiam/avps/rfc6733/avps.hpp>` (а не messages-путь); прочие include-директивы остаются как есть.
