# Design: messages/<source>/avps.hpp и enum-значения

## Layout

Физический include-корень code-репозитория — `include/`; `generated/include` больше не используется. Внутри него:

```text
include/fastdiam/messages/
  rfc6733/avps.hpp
  ts29272/avps.hpp
  ts29272/ulr.hpp
  ts29272/ula.hpp
```

AVP принадлежат источнику: `_avp_output_path` для RFC 6733 → `fastdiam/messages/rfc6733/avps.hpp`, для TS 29.272 → `fastdiam/messages/ts29272/avps.hpp`. Message → `fastdiam/messages/ts29272/<camel message>.hpp`. Все типы остаются в `namespace fastdiam`. CMake include-каталог — `include`; generated tests остаются в `generated/tests`.

## Enum catalog

Новый `generator/sources/s6a-enumerations.json`: ключ — AVP name, `source` — документ/версия/раздел, `members` — `name`, `value`, `label`. Генератор загружает его отдельно от CCF, валидирует: есть ровно все Enumerated AVP и нет лишних; identifiers уникальны и валидны; numeric values уникальны в enum и влезают в uint32; source проходит `_check_source`. Сгенерированный `enum class <Avp>Enum : std::uint32_t` содержит все члены `Name = N` с комментарием исходной метки; пустой enum запрещён. Неизвестное значение на wire по-прежнему можно получить `static_cast`.

Где TS 29.272 отсылает к другому источнику, значения взяты из него: TS 29.212 V18.2.0 §5.3.17/31/46/47 (QCI, RAT-Type, pre-emption), TS 32.422 V18.7.0 §5.3/5.9a/5.10.x (job type, trace depth, report/logging/measurement/collection periods), RFC 6733 §8.11 (Auth-Session-State), RFC 7683 §7.6 (OC-Report-Type), RFC 7944 §9.1 (DRMP), RFC 8583 §7.2 (Load-Type).

`Report-Interval` из TS 32.422 имеет разные meaning для одного числа в зависимости от RAT (например, 0 = 250 ms в UMTS, 120 ms в LTE/NR). Поэтому члены названы нейтрально `Value0`…`Value14`, а комментарий перечисляет значения для UMTS/LTE/NR; не одно имя не выдаётся за универсальное.

`Day-Of-Week-Mask` не Enumerated: RFC 5777 §4.2.4 задаёт Unsigned32 bitmask. Строка каталога исправляется на Unsigned32 с source RFC 5777 §4.2.4; enum для неё не создаётся.
