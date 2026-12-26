# Design

## Context

См. `proposal.md` — Why. Точка входа для `Expected`: value-конструктор исключает аргументы-`Expected`, `Unexpected`, `in_place_t`, `UnexpectTag`, поэтому внутренние ветки сохранения успеха через `Expected<ValueT, OtherErrorT>(std::get<0>(...))` либо выбирают конструктор ошибки, либо не компилируются. Деструкторы `Expected`/`Unexpected` не объявлены `noexcept` и при `ValueT` с `noexcept(false)`-деструктором дают `is_nothrow_destructible_v == false`. В `reflect` непробуемое ссылочное поле доходит до sentinel-значения `maxFields + 1` и получает диагностику про лимит полей.

## Goals / Non-Goals

**Goals:** успех `mapError`/`orElse` сохраняется для любого `ValueT`, допущенного ограничениями; `Expected`/`Unexpected` nothrow-деструкторны; `reflect` различает непробуемую форму и превышение `maxFields`.

**Non-Goals:** constexpr-бюджет `staticHash` (отдельная тема, код не трогаем), изменения публичного API, новые зависимости, новая диагностика для уже покрытых форм.

## Decisions

- **Expected: in-place вместо converting-конструктора.** В ветках сохранения value (`mapErrorImpl`, `orElseImpl` и любые аналогичные места) использовать `std::in_place`/`unexpect`-конструкторы: `Expected<ValueT, OtherErrorT>(std::in_place, std::get<0>(...))`, `ResultT(std::in_place, ...)`. Это устраняет зависимость от исключающих ограничений value-конструктора и поддерживает вложенный `Expected`; альтернатива — запретить wrapper-подобные `ValueT` через `static_assert` — отклонена, потому что сужает API и не чинит вложенный `Expected`.
- **Expected: `noexcept` деструкторов явно.** Добавить `noexcept` к `~Expected` (обеим специализациям) и `~Unexpected`; поведение для нормальных типов не меняется. Альтернатива — смягчить спеку — отклонена: политика проекта запрещает исключения и требует `noexcept`.
- **Reflect: `exceedsLimit` плюс честная диагностика неопределённости.** `exceedsLimit = count > maxFields and canInitializeWithFields<Body, maxFields + 1>()` вычисляется через `if constexpr` только при `count > maxFields`. Если он true — срабатывает `static_assert` про `maxFields`. Если `count > maxFields`, но превышение не подтверждено, отдельный `static_assert` сообщает, что count не определён: полей может быть больше `maxFields` или поле не пробуется (например, reference field). Это нужно потому, что при `CPP_UTILS_REFLECT_MAX_FIELDS=8` агрегат `tooManyRequiredFields` (65 полей, последний не пробуется) тоже даёт sentinel без положительного `canInitializeWithFields<Body, maxFields + 1>()`; отличить его от ссылочного поля нельзя. Для count в пределах лимита остаётся существующий `supportedShape`-assert.

## Risks / Trade-offs

- Дополнительный `canInitializeWithFields<Body, maxFields + 1>()` в `BodyInfo` может увеличить время компиляции на шаблонах reflect → проверить существующие тесты и лимит 8; при необходимости вычислять признак только в ветке sentinel.
- `Expected` получает поддержку `ValueT = Unexpected<...>`/вложенного `Expected`; это расширение допустимых типов, а не breaking change → покрыть все value categories и `const`.
- `noexcept` деструктор с `noexcept(false)`-членом завершит программу при выбросе → это соответствует политике проекта; зафиксировать в тестах только trait, не вызывать такой деструктор.
- Порядок `static_assert` важен: после замены условия на `exceedsLimit` проверить существующие ожидаемые сообщения `tooManyFields`, `tooManyRequiredFields`, `unprobeableNonempty` и обновить только `referenceField`.
