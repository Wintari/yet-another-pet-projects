# Design

## Context

См. `proposal.md` — Why. После архивации `add-expected` и `add-reflect` постоянные спеки уже описывают три capability; этот change меняет их публичные границы, а не добавляет библиотеки. Ключевое ограничение — C++20 и запрет исключений/RTTI; горячий путь `staticHash::find` и layout слотов не должны измениться без замера.

## Goals / Non-Goals

**Goals:**

- Один namespace `yautils` для всех публичных имён; внутренние детали не участвуют в публичном контракте.
- У `staticHash` один источник истины для layout/хеширования и один объект-план вместо пяти сырых template-параметров; фиксированный лимит 1024 и явная таблица attempts.
- Убрать семантический побочный эффект `Expected<void, ErrorT>::orElse` и склеить повторяющиеся реализации monadic overloads.
- Выровнять передачу visitor в `reflect` и убрать дублирование правил сборки/тестового знания о лимитах.

**Non-Goals:**

- Не менять алгоритм поиска, размер слота, `alignas(64)` и `if constexpr` fast path `staticHash` по существу.
- Не добавлять новые операции `expected`/`reflect`, и не расширять набор допустимых `ValueT` staticHash.
- Не переносить OpenSpec и `AGENTS.md` в `yapp` — это отдельный change.

## Decisions

### Единый namespace и внутренние детали

Публичные имена `reflect` и `staticHash` переносятся в `yautils`; `yautils::reflect` и `yautils::staticHash` как публичные namespace исчезают. Совместимые alias’ы не оставляем: проект на 0.1.0, а два public API хуже одного. Внутренние пространства называются `yautils::reflectDetail` и `yautils::staticHashDetail`, чтобы не смешивать их с `yautils::detail` библиотеки `expected`. В документации и тестах используется только `yautils::`.

### staticHash: `Layout`, `Plan` и таблица без прокинутого плана

Вводится один `TableLayout<KeyT, entryCount>`: `slotsCount`, `hashShift`, `home(key, multiplier)` и `next(slot)`. `buildPlan`, конструктор таблицы и `find` вызывают именно его; формулы больше не дублируются. `EntryTraits` и параллельный `isEntryArray` заменяются одним `EntryArrayTraits<EntriesT>`, из которого выводятся `KeyType`, `ValueType`, `entryCount` и признак массива.

`BuildPlan { hashMultiplier, isPerfect }` остаётся обычной compile-time структурой, но таблица получает только два параметра: `PointerSwissMap<EntriesT, plan>`. `EntriesT` уже содержит `KeyT`, `ValueT` и размер, поэтому несовместимые комбинации этих трёх параметров исчезают. Сырой `isPerfect` больше не передаётся отдельным template-параметром. Внутренний конструктор остаётся доступен только detail-коду; публичный контракт — `makeMap<entries>()`, `auto` и `find`.

`makeMap` разбивается на три шага: `validateEntries<entries>()` (static_assert’ы и диагностика), `buildPlan<entries>()` и `makeTable(entries, plan)`. Фиктивные возвраты остаются только техническим способом сохранить выводимый тип при уже сработавшем `static_assert`.

Лимит фиксируется: `yautils::maxKeys = 1024`, CMake-параметр и compile definition `CPP_UTILS_STATIC_HASH_MAX_KEYS` удаляются. `attemptBudget` заменяется одной таблицей на 10 значений по `countr_zero(bit_ceil(N))`: `16384, 8192, 8192, 4096, 2048, 1024, 512, 256, 128, 64`. Она покрывает все `N` от 2 до 1024 после проверки `N <= maxKeys`; ветка с нулевым бюджетом и `swissMix`-fallback для `bit_ceil > 1024` больше не нужна в публичном пути. Сами значения — эмпирическая настройка, а не контракт; их изменение не должно менять корректность.

Белые ящики для проверки PHF/fallback и длинной цепочки остаются возможны через `staticHashDetail`: это тестовое знание, а не публичный API. Публичные тесты проверяют только `makeMap`/`find`; удалять эти проверки за избыточностью не нужно, потому что они страхуют ветки производительности.

### Expected: результат `orElse` для void

Добавляется внутренний concept, требующий у результата callback’а `ValueType = void`. Им ограничиваются все четыре ref-qualified overloads `Expected<void, ErrorT>::orElse`. На успехе результат создаётся как `Expected<void, OtherErrorT>` (по-прежнему `ResultT()`), поэтому больше нельзя получить успешный `Expected<int, ...>` с default-сгенерированным числом. Для value-specialization поведение `orElse` не меняется.

Четыре копии тел `map`/`mapError`/`andThen`/`orElse` выносятся в приватные шаблонные helpers (`mapImpl` и т.п.), параметризованные `SelfT`/`FuncT`; публичные overloads остаются тонкими обёртками с прежними ограничениями. Это уменьшает число мест, где нужно одновременно менять констрейнты и возвращаемый тип. Альтернатива — макрос, но он хуже диагностируется; `deducing this` недоступен в C++20.

### Reflect: forwarding visitor и один слой правил

`forEachFieldIndex<Body>(visitor)` принимает `VisitorT&&` и вызывает именованный `visitor` как lvalue; lvalue-visitor не копируется, move-only rvalue продолжает работать. `forEachField` уже пробрасывает visitor, поэтому правила становятся ближе. Если в будущем понадобится ровно value-семантика, её можно получить копией на стороне вызова.

Проверки числа полей и поддержки формы остаются в `reflectDetail`, но группируются вокруг одного описания `BodyT`: `fieldsCountImpl` и `fieldsAreSupported` не должны независимо повторять условия. Генератор `generateFields.cmake` остаётся единственным источником overloads; `forwardField` переносится туда, где объявлены overloads, либо объявляется в отдельном detail-заголовке, чтобы не иметь ручную реализацию по другую сторону generated include.

### CMake, тесты и CI

`-fno-exceptions -fno-rtti` (Clang/GNU) выставляются один раз в `cpp_utils_library` для всех библиотек. В тестах `reflect` убирается `static_assert(maxFields == 64)`; проверки на 64 полей включаются через `if constexpr` только когда лимит их допускает. CMake-харнесс для custom limit продолжает передавать фактический `CPP_UTILS_REFLECT_MAX_FIELDS`, а последние значения проверяются отдельным smoke-билдом. В CI добавляется install + `find_package(cpp_utils CONFIG REQUIRED)` consumer-smoke. `.gitattributes` фиксирует LF для текстовых файлов.

## Risks / Trade-offs

- Ломается namespace `yautils::reflect::*` и `yautils::staticHash::*`, настройка `CPP_UTILS_STATIC_HASH_MAX_KEYS` и часть overload set `orElse` → это осознанно для 0.1.0, миграция описана ниже.
- Добавление `plan` как NTTP сохраняет отдельный тип для каждого плана, но убирает ручные параметры; публичный код уже обязан использовать `auto`. Возможный рост числа инстанциаций проверяется сборкой и замерами.
- Замена дублирования `Layout` может повлиять на inlining и ассемблер → сохранить `alignas(64)`, структуру `Slot`, порядок полей и повторить замеры/проверить отсутствие лишних ветвлений после рефакторинга.
- Удаление CMake-настройки ломает существующие настроенные сборки → старый cache-параметр больше не читается; документация и release notes говорят удалить его. При необходимости лимит меняется только в исходниках.
- Тесты с `if constexpr` могут перестать покрывать ветку 64 при маленьком лимите → сохраняется отдельный custom-limit smoke; для CI используется и дефолтная, и маленькая конфигурация.

## Migration Plan

1. Заменить `yautils::reflect::` и `yautils::staticHash::` на `yautils::`; старые имена не поддерживаются.
2. Пересобрать потребителей без `CPP_UTILS_STATIC_HASH_MAX_KEYS` в cache/командной строке; при необходимости удалить старую переменную из CMakeCache.
3. В коде с `Expected<void, E>::orElse`, возвращавшем не-`void` Expected, заменить callback на возвращающий `Expected<void, OtherErrorT>` или использовать `andThen`/`map`.
4. Откат — revert change целиком; состояние runtime-данных не меняется.

## Open Questions

Нет.
