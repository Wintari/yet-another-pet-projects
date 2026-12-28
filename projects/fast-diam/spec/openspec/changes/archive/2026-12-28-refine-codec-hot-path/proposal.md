# Proposal: refine codec hot path

Провести ревью decode/encode hot path и убрать из него проверки, которые можно вычислить на этапе компиляции или выполнить до/после горячего прохода, не меняя порядок ошибок и API. Вне scope: изменение формата wire, новые возможности, смена двухпроходного encode (ramp intentional) и новая зависимость.

## Why

После #48 g++10 перестал инлайнить decodeAvpFrameMeta (481 B отдельный символ, 5 call sites), и decode ULR/ULA просел с ~135/102 до ~217/156 ns. Остаются также per-AVP проверки, которые можно убрать из runtime цикла: isRepeated в lookup, maxCount для repeated без конечной границы, холодные error-ветки и несбалансированные branch hints.

## What Changes

- Жёстко закрепить инлайн decodeAvpFrameMeta и вынести холодные error-ветки из инлайн-кандидата.
- Рассмотреть и отклонить (по A/B) переработку seenMask/isRepeated — измеримого выигрыша не даёт.
- Не проверять maxCount в runtime для Repeated с max = size_t max (проверка if constexpr).
- Расставить [[likely]]/[[unlikely]] и точечные always_inline на подтверждённых горячих путях.
- Не менять порядок структурных ошибок: frame → flags → duplicate → value → missing required → repeated min.
- Добавить регрессионные тесты порядка ошибок; измерить g++10/WSL и VTune до/после.
