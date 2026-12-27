# hub-cpp-template Specification

## Purpose

Единый стартовый набор C++-тулинга, который хаб отдаёт новым C++-проектам и который не расходится с проверенной конфигурацией yet-another-cpp-utils.

## Requirements

### Requirement: Shared C++ template matches the cpp-utils toolchain set

Шаблон `templates/cpp` SHALL содержать корневые файлы тулинга `.clang-format`, `.clang-tidy`, `.editorconfig`, `.gitattributes`, `.gitignore`, `cppcheckProfile.json`, `cppcheckSuppressions.txt`, `runClangFormat.py`, `runClangTidy.py` и `runCppcheck.py`; общие файлы MUST совпадать с проверенными файлами yet-another-cpp-utils, а `.clang-format` MUST оставаться побайтно одинаковым.

#### Scenario: New C++ project gets the common tooling
- **WHEN** автор нового C++-проекта копирует `templates/cpp` в корень репозитория
- **THEN** он получает те же форматтер, профиль clang-tidy, cppcheck-профиль и исполняемые Python-раннеры, что и yet-another-cpp-utils

### Requirement: Template cppcheck inputs are portable

`cppcheckProfile.json` MUST ссылаться на `cppcheckSuppressions.txt`; `cppcheckSuppressions.txt` MUST NOT содержать проектных подавлений или путей yet-another-cpp-utils. `runCppcheck.py` MUST читать профиль по этому имени и исключать из проверки translation units, лежащие в путях `compileFail` или `installConsumer`.

#### Scenario: Probe translation units do not reach cppcheck
- **WHEN** в `compile_commands.json` есть обычный TU и TU из `tests/compileFail`
- **THEN** `runCppcheck.py` запускает cppcheck только по обычному TU

#### Scenario: Shared suppressions have no project-specific rules
- **WHEN** `templates/cpp/cppcheckSuppressions.txt` просматривается после синхронизации
- **THEN** в нём нет пути `libs/intrusivePtr/include/yautils/intrusivePtr/ptr.hpp` и других правил конкретного проекта

### Requirement: Template documentation names the current files

`templates/cpp/README.md`, `PRACTICES.md` и `ADR.md` SHALL использовать актуальные имена файлов в camelCase и перечислять все поставляемые файлы тулинга; устаревшие имена `cppcheck-profile.json`, `cppcheck-suppressions.txt` и `run_cppcheck.py` MUST NOT оставаться в инструкциях шаблона.

#### Scenario: Instructions match the files on disk
- **WHEN** новый участник открывает `templates/cpp/README.md`
- **THEN** указанные там команды и имена профилей существуют в `templates/cpp` и совпадают с файлами, скопированными в проект
