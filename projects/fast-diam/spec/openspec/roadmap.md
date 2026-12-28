# 3GPP Diameter roadmap: HSS-first

Этот файл фиксирует принятый порядок полного покрытия 3GPP Diameter и правила раскладки
сгенерированных заголовков. Это план покрытия, а не активный OpenSpec change:
каждый шаг оформляется отдельным change по мере реализации.

## Scope и источник перечня

Опорный реестр — TS 29.230 V18.4.0, Table 4.1 (3GPP-specific application identifiers).
В нём 54 application ID; они ссылаются на 36 TS (35 в серии 29.x + TS 32.296).
Дополнительно к полному 3GPP Diameter относятся TS 29.230 (реестр) и TS 32.299
(Diameter charging applications), а базой служат RFC 6733 и RFC 4006.

Полное покрытие документа означает: все его команды, AVP, Grouped-типы, enum-значения
и обязательные ссылки на словари; общий AVP-словарь генерируется один раз и переиспользуется.
Порядок ниже покрывает документы целиком; поэтому некоторые TS приносят и не-HSS интерфейсы.

## Порядок реализации

### 0. База

1. RFC 6733 — Diameter Base Protocol (не 3GPP, обязательная основа).
2. TS 29.230 — реестр App-ID, command-code, AVP-code и result-code.

### 1. HLR/HSS — первая очередь

1. TS 29.272 — S6a/S6d, S7a/S7d, S13/S13′.
2. TS 29.273 — SWx и остальные EPS AAA-интерфейсы.
3. TS 29.228 — Cx/Dx, signalling flows и message contents.
4. TS 29.229 — Cx/Dx, protocol details.
5. TS 29.328 — Sh, flows и message contents.
6. TS 29.329 — Sh, protocol details.
7. TS 29.336 — S6m/S6n/S6t.
8. TS 29.338 — S6c/SGd.
9. TS 29.173 — SLh.
10. TS 29.109 — Zh/Zn/Zpn.
11. TS 29.234 — Wx/Pr.
12. TS 29.344 — PC4a.
13. TS 29.388 — V4.

### 2. Соседние subscriber/service-exposure приложения

14. TS 29.330 — Sc.
15. TS 29.172 — SLg.
16. TS 29.128 — T6a/T6b.
17. TS 29.368 — Tsp.
18. TS 29.337 — T4.
19. TS 29.153 — Ns.
20. TS 29.154 — Nt/Nta.
21. TS 29.343 — PC2.
22. TS 29.345 — PC6/PC7.
23. TS 29.389 — V6.
24. TS 29.468 — MB2-C.
25. TS 29.283 — Diameter Data Management.
26. TS 29.140 — MM10.
27. TS 29.061 — Gmb/SGmb.

### 3. PCC/charging

28. TS 29.212 — Gx/Gxx/Sd/S15/St.
29. TS 29.214 — Rx.
30. TS 29.215 — S9/S9a.
31. TS 29.219 — Sy.
32. TS 29.217 — Np.
33. TS 32.296 — Re.
34. TS 32.299 — Diameter charging applications (Rf/Ro); здесь же RFC 4006.

### 4. Legacy-хвост

35. TS 29.209 — Gq.
36. TS 29.210 — Gx over Gy.
37. TS 29.211 — Rx (legacy).

Порядок внутри HSS-блока учитывает зависимости: TS 29.228/29.229 до Zh (TS 29.109) и
Sc (TS 29.330); Sh (TS 29.328/29.329) после Cx; TS 29.344 до TS 29.345/29.388;
TS 29.388 до TS 29.389. Пары 29.228+29.229, 29.328+29.329 и 29.214/29.215
реализуются вместе.

Текущее состояние: реализован только узкий срез TS 29.272 — ULR/ULA (команда 316);
полное покрытие TS 29.272 начинается с этого плана.

## Формат сгенерированных заголовков

В корне code-репозитория одна папка `fastdiam/` — она же build include root; внутри `core/`, `avps/`, `messages/`. Модуль `messages` — сообщения, модуль `avps` — общий AVP-словарь источников; `include/` появляется только в install.

```text
fastdiam/avps/
  rfc6733/avps.hpp             # RFC 6733 AVP vocabulary; имя источника rfc6733, не base
  ts29272/avps.hpp             # TS 29.272 AVP vocabulary (значения enum уже внутри)
fastdiam/messages/
  ts29272/ulr.hpp              # UlrData, Ulr
  ts29272/ula.hpp              # UlaData, Ula
```

Публичные include-пути: `fastdiam/avps/<source>/avps.hpp` и `fastdiam/messages/<source>/<message>.hpp`.
Для следующих TS действует тот же принцип; source — имя TS/RFC источника (`ts29272`, `rfc6733`).
Для TS-папки имя по номеру TS, а не по интерфейсу: S6a и S6d — одно приложение (App-ID 16777251).

- Все сгенерированные типы живут в плоском `namespace fastdiam`; папки не превращаются в namespace.
- AVP (включая enum и Grouped Data) принадлежат словарю источника в `avps/` и
  переиспользуются всеми интерфейсами; сообщения принадлежат приложению/TS в `messages/`.
- Значения enum берутся из reviewed `generator/sources/s6a-enumerations.json` (source,
  member name, uint32 value, label); генератор проверяет полноту и уникальность; пустых enum нет.
- `MessageRegistry` / alias вида `S6aRegistry` не генерируются: registry собирает пользователь.
- Message-заголовок включает нужные AVP и `core/message.hpp`, не включает `core/decode.hpp` и
  `core/encode.hpp`.
- Generator: `--out` — корень репозитория (по умолчанию `fast-diam`, содержит `fastdiam/`);
  `--check` проверяет `fastdiam/avps` и `fastdiam/messages` и сообщает missing/changed/stale. Вывод детерминирован.
- Имена файлов/папок читаемые, нижним camelCase; без склеенных сокращений вроде `ulrUla`.

Примечание: `Report-Interval` из TS 32.422 зависит от RAT (одно число — разные интервалы).
Поэтому его члены — нейтральные `Value0`…`Value14`, а комментарий перечисляет значения
UMTS/LTE/NR. `Day-Of-Week-Mask` — не enum, а Unsigned32 bitmask по RFC 5777 §4.2.4.
