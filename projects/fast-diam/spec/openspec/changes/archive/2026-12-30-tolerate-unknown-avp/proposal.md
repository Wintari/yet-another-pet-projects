# Proposal: tolerate unknown AVPs and return message plus error

## Why

`decode` сейчас возвращает `Expected` и при первой ошибке уничтожает частично разобранное сообщение. Для формирования корректного error-answer нужны уже разобранные Session-Id, Origin-Host, Origin-Realm и другие поля, а неизвестный mandatory AVP не должен обрывать разбор остального сообщения. RFC 6733 §7 требует сообщать только первую ошибку.

## What Changes

- **BREAKING**: публичные `decodeMessage` и `decode<Registry>` возвращают `std::pair`: сначала pointer на сообщение, затем pointer на ошибку. При успехе error pointer равен `nullptr`; Error не создаётся.
- Неизвестный AVP с M=1 становится recoverable: `UnknownMandatoryAvpError` сохраняется как первая ошибка, AVP пропускается, разбор продолжается до конца сообщения. Более поздние ошибки не заменяют первую.
- После ошибки, возникшей после материализации сообщения, возвращаются и message, и error; оба удерживают Arena через `ArenaPtr`.
- Неизвестный mandatory AVP не останавливает разбор: сохраняется первая ошибка, скан продолжается. Остальные AVP-ошибки завершают разбор, но возвращают уже сохранённую первую ошибку; невалидная AVP-длина также останавливает скан. Сохраняется только первая ошибка.
- Вне scope: особая переклассификация внешнего Grouped AVP, построение копии Grouped-иерархии для Failed-AVP и другие изменения поведения пункта 3. `decodeDiamHeader` и `decodeAvpValue` сохраняют `Expected`.

## Capabilities

### Modified Capabilities

- `diameter-wire`: decode result paired with error; tolerant first-error parsing; shared Arena ownership.

## Impact

Публичный C++ API `core/decode.hpp`, пути возврата и продолжения в `decoder/avpDecoder.hpp`, тесты декодера/сообщений/encode и README. Source-breaking для вызывающих: `hasValue()/value()/error()` заменяются на structured binding/поля pair.
