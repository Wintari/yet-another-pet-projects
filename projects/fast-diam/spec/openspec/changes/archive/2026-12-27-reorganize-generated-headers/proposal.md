# Proposal: reorganize generated headers

Перестроить вывод генератора так, чтобы общие AVP, сообщения приложений и их namespace отражали границу между общим словарём AVP и сообщениями конкретного Diameter-приложения. Вне scope — новые command/AVP, расширение среза, любой новый API codec.

## Why

Сейчас один файл `fastdiam/generated/s6a.hpp` смешивает RFC-словарь, TS-специфичные AVP, сообщения и registry, а путь с `generated` попадает в публичный include. AVP общие для нескольких интерфейсов, а S6a и S6d используют одно приложение и общие сообщения; registry — композиция пользователя, а не модель сообщения.

## What Changes

- Сгенерированные AVP выносятся в `fastdiam/avps/...` по источнику: `ietf/` и `3gpp/`.
- Сообщения приложения размещаются в `fastdiam/messages/3gpp/ts29272/`, по одному command-файлу на запрос/ответ.
- Публичный include-путь теряет сегмент `generated`.
- Все сгенерированные типы остаются в плоском `namespace fastdiam`; подпапки — только организация файлов.
- Генератор больше не выпускает `S6aRegistry`; пользователь складывает `MessageRegistry<...>` сам.
- Message-заголовки подключают только нужные AVP и `core/message.hpp`, без `core/decode.hpp`/`core/encode.hpp`.

## Impact

- Меняется публичный include-путь и состав генерируемых файлов; старый `fastdiam/generated/s6a.hpp` удаляется.
- Тесты используют новые include и локальный registry-алиас.
- Поведение codec, имена типов и их namespace не меняются.
