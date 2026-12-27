# Proposal

## Why

Общий C++-шаблон хаба разошёлся с живым yet-another-cpp-utils: в нём старые имена файлов, нет переносимых раннеров clang-format/clang-tidy и части профилей. fastDiam уже берёт тулинг из cpp-utils; чтобы шаблон оставался единственным стартовым набором, его нужно привести к тому же состоянию. Вне рамок — код самих библиотек cpp-utils и устройство fastDiam.

## What Changes

- `templates/cpp` синхронизируется с корневым тулингом `yet-another-cpp-utils`: `.clang-format`, `.clang-tidy`, `.editorconfig`, `.gitattributes`, `.gitignore`, `cppcheckProfile.json`, `cppcheckSuppressions.txt` (без проектных исключений), `runClangFormat.py`, `runClangTidy.py`, `runCppcheck.py`.
- Файлы cppcheck переименовываются в camelCase (`cppcheckProfile.json`, `cppcheckSuppressions.txt`, `runCppcheck.py`), профиль и раннер ссылаются на новые имена.
- `runCppcheck.py` получает фильтрацию `compileFail`/`installConsumer` из compile_commands.json, как в cpp-utils; `runClangTidy.py` — единый CLI для проверки translation units.
- Описание шаблона в `templates/cpp/README.md`, `PRACTICES.md` и `ADR.md` обновляется под актуальный набор файлов.

## Capabilities

### New Capabilities

- `hub-cpp-template`: единый переносимый набор C++-тулинга, который хаб отдаёт новым C++-проектам.

### Modified Capabilities


## Impact

`templates/cpp/*`, документация шаблона и будущие C++-проекты. Код существующего yet-another-cpp-utils не меняется; fastDiam получает тот же набор при bootstrap.
