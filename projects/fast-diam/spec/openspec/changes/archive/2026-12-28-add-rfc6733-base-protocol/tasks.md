## 1. Application-ID и routing

- [x] Ввести ApplicationId<Id> и AnyApplicationId; перевести Message/MessageInfo на типовой параметр.
- [x] Реализовать exact → any fallback в MessageRegistry.
- [x] Добавить createWithApplicationId и compile-time запрет обычного create для any.
- [x] Обновить core-тесты и добавить AnyApplicationId round-trip.

## 2. Wildcard AVP

- [x] Добавить RawAvp, AvpSchema::hasWildcard и decode/encode для unknown AVP.
- [x] Сделать Failed-AVP группу с Repeated<RawAvp,1,...>.
- [x] Научить генератор принимать *[AVP]/1*{AVP} и выдавать extraAvps/avps.

## 3. RFC 6733 grammar и generation

- [x] Добавить 31 недостающий AVP и 14 сообщений RFC 6733, 8 enum-наборов.
- [x] Добавить metadata Application-Id: 0|any.
- [x] Сгенерировать RFC 6733 AVP/message заголовки и проверить syntax-check.
- [x] Проверить: ctest 10/10, generator unittest/--check, clang-format, hub validate.

## 4. OpenSpec

- [x] Обновить delta-спеки диаметра, typed-messages и grammar-generator.
- [x] Синхронизировать спеки и архивировать change.
