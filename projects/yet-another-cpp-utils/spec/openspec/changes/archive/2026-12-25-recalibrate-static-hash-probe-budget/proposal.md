# Proposal

## Why

После tie-break `probeNewPlan` занимал 957 042 из 1 048 576 constexpr-шагов при бюджетах `0.95×`; запас ~8.7%. При большом числе кандидатов с равным `maxProbe` (их теперь надо досчитывать ради средней пробы) этого мало. Снижаем бюджеты до 0.75× исходных: последняя попытка при N=1024 становится 48 вместо 61.

На 48 попытках два из трёх random-наборов N=1024 дают `maxProbe=5` вместо 4. Вместо отдельного линейного fallback для `maxProbe > 4` применяем одну и ту же ограниченную проверку для всех планов: цикл до `plan.maxProbe` — константной границы, и компилятор сам решает, разворачивать ли её.

## What Changes

- `attemptBudget`: `12288, 6144, 6144, 3072, 1536, 768, 384, 192, 96, 48` (0.75× исходной таблицы) для `bitceil(N)=2..1024`.
- `find`: одна ограниченная последовательность `probe = 0..plan.maxProbe-1` для всех планов; отдельных веток для perfect, unroll-4 и fallback больше нет.
- Тесты: `entries1024` теперь имеет `maxProbe=5`; добавлен `entries1024Max4` для maxProbe=4; `longChainPlan.maxProbe=65` проверяет ту же bounded-последовательность на большом пределе.
- README и design обновлены под финальные бюджеты и единый lookup.

## Capabilities

### Modified Capabilities

`static-hash`: bounded lookup применяется ко всем планам и любым `maxProbe`.

## Impact

`libs/staticHash`: header, tests, README; спека static-hash в hub.