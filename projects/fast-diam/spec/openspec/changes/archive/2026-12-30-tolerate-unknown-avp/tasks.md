# Tasks

- [x] Обновить `diameter-wire`: pair-контракт, first-error-only, recoverable unknown M, shared Arena.
- [x] Добавить/обновить тесты: success->nullptr, partial message при unknown M=1, first error wins, оба порядка освобождения Arena, nested unknown context.
- [x] Перевести публичные `decodeMessage`/`decode<Registry>` и call sites на `std::pair`; `decodeDiamHeader`/`decodeAvpValue` оставить `Expected`.
- [x] Переделать `AvpDecoder::decode` на один firstError: продолжать при известной границе, unknown mandatory не останавливает, более поздние ошибки игнорируются.
- [x] Обновить README/комментарии и прогнать generator unit, build, ctest, compile-smoke, OpenSpec validate.
