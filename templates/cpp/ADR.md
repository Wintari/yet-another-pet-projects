# ADR: дефолты C++ проекта — clang-format, clang-tidy, cppcheck

- Статус: принято
- Дата: 2026-12-20
- Перенесён из `docs/adr/0003-cpp-project-defaults.md`; общий ADR о шаблонах — [docs/adr/0003-stack-templates.md](../../docs/adr/0003-stack-templates.md).

## Контекст

Появляются C++ пет-проекты; нужен единый стартовый набор форматирования и статического анализа, чтобы не настраивать его заново в каждом репозитории. Источник стиля — `.clang-format` из `Wintari/cpp-project-dev-stack-preview` (commit `4124fa2`).

## Решение

1. Шаблон C++ проекта — каталог `templates/cpp/`: `.clang-format`, `.clang-tidy`, `cppcheck-profile.json`, `cppcheck-suppressions.txt`, `run_cppcheck.py`, README.
2. `.clang-format` — побайтная копия .clang-format из preview-репозитория (C++20). Для него нужен clang-format ≥22 (проверено на 23.1.8); LLVM 16 не читает часть ключей.
3. `.clang-tidy` — базовый профиль: `clang-analyzer-*, bugprone-*, cert-*, cppcoreguidelines-*, modernize-*, performance-*, portability-*, readability-*` с отключёнными шумными проверками (в т.ч. magic-numbers, identifier-length, trailing-return-type). `WarningsAsErrors` пуст; в CI использовать `--warnings-as-errors='*'`.
4. cppcheck — профиль `cppcheck-profile.json` + раннер `run_cppcheck.py` по `compile_commands.json`: `--std=c++20`, `--enable=warning,style,performance,portability`, `--inline-suppr`, `--error-exitcode=1`. Подавления — в `cppcheck-suppressions.txt`; пока пусто.
5. Общие практики ведутся в `templates/cpp/PRACTICES.md` и пополняются по ходу работы.

## Последствия

- В проекте должна быть compile_commands.json: `cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`.
- Инструменты нужно держать в PATH; требование — Python 3 для раннера cppcheck.
- На машине проверено: MSYS2 clang64 (clang-format/clang-tidy/clangd 23.1.8), cppcheck 2.23.0.
- Шаблоны только стартовые; «копилка практик» пополняется и не заменяет спеки конкретного проекта.
