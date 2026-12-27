# Spec Delta: diameter-wire

## REMOVED Requirements

### Requirement: Arena-backed errors
**Reason**: Требование предписывало свободную `makeDecodeError`; все `Error`-подклассы переведены на приватные конструкторы и собственные `ErrorT::create` с необязательной ареной последним аргументом.
**Migration**: См. «Error factories own the arena» и «Error creation is factory-only».

## ADDED Requirements

### Requirement: Error factories own the arena

`ErrorT::create(header, ...контекст..., ArenaPtr arena = {})` SHALL создавать ошибку в переданной арене; при пустой `ArenaPtr` фабрика SHALL создать арену сама. `ErrorDeleter` SHALL хранить `ArenaPtr`, удерживать арену до завершения деструктора и вызывать `~Error()` вместо `delete`. При отказе создать ошибку (нет арены или памяти) фабрика SHALL завершить выполнение через `std::terminate()`.

#### Scenario: Error survives destroyed message
- **WHEN** сообщение-кандидат уничтожено после ошибки разбора
- **THEN** Error остаётся валидным до последнего `ErrorPtr`, а арена освобождается после деструктора

#### Scenario: Error factory accepts an optional arena
- **WHEN** `ErrorT::create(header, ...контекст..., arena)` вызван с ареной или без неё
- **THEN** переданная арена используется, а при отсутствии арены создаётся новая; ошибка остаётся валидной до последнего `ErrorPtr`.

### Requirement: Error creation is factory-only

`Error`-подклассы SHALL иметь приватные конструкторы; свободная `makeDecodeError` SHALL отсутствовать. Публичное создание ошибки SHALL идти через `ErrorT::create(header, ...контекст..., ArenaPtr arena = {})`, возвращающий `ErrorPtr`. Все пути decode SHALL передавать в эту фабрику арену, в которой создаётся сообщение.

#### Scenario: Error subclass constructors are unavailable
- **WHEN** проверяется конструктор конкретного `Error`-подкласса
- **THEN** он не является publicly constructible; доступен только фабричный метод `create`.

#### Scenario: Decode errors use the message arena
- **WHEN** decode создаёт ошибку в переданной арене
- **THEN** ошибка и сообщение разделяют арену, а `Error::as<ExactErrorT>()` возвращает корректный тип.