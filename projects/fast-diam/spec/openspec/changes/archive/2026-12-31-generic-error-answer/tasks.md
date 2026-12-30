# Tasks

- [x] Зафиксировать generic ErrorAnswer, AnyCommandCode и трёхуровневый routing в OpenSpec.
- [x] Добавить `CommandCode`/`AnyCommandCode` и `hasFixedCommandCode` в Message/MessageInfo и `createWithApplicationIdAndCommandCode`.
- [x] Добавить fallback any-app-any-command и убрать fixed-app-any-command.
- [x] Заменить 82 per-answer Error alias одним `fastdiam::any::ErrorAnswer`; объединить `ErrorAnswerData` с `ErrorAnswer` в `fastdiam::any`.
- [x] Обновить generator/runtime tests и README.
- [x] Прогнать generator unit, strict registry, ctest и OpenSpec validate.
