## MODIFIED Requirements

### Requirement: Schema chosen by full header key

`decode<Registry>` SHALL выбирать схему тела из одного активного словаря по полному ключу `(applicationId, commandCode, R, E)` через compile-time `MessageRegistry<MessageTs...>`. Если exact-ключ не найден, SHALL проверяться any-application-маршрут по `(commandCode, R, E)`; если и его нет — any-app+any-command-маршрут по `(R, E)`. Порядок SHALL быть exact → any-app → any-app+any-command; отдельного fixed-app+any-command маршрута нет. Несколько версий или профилей словаря одновременно не поддерживаются. Неизвестный ключ SHALL возвращать UnknownMessageTypeError.

#### Scenario: Request and answer are distinct
- **WHEN** два сообщения имеют одинаковые applicationId и commandCode, но разный R-бит
- **THEN** они выбирают разные схемы тела

#### Scenario: Unknown command key
- **WHEN** полного ключа нет в активном словаре
- **THEN** decode возвращает Ptr<Error>

#### Scenario: Application-agnostic route
- **WHEN** exact-ключ отсутствует, но commandCode/R/E совпадают с any-маршрутом
- **THEN** decode выбирает этот any-маршрут и сохраняет applicationId из заголовка

#### Scenario: Application-and-command-agnostic route
- **WHEN** exact- и any-app-маршрута нет, но зарегистрирован generic `fastdiam::any::ErrorAnswer` и у заголовка E=1
- **THEN** decode выбирает `ErrorAnswer` и сохраняет applicationId и commandCode из заголовка
