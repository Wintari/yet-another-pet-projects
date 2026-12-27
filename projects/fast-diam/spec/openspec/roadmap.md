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

## Формат сгенерированных заголовков и namespace

Публичный include-корень: `fastdiam/`. Сегмента `generated` в include-пути нет.

```text
include/fastdiam/
  avps/
    ietf/base.hpp              # RFC 6733 AVP vocabulary
    3gpp/ts29272.hpp           # TS 29.272 AVP vocabulary
  messages/
    s6aS6d/
      ulr.hpp                  # UlrData, Ulr
      ula.hpp                  # UlaData, Ula
```

AVP (включая enum и Grouped Data) остаются общим словарём в `namespace fastdiam` и
переиспользуются всеми интерфейсами. Сообщения раскладываются по папкам интерфейсов и
получают namespace этого интерфейса: `fastdiam::s6aS6d::Ulr`, `fastdiam::s6aS6d::Ula`.
Парные интерфейсы группируются вместе; имена папок/namespace — lowerCamel без подчёркиваний:
`s6aS6d`, `cxDx`, `shPh`, `s6cSgd`, `s6mS6nS6t`. Одиночные интерфейсы — по своему имени:
`swx`, `slh`, `zh`, `pc4a`, `v4`. Папка интерфейсная, а не по номеру TS: один TS может
давать несколько групп интерфейсов.

- AVP лежат по источнику: `fastdiam/avps/ietf/base.hpp`, `fastdiam/avps/3gpp/ts29272.hpp`.
- Message-файлы лежат в `fastdiam/messages/<interfaceGroup>/<message>.hpp`; один файл на
  request/answer.
- `MessageRegistry` / alias вида `S6aRegistry` не генерируются: registry собирает пользователь:
  `fastdiam::MessageRegistry<fastdiam::s6aS6d::Ula, fastdiam::s6aS6d::Ulr>`.
- Message-заголовок не включает `core/decode.hpp` и `core/encode.hpp`; только нужные AVP и
  `core/message.hpp`.
- Generator `--out` задаёт include-корень; `--check` проверяет все ожидаемые файлы и сообщает
  missing/changed/stale. Вывод детерминирован по source-набору.

Правило для будущих групп: имя интерфейса/пары в нижнем camelCase без `_`, например
`s6aS6d`, `cxDx`, `shPh`. Оно совпадает с названием папки и namespace сообщений.
