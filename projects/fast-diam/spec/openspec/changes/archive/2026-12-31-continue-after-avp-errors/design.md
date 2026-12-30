# Design: continue after AVP errors

- Один `ErrorPtr& error` протянут через decodeAvpFields/FieldDecoder/AvpTargetDecoder/dispatchFieldIndex.
- Функции возвращают `void`; пишут `if (not error) error = ...` и продолжают/прекращают по локальной границе.
- Invalid AVP length/framing внутри Grouped: записать первую ошибку и вернуться из текущего уровня; родитель продолжает со следующего sibling.
- OOM — common error sink, без отдельной критической ветки.
- `bool stop`, `dispatchError`, сравнения errorCode и спец-обработка OnlyUnknown удалены.
- Порядок first error сохраняется; последующие ошибки не заменяют её.
