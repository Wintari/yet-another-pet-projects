# Tasks

## 1. Tests and probe

- [x] 1.1 Заменить в allocation probe два пересекающихся механизма отказа одним счётчиком `alignedAllocationFailuresRemaining`, обновить все установки `failNextAlignedAllocation`; проверить, что тесты allocators компилируются и проходят до изменения поведения арены.
- [x] 1.2 Обновить `testArenaFallbackFailureLeavesArenaUsable`: после отказа источника ожидать ровно одну heap-попытку обычного размера, отсутствие dedicated-попытки и возврат `nullptr`; проверить, что тест падает на старой реализации и проходит после изменения.

## 2. Implementation and docs

- [x] 2.1 В `arena.hpp` убрать dedicated-попытку из `allocateHeapFallback`, объединить проверку влезания в обычный блок, добавить приватный helper установки заголовка/добавления блока и единообразно завершать недостижимый `nullptr` от `alignedBlockPayload`; проверить, что все arena-тесты проходят.
- [x] 2.2 Обновить README allocators: dedicated-блок только для не помещающегося в обычный блок запроса, при отказе heap-fallback обычного размера — `nullptr` без третьей попытки; сверить текст с тестами и спекой.

## 3. Verification

- [x] 3.1 Пересобрать и прогнать Debug-набор и ASan+UBSan-набор: ctest должен показать 51/51 в каждом.
- [x] 3.2 Запустить `runClangFormat.py`, `runClangTidy.py --build-dir build-arena-fallback`, `runCppcheck.py --build-dir build-arena-fallback`; проверить отсутствие замечаний.
- [x] 3.3 Запустить `openspec validate --all --store yet-another-cpp-utils` (all valid); отдельно зафиксировать, что strict-режим находит только уже существовавшее длинное требование `Resettable arena`; просмотреть `git diff` в code-репозитории и хабовом store, проверить отсутствие лишних файлов и изменений.

## Workflow follow-up

- Архивировать change после выполнения задач и проверок; убедиться, что основная спека `arena` отражает новый контракт.
- Показать пользователю итог; коммит и push не делать без явной просьбы.
