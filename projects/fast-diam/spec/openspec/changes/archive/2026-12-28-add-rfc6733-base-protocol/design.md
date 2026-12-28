# Design: add-rfc6733-base-protocol

## Application-ID как тип

`ApplicationId<Id>` хранит фиксированный numeric id, `AnyApplicationId` — маркер отсутствия фиксированного id. Шаблон Message получает четвёртым параметром-типом ApplicationIdT вместо числа. Это не добавляет полей-членов и не меняет размер Message; прежние alias переходят на ApplicationId<id>.

`MessageInfo` предоставляет `hasFixedApplicationId`; `matches` использует `if constexpr` и для AnyApplicationId сравнивает только commandCode/R/E. Для any-сообщения `applicationId` не является значимым.

`MessageRegistry` сохраняет прежний ключ (applicationId << 32) | (commandCode << 2) | kind для exact-маршрутов. Any-маршруты получают отдельное ключевое пространство по (commandCode, kind); decode сначала проверяет exact, затем any, затем возвращает UnknownMessageTypeError. Значение 0xFFFFFFFF не используется как sentinel: оно уже занято Relay Application-ID.

Для Any сообщений обычный create(hopByHopId, endToEndId, ...) запрещён compile-time; createWithApplicationId(applicationId, hopByHopId, endToEndId, ...) передаёт id в DiamHeader.

## Wildcard AVP

RawAvp хранит code, vendor, flags и span значения (в арене). Последнее поле структуры сообщения/группы с `Repeated<RawAvp>` детектируется AvpSchema как wildcard. При decode неизвестный AVP (с M-битом или без) добавляется в Repeated<RawAvp>; для strict-схемы без wildcard-поля сохраняется прежняя семантика: optional пропускается, mandatory даёт UnknownMandatoryAvpError. Encode пишет исходные code/vendor/flags/value.

В сообщениях wildcard-поле называется extraAvps, в Failed-AVP — avps и имеет минимум 1. `Failed-AVP` — Grouped Avp 279 с `Repeated<RawAvp, 1, unlimited>`.

## Грамматика RFC 6733

Источник расширен до 49 RFC AVP и 14 сообщений. Новые 31 AVP добавлены из таблицы RFC 6733 §4.5 с типами и флагами (M/MUST NOT перенесены в соответствующие колонки). Группа Failed-AVP добавлена как 1*{AVP}.

Сообщения CER/CEA, DPR/DPA, DWR/DWA имеют Application-Id 0; RAR/RAA, STR/STA, ASR/ASA, ACR/ACA помечены metadata `Application-Id: any`, потому что их Application-ID задаёт переносимое приложение. Metadata находится между Source и ccf-блоком; CCF без числового application-id в заголовке принимается только при такой metadata. Конфликт metadata и числового id — ошибка.

Enum-каталог получил 8 новых наборов. Termination-Cause в RFC 6733 делегирован IANA; значения 1..8 взяты из IANA и подписаны источником RFC 6733 §8.15. Значения 0 и 9+ не включены. Поле Class в C++ получает безопасное имя classAvp.

## Проверки и совместимость

- ctest 10/10; generator unittest и --check проходят; все 14 generated заголовков компилируются syntax-check; clang-format 0; hub validate зелёная.
- Existing exact routing unchanged по вычисляемому ключу; any-fallback появляется только при промахе exact lookup.
- Добавление Repeated<RawAvp> в RFC-сообщения увеличивает размер этих message-data и сохраняет неизвестные AVP в арене; для S6a-сообщений без wildcard ветка исключена if constexpr.
