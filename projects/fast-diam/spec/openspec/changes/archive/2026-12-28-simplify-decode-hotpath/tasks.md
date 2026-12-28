# Tasks

- [x] Перевести per-AVP frame parser на ErrorPtr + out-param, сохранив публичную Expected-обёртку.
- [x] Перевести AvpValueDecoder и AvpTargetDecoder на ErrorPtr + out-param; invalidAvpValue/avpValueOutOfMemory → ErrorPtr.
- [x] Убрать одно копирование ArenaPtr в Message::create → Message ctor → BaseMessage (move + raw pointer).
- [x] Прогнать тесты/формат/статический анализ, измерить g++10 A/B и Clang-чек, архивировать change.
