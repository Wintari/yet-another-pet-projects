# ADR: дефолты C++ проекта — clang-format, clang-tidy, cppcheck

- Статус: принято
- Дата: 2026-12-20
- Обновлено: 2026-12-26 — набор синхронизирован с yet-another-cpp-utils
- Перенесён из `docs/adr/0003-cpp-project-defaults.md`; общий ADR о шаблонах — [docs/adr/0003-stack-templates.md](../../docs/adr/0003-stack-templates.md).

## Контекст

Появляются C++ пет-проекты; нужен единый стартовый набор форматирования и статического анализа, чтобы не настраивать его заново в каждом репозитории. Источник стиля — `.clang-format` из `Wintari/cpp-project-dev-stack-preview` (commit `4124fa2`). Живой yet-another-cpp-utils накопил проверенный набор тулинга, поэтому шаблон сверяется с ним.

## Решение

1. Шаблон C++ проекта — каталог `templates/cpp/`: `.clang-format`, `.clang-tidy`, `.editorconfig`, `.gitattributes`, `.gitignore`, `cppcheckProfile.json`, `cppcheckSuppressions.txt`, `runClangFormat.py`, `runClangTidy.py`, `runCppcheck.py`, README.
2. `.clang-format` — побайтная копия .clang-format из preview-репозитория (C++20). Для него нужен clang-format ≥22 (проверено на 23.1.8); LLVM 16 не читает часть ключей.
3. `.clang-tidy` — профиль из yet-another-cpp-utils: `clang-analyzer-*, bugprone-*, cert-*, cppcoreguidelines-*, modernize-*, performance-*, portability-*, readability-*` с осознанно отключёнными шумными проверками и правилами именования (camelCase/CamelCase). `WarningsAsErrors` пуст; `runClangTidy.py` передаёт `--warnings-as-errors=*`.
4. cppcheck — профиль `cppcheckProfile.json` + раннер `runCppcheck.py` по `compile_commands.json`: `--std=c++20`, `--enable=warning,style,performance,portability`, `--inline-suppr`, `--error-exitcode=1`; probe translation units (`compileFail`, `installConsumer`) исключаются. Подавления — в `cppcheckSuppressions.txt`; шаблон их не содержит.
5. `runClangFormat.py` проверяет форматирование отслеживаемых git C++-файлов; `runClangTidy.py` проверяет translation units из compile database. `.editorconfig`, `.gitattributes` и `.gitignore` входят в шаблон.
6. Общие практики ведутся в `templates/cpp/PRACTICES.md` и пополняются по ходу работы.

## Последствия

- В проекте должна быть compile_commands.json: `cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`.
- Инструменты нужно держать в PATH; требование — Python 3 для раннеров.
- На машине проверено: MSYS2 clang64 (clang-format/clang-tidy/clangd 23.1.8), cppcheck 2.23.0.
- Шаблоны только стартовые; «копилка практик» пополняется и не заменяет спеки конкретного проекта.
