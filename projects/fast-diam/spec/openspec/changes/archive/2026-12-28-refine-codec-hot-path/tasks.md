# Tasks

- [x] Зафиксировать инвентарь hot-path проверок и доказательства; завести тесты порядка ошибок и repeated без max.
- [x] Реализовать always_inline/cold-helper для decodeAvpFrameMeta и branch hints на decode/encode error paths.
- [x] Проверить seenMask-вариант (отклонён по A/B), реализовать compile-time maxCount для unlimited repeated.
- [x] Прогнать все проверки, сравнить бенчмарк g++10 и VTune; обновить отчёт и архивировать change.
