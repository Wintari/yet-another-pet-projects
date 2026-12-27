# Proposal

## Why

После перехода на `Message::create` в постоянной спеке остались четыре сценария со старой свободной `makeMessage`. Тексты приведены к новому API.

## What Changes

- Заменить `makeMessage` на `Ulr::create(...)` / `Message::create(...)` в трёх существующих требованиях `typed-messages`.
- Поведение и сценарии не меняются.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: терминология фабричного API.

## Impact

Только `spec/openspec/specs/typed-messages/spec.md`.