# Tasks

- [x] Добавить s6a-enumerations.json в generator/sources и loader/валидацию в generate.py.
- [x] В генерируемый enum class выводить именованные значения с uint32; покрыть тест генератора.
- [x] Перенести AVP/message-заголовки в include/fastdiam/messages/<source>/, обновить generator, CMake, includes, generated tests и README.
- [x] Исправить Day-Of-Week-Mask на Unsigned32 (RFC 5777) в грамматике.
- [x] Обновить roadmap/спеки, прогнать ctest/ASan/format/tidy/cppcheck/generator --check/openspec validate, архивировать change.
