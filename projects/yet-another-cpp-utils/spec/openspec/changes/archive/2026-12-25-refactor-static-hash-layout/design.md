# Design

## Context

`staticHash` объявляет `makeMap` и `maxKeys` прямо в namespace `yautils`, а публичный API и внутренние помощники лежат в одном заголовке `yautils/staticHash.hpp`. Имя библиотеки не совпадает с публичными именами, а include-каталог не выделен по библиотеке. При этом `maxKeys` и `makeMap` не являются независимыми сущностями: это части одного статического API, поэтому разделять их по заголовкам не нужно. Поведение compile-time таблицы менять не требуется.

## Goals / Non-Goals

**Goals:**

- Перенести публичный API в `yautils::staticHash` и обновить всех потребителей в репозитории.
- Держать один публичный заголовок библиотеки в её include-подкаталоге: `include/yautils/staticHash/map.hpp`.
- Сохранить без изменений алгоритм построения, формат таблицы, lookup, диагностики и CMake-target `cpp_utils::staticHash`.

**Non-Goals:**

- сохранение старых `yautils::makeMap`, `yautils::maxKeys`, `yautils::staticHashDetail` или `yautils/staticHash.hpp` как совместимых алиасов;
- выделение `maxKeys` и `makeMap` в отдельные заголовки: это части одного API, а не самостоятельные сущности;
- разбиение внутренних helper-типов `details` на отдельные заголовки: они не входят в публичный API;
- новые возможности поиска или изменение лимита `maxKeys`.

## Decisions

### 1. Namespace по имени библиотеки

Публичные имена переносятся в `yautils::staticHash`: `makeMap<Entries>()` и `maxKeys`. Внутренние типы и функции теперь лежат во вложенном `yautils::staticHash::details` вместо `yautils::staticHashDetail`; тесты, которые обращались к details, обновляются. Старые имена не оставляются даже как псевдонимы: библиотека помечена breaking, а все локальные потребители мигрируют в том же MR. Это даёт один канонический способ квалификации и не создаёт двух публичных API.

### 2. Один публичный заголовок библиотеки

`libs/staticHash/include/yautils/staticHash/map.hpp` содержит и `maxKeys`, и `makeMap`, а также внутренние compile-time helpers и типы таблиц. Include-подкаталог библиотеки сохраняется, но отдельные заголовки `maxKeys.hpp` и `makeMap.hpp` не вводятся: пользователь подключает один заголовок и получает весь публичный API. Прежний `yautils/staticHash.hpp` удаляется без замены на umbrella-заголовок. `maxKeys` остаётся `inline constexpr std::size_t = 1024` в namespace `yautils::staticHash`, а `makeMap` использует его из того же заголовка.

Внутренние сущности (`TableLayout`, `BuildPlan`, `Map`, `EmptyMap`, `SingletonMap` и др.) остаются в `details` внутри `staticHash.hpp`: это не публичный контракт, и их самостоятельные заголовки не нужны.

### 3. Миграция потребителей

Во всех тестах, compile-fail-исходниках, install-consumer, README и lint-списках CI заменяются include-путь и полные имена. `tests/installConsumer/main.cpp` включает новый заголовок и вызывает `yautils::staticHash::makeMap<entries>()`; проверка установленного пакета тем самым подтверждает, что новый путь попал в install. Корневой README и README библиотеки показывают новый include-путь. `libs/README.md` уже описывает общее правило include-подкаталогов.

### 4. Совместимость и проверка

Публичное API намеренно ломается, но алгоритмическое поведение не меняется: те же тесты `staticHashTests.cpp` и compile-fail-набор просто используют новые имена. Обязательные проверки: полный build и `ctest` (включая install consumer), `clang-format --dry-run -Werror`, `clang-tidy --warnings-as-errors=*`, `runCppcheck.py --build-dir ...` и `openspec validate`. Отдельная проверка общего заголовка подтверждает, что `makeMap` и `maxKeys` доступны из одного include.

## Risks / Trade-offs

- **Breaking изменения для внешних потребителей** → все потребители должны заменить include и namespace; в MR обновлены все вхождения в репозитории, миграция описана в README. Совместимый слой не добавляется, чтобы не сохранять две формы API.
- **Внутренний `details` тоже переименован** → тесты обновляются в том же изменении; внешний код не должен был зависеть от details, но это явно отмечено как следствие.
- **Один заголовок вместо двух** → он переносится с сохранением объявления `maxKeys` и прежней логики `makeMap`; отдельного заголовка для лимита нет, но лимит остаётся частью публичного API и доступен после обычного include.
- **Ошибка include-пути** → старый `yautils/staticHash.hpp` удаляется, новый путь проверяется всеми тестами и install-consumer.
