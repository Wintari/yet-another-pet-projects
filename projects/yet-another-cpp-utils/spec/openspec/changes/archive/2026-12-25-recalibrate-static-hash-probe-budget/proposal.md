# Proposal

## Why

После tie-break и рефакторинга `buildPlan` контрольный `probeNewPlan` занимает 942 003 из 1 048 576 constexpr-шагов при исходной таблице попыток (N=1024 → 64). Это лучше, чем 957 042 до рефакторинга, поэтому бюджеты возвращаются к исходным 1×, а не остаются сниженными до 48.

Проверки на N=1024 снова дают `maxProbe=4` на всех трёх random-наборах; временное снижение до 48 давало 5 на двух из них.

Заодно единый lookup: вместо ветвей для perfect/unroll/fallback теперь один цикл до `plan.maxProbe` для любого плана. Граница константна, поэтому компилятор сам решает, разворачивать ли её.

## What Changes

- `attemptBudget`: `16384, 8192, 8192, 4096, 2048, 1024, 512, 256, 128, 64` (исходная 1× таблица) для `bitceil(N)=2..1024`.
- `find`: одна ограниченная последовательность `probe = 0..plan.maxProbe-1` для всех планов; отдельных веток perfect/unroll/fallback больше нет.
- `buildPlan`: `measureCandidate` вынесен отдельно; убраны лишние `if constexpr` в проверке дубликатов и конструкторе `Map`.
- Тесты: исходные budget-константы; `entries1024` снова `maxProbe=4`; `longChainPlan.maxProbe=65` проверяет тот же bounded loop на большом пределе.
- README и design обновлены.

## Capabilities

### Modified Capabilities

`static-hash`: bounded lookup применяется ко всем планам и любым `maxProbe`.

## Impact

`libs/staticHash`: header, tests, README; спека static-hash в hub.